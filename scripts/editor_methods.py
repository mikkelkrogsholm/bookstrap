#!/usr/bin/env python3
"""
Editor Agent Enhanced Methods

Provides specialized methods for the editor agent:
- Timeline consistency checking
- Voice consistency verification
- Citation verification
- Comprehensive edit report generation
"""

import json
import sys
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from surreal_client import SurrealDBClient
from logger import get_logger

logger = get_logger(__name__)


class EditorMethods:
    """Enhanced methods for the editor agent"""

    def __init__(self, db_client: SurrealDBClient, config: Dict[str, Any], brd_content: str):
        self.db = db_client
        self.config = config
        self.brd = brd_content

    def timeline_consistency_check(
        self,
        chapter: Optional[int] = None
    ) -> Dict[str, List[Dict]]:
        """
        Check timeline consistency across the manuscript.

        Args:
            chapter: Optional chapter number to limit scope

        Returns:
            Dictionary of violation types with details
        """
        logger.info("Running timeline consistency check")

        violations = {
            'character_state': [],
            'location_introduction': [],
            'event_sequence': [],
            'character_relationships': []
        }

        chapter_filter = f"AND chapter = {chapter}" if chapter else ""

        # Check 1: Character state violations (appears after death)
        query = f"""
        SELECT
            section.id as section_id,
            section.sequence,
            character.name as character_name,
            character.status,
            character.death_sequence
        FROM section, character
        WHERE section->appears_in->character
        AND character.status = 'dead'
        AND section.sequence > character.death_sequence
        {chapter_filter}
        """

        try:
            results = self.db.query(query)
            for result in results or []:
                violations['character_state'].append({
                    'section_id': result.get('section_id'),
                    'sequence': result.get('sequence'),
                    'character': result.get('character_name'),
                    'issue': f"Character appears in sequence {result.get('sequence')} "
                             f"but died in sequence {result.get('death_sequence')}",
                    'severity': 'critical'
                })
        except Exception as e:
            logger.error(f"Character state check failed: {e}")

        # Check 2: Location introduction violations
        query = f"""
        SELECT
            section.id as section_id,
            section.sequence,
            location.name as location_name,
            location.first_appearance_sequence
        FROM section, location
        WHERE section->located_in->location
        AND (location.introduced = false
             OR location.first_appearance_sequence > section.sequence)
        {chapter_filter}
        """

        try:
            results = self.db.query(query)
            for result in results or []:
                violations['location_introduction'].append({
                    'section_id': result.get('section_id'),
                    'sequence': result.get('sequence'),
                    'location': result.get('location_name'),
                    'issue': f"Location used in sequence {result.get('sequence')} "
                             f"but first introduced in sequence {result.get('first_appearance_sequence')}",
                    'severity': 'warning'
                })
        except Exception as e:
            logger.error(f"Location check failed: {e}")

        # Check 3: Event sequence violations
        query = """
        SELECT
            e1.name as event_name,
            e1.sequence as event_seq,
            e2.name as should_follow,
            e2.sequence as dependency_seq
        FROM event:e1->follows->event:e2
        WHERE e1.sequence <= e2.sequence
        """

        try:
            results = self.db.query(query)
            for result in results or []:
                violations['event_sequence'].append({
                    'event': result.get('event_name'),
                    'sequence': result.get('event_seq'),
                    'issue': f"Event '{result.get('event_name')}' at sequence {result.get('event_seq')} "
                             f"should follow '{result.get('should_follow')}' "
                             f"but dependency is at sequence {result.get('dependency_seq')}",
                    'severity': 'critical'
                })
        except Exception as e:
            logger.error(f"Event sequence check failed: {e}")

        # Check 4: Character relationship violations
        query = f"""
        SELECT
            c1.name as char1,
            c2.name as char2,
            section.sequence as interaction_seq,
            relationship.established_at as met_seq
        FROM section, character:c1, character:c2, c1->knows->c2 as relationship
        WHERE section->appears_in->c1
        AND section->appears_in->c2
        AND section.sequence < relationship.established_at
        {chapter_filter}
        """

        try:
            results = self.db.query(query)
            for result in results or []:
                violations['character_relationships'].append({
                    'section_sequence': result.get('interaction_seq'),
                    'characters': [result.get('char1'), result.get('char2')],
                    'issue': f"Characters interact in sequence {result.get('interaction_seq')} "
                             f"but don't meet until sequence {result.get('met_seq')}",
                    'severity': 'critical'
                })
        except Exception as e:
            logger.error(f"Relationship check failed: {e}")

        total_violations = sum(len(v) for v in violations.values())
        logger.info(f"Timeline check complete: {total_violations} violations found")

        return violations

    def voice_consistency_check(
        self,
        section_ids: List[str],
        brd_voice_requirements: Dict[str, Any]
    ) -> List[Dict]:
        """
        Check voice consistency against BRD requirements.

        Args:
            section_ids: List of section IDs to check
            brd_voice_requirements: Extracted voice requirements from BRD

        Returns:
            List of voice inconsistencies
        """
        logger.info(f"Checking voice consistency for {len(section_ids)} sections")

        inconsistencies = []

        expected_tone = brd_voice_requirements.get('tone', '')
        expected_pov = brd_voice_requirements.get('pov', '')
        expected_tense = brd_voice_requirements.get('tense', '')

        for section_id in section_ids:
            # Get section content
            query = f"""
            SELECT id, chapter, sequence, content
            FROM section:{section_id}
            """

            try:
                result = self.db.query(query)
                if not result:
                    continue

                section = result[0]
                content = section.get('content', '')

                # Analyze voice characteristics (simplified heuristics)
                issues = []

                # POV check (basic patterns)
                if expected_pov == 'first-person':
                    if ' I ' not in content and ' we ' not in content.lower():
                        issues.append({
                            'type': 'pov',
                            'expected': 'first-person',
                            'found': 'possibly third-person',
                            'severity': 'warning'
                        })
                elif expected_pov == 'third-person':
                    first_person_count = content.count(' I ') + content.lower().count(' my ')
                    if first_person_count > 5:
                        issues.append({
                            'type': 'pov',
                            'expected': 'third-person',
                            'found': 'possibly first-person',
                            'severity': 'warning'
                        })

                # Tense check (basic patterns)
                if expected_tense == 'past':
                    present_indicators = [' is ', ' are ', ' does ', ' goes ']
                    present_count = sum(content.count(ind) for ind in present_indicators)
                    if present_count > 10:
                        issues.append({
                            'type': 'tense',
                            'expected': 'past',
                            'found': 'possibly present',
                            'severity': 'warning'
                        })

                # Tone check (very basic)
                if expected_tone == 'conversational':
                    academic_words = ['furthermore', 'moreover', 'consequently', 'henceforth']
                    academic_count = sum(content.lower().count(word) for word in academic_words)
                    if academic_count > 3:
                        issues.append({
                            'type': 'tone',
                            'expected': 'conversational',
                            'found': 'overly formal/academic',
                            'severity': 'suggestion'
                        })

                if issues:
                    inconsistencies.append({
                        'section_id': section_id,
                        'chapter': section.get('chapter'),
                        'sequence': section.get('sequence'),
                        'issues': issues
                    })

            except Exception as e:
                logger.error(f"Voice check failed for {section_id}: {e}")

        logger.info(f"Found {len(inconsistencies)} sections with voice issues")

        return inconsistencies

    def citation_verification(
        self,
        section_id: Optional[str] = None,
        chapter: Optional[int] = None,
        min_citations_per_1000_words: int = 2
    ) -> Dict[str, List[Dict]]:
        """
        Verify citation coverage and source reliability.

        Args:
            section_id: Optional specific section to check
            chapter: Optional chapter to limit scope
            min_citations_per_1000_words: Minimum citation density

        Returns:
            Dictionary with citation issues
        """
        logger.info("Running citation verification")

        issues = {
            'uncited_sections': [],
            'weak_coverage': [],
            'low_reliability_sources': [],
            'conflicting_info': []
        }

        # Build query filter
        if section_id:
            filter_clause = f"WHERE id = section:{section_id}"
        elif chapter:
            filter_clause = f"WHERE chapter = {chapter}"
        else:
            filter_clause = ""

        # Check 1: Uncited sections
        query = f"""
        SELECT id, chapter, sequence, word_count
        FROM section
        {filter_clause}
        """

        try:
            sections = self.db.query(query) or []

            for section in sections:
                sec_id = section.get('id')

                # Count citations
                cite_query = f"""
                SELECT count() as cite_count
                FROM section:{sec_id}->cites->source
                """
                cite_result = self.db.query(cite_query)
                cite_count = cite_result[0].get('cite_count', 0) if cite_result else 0

                if cite_count == 0:
                    issues['uncited_sections'].append({
                        'section_id': sec_id,
                        'chapter': section.get('chapter'),
                        'sequence': section.get('sequence'),
                        'severity': 'critical'
                    })
                else:
                    # Check citation density
                    word_count = section.get('word_count', 1000)
                    citations_per_1000 = (cite_count * 1000.0) / word_count

                    if citations_per_1000 < min_citations_per_1000_words:
                        issues['weak_coverage'].append({
                            'section_id': sec_id,
                            'chapter': section.get('chapter'),
                            'sequence': section.get('sequence'),
                            'citations': cite_count,
                            'density': citations_per_1000,
                            'severity': 'warning'
                        })

        except Exception as e:
            logger.error(f"Citation coverage check failed: {e}")

        # Check 2: Low reliability sources
        query = f"""
        SELECT
            section.id as section_id,
            section.chapter,
            section.sequence,
            source.title as source_title,
            source.reliability
        FROM section->cites->source
        WHERE source.reliability = 'low'
        {f"AND section.chapter = {chapter}" if chapter else ""}
        """

        try:
            results = self.db.query(query) or []
            for result in results:
                issues['low_reliability_sources'].append({
                    'section_id': result.get('section_id'),
                    'chapter': result.get('chapter'),
                    'sequence': result.get('sequence'),
                    'source': result.get('source_title'),
                    'reliability': result.get('reliability'),
                    'severity': 'warning'
                })
        except Exception as e:
            logger.error(f"Source reliability check failed: {e}")

        total_issues = sum(len(v) for v in issues.values())
        logger.info(f"Citation verification complete: {total_issues} issues found")

        return issues

    def generate_edit_report(
        self,
        chapter: Optional[int] = None,
        output_file: Optional[str] = None
    ) -> str:
        """
        Generate comprehensive edit report.

        Args:
            chapter: Optional chapter to limit scope
            output_file: Optional file path to save report

        Returns:
            Markdown-formatted edit report
        """
        logger.info("Generating edit report")

        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Get sections to review
        chapter_filter = f"WHERE chapter = {chapter}" if chapter else ""
        sections_query = f"""
        SELECT id, chapter, section, sequence, word_count, status
        FROM section
        {chapter_filter}
        ORDER BY sequence
        """

        sections = self.db.query(sections_query) or []

        total_words = sum(s.get('word_count', 0) for s in sections)

        # Run all checks
        timeline_violations = self.timeline_consistency_check(chapter)
        section_ids = [s['id'] for s in sections]

        # Extract BRD voice requirements (simplified)
        brd_voice = {
            'tone': 'conversational',
            'pov': 'third-person',
            'tense': 'past'
        }

        voice_issues = self.voice_consistency_check(section_ids, brd_voice)
        citation_issues = self.citation_verification(chapter=chapter)

        # Build report
        report_lines = []
        report_lines.append("# Editorial Review Report")
        report_lines.append("")
        report_lines.append("## Overview")
        report_lines.append(f"- Review date: {timestamp}")
        report_lines.append(f"- Sections reviewed: {len(sections)}")
        report_lines.append(f"- Total word count: {total_words:,}")
        if chapter:
            report_lines.append(f"- Scope: Chapter {chapter}")
        report_lines.append("")

        # Critical Issues
        report_lines.append("## Critical Issues (Must Fix)")
        report_lines.append("")

        # Timeline violations
        critical_timeline = sum(
            len([v for v in violations if v.get('severity') == 'critical'])
            for violations in timeline_violations.values()
        )

        if critical_timeline > 0:
            report_lines.append(f"### Timeline Violations ({critical_timeline})")
            report_lines.append("")

            for vtype, violations in timeline_violations.items():
                critical_viol = [v for v in violations if v.get('severity') == 'critical']
                if critical_viol:
                    report_lines.append(f"#### {vtype.replace('_', ' ').title()}")
                    for v in critical_viol:
                        report_lines.append(f"- **{v.get('issue')}**")
                    report_lines.append("")

        # Uncited sections
        if citation_issues['uncited_sections']:
            report_lines.append(f"### Uncited Sections ({len(citation_issues['uncited_sections'])})")
            report_lines.append("")
            for issue in citation_issues['uncited_sections']:
                report_lines.append(
                    f"- Section {issue['chapter']}.{issue['sequence']} "
                    f"(ID: {issue['section_id']}) has no source citations"
                )
            report_lines.append("")

        # Warnings
        report_lines.append("## Warnings (Should Fix)")
        report_lines.append("")

        # Voice inconsistencies
        if voice_issues:
            report_lines.append(f"### Voice Inconsistencies ({len(voice_issues)})")
            report_lines.append("")
            for vi in voice_issues:
                report_lines.append(
                    f"- Section {vi['chapter']}.{vi['sequence']} (ID: {vi['section_id']})"
                )
                for issue in vi['issues']:
                    report_lines.append(
                        f"  - {issue['type'].upper()}: Expected {issue['expected']}, "
                        f"found {issue['found']}"
                    )
            report_lines.append("")

        # Weak citation coverage
        if citation_issues['weak_coverage']:
            report_lines.append(f"### Weak Citation Coverage ({len(citation_issues['weak_coverage'])})")
            report_lines.append("")
            for issue in citation_issues['weak_coverage']:
                report_lines.append(
                    f"- Section {issue['chapter']}.{issue['sequence']}: "
                    f"{issue['citations']} citations "
                    f"({issue['density']:.1f} per 1000 words)"
                )
            report_lines.append("")

        # Low reliability sources
        if citation_issues['low_reliability_sources']:
            report_lines.append(
                f"### Low Reliability Sources ({len(citation_issues['low_reliability_sources'])})"
            )
            report_lines.append("")
            for issue in citation_issues['low_reliability_sources']:
                report_lines.append(
                    f"- Section {issue['chapter']}.{issue['sequence']}: "
                    f"Cites '{issue['source']}' (reliability: {issue['reliability']})"
                )
            report_lines.append("")

        # Summary
        report_lines.append("## Summary")
        report_lines.append("")

        total_critical = critical_timeline + len(citation_issues['uncited_sections'])
        total_warnings = (
            len(voice_issues) +
            len(citation_issues['weak_coverage']) +
            len(citation_issues['low_reliability_sources'])
        )

        report_lines.append(f"- **Critical issues**: {total_critical}")
        report_lines.append(f"- **Warnings**: {total_warnings}")
        report_lines.append("")

        # Recommendations
        report_lines.append("## Recommended Actions")
        report_lines.append("")
        report_lines.append("1. **Immediate**: Fix timeline violations (critical)")
        report_lines.append("2. **Priority**: Add citations to uncited sections")
        report_lines.append("3. **Quality**: Adjust voice inconsistencies")
        report_lines.append("4. **Polish**: Strengthen weak citation coverage")
        report_lines.append("")

        report = "\n".join(report_lines)

        # Save to file if specified
        if output_file:
            try:
                with open(output_file, 'w') as f:
                    f.write(report)
                logger.info(f"Edit report saved to {output_file}")
            except Exception as e:
                logger.error(f"Failed to save report: {e}")

        logger.info("Edit report generation complete")

        return report


def main():
    """Example usage"""
    from config_loader import load_config

    config = load_config()
    db_client = SurrealDBClient(config)

    # Load BRD
    try:
        with open('BRD.md', 'r') as f:
            brd_content = f.read()
    except:
        brd_content = ""

    editor = EditorMethods(db_client, config, brd_content)

    # Generate report
    report = editor.generate_edit_report(
        chapter=1,
        output_file='logs/edit-report.md'
    )

    print(report)


if __name__ == '__main__':
    main()
