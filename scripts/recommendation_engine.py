#!/usr/bin/env python3
"""
Recommendation Engine

Provides intelligent recommendations for next steps in the workflow.
Used by /bookstrap:status command.
"""

import json
from typing import Dict, List, Any, Optional
from surreal_client import SurrealDBClient
from logger import get_logger

logger = get_logger(__name__)


class RecommendationEngine:
    """Generate workflow recommendations based on project state"""

    def __init__(self, db_client: SurrealDBClient, config: Dict[str, Any]):
        self.db = db_client
        self.config = config

    def get_recommendations(self) -> List[Dict[str, Any]]:
        """
        Get prioritized recommendations for next actions.

        Returns:
            List of recommendations with priority, command, and reason
        """
        logger.info("Generating workflow recommendations")

        recommendations = []

        # Analyze project state
        state = self._analyze_project_state()

        # Generate recommendations based on state
        recommendations.extend(self._check_initialization(state))
        recommendations.extend(self._check_research_gaps(state))
        recommendations.extend(self._check_writing_progress(state))
        recommendations.extend(self._check_editing_needs(state))
        recommendations.extend(self._check_export_readiness(state))

        # Sort by priority
        recommendations.sort(key=lambda x: x['priority'], reverse=True)

        logger.info(f"Generated {len(recommendations)} recommendations")

        return recommendations

    def _analyze_project_state(self) -> Dict[str, Any]:
        """Analyze current project state"""

        state = {
            'has_brd': False,
            'has_sources': 0,
            'has_outline': False,
            'pending_research_tasks': 0,
            'open_knowledge_gaps': 0,
            'pending_write_tasks': 0,
            'draft_sections': 0,
            'edited_sections': 0,
            'total_word_count': 0,
            'citation_coverage': 0.0,
            'entity_count': 0
        }

        try:
            # Check for BRD
            import os
            state['has_brd'] = os.path.exists('BRD.md')

            # Count sources
            sources = self.db.query("SELECT count() as count FROM source")
            state['has_sources'] = sources[0].get('count', 0) if sources else 0

            # Check for outline
            outline_check = self.db.query(
                "SELECT count() as count FROM section WHERE status IN ['pending', 'draft', 'edited']"
            )
            state['has_outline'] = (outline_check[0].get('count', 0) > 0) if outline_check else False

            # Pending research tasks
            research_tasks = self.db.query(
                "SELECT count() as count FROM task WHERE type = 'research' AND status = 'pending'"
            )
            state['pending_research_tasks'] = research_tasks[0].get('count', 0) if research_tasks else 0

            # Open knowledge gaps
            gaps = self.db.query(
                "SELECT count() as count FROM knowledge_gap WHERE resolved = false"
            )
            state['open_knowledge_gaps'] = gaps[0].get('count', 0) if gaps else 0

            # Pending write tasks
            write_tasks = self.db.query(
                "SELECT count() as count FROM task WHERE type = 'write' AND status = 'pending'"
            )
            state['pending_write_tasks'] = write_tasks[0].get('count', 0) if write_tasks else 0

            # Draft sections
            drafts = self.db.query(
                "SELECT count() as count FROM section WHERE status = 'draft'"
            )
            state['draft_sections'] = drafts[0].get('count', 0) if drafts else 0

            # Edited sections
            edited = self.db.query(
                "SELECT count() as count FROM section WHERE status = 'edited'"
            )
            state['edited_sections'] = edited[0].get('count', 0) if edited else 0

            # Total word count
            words = self.db.query(
                "SELECT sum(word_count) as total FROM section"
            )
            state['total_word_count'] = int(words[0].get('total', 0)) if words else 0

            # Entity count
            entities = self.db.query(
                "SELECT count() as count FROM [character, location, event, concept]"
            )
            state['entity_count'] = entities[0].get('count', 0) if entities else 0

        except Exception as e:
            logger.error(f"State analysis error: {e}")

        return state

    def _check_initialization(self, state: Dict) -> List[Dict]:
        """Check if project needs initialization"""

        recs = []

        if not state['has_brd']:
            recs.append({
                'priority': 100,
                'command': '/bookstrap:init',
                'reason': 'No BRD found - initialize project first',
                'category': 'setup',
                'urgency': 'critical'
            })

        if state['has_brd'] and state['has_sources'] == 0:
            recs.append({
                'priority': 90,
                'command': '/bookstrap:ingest',
                'reason': 'No sources ingested - add research material to build corpus',
                'category': 'research',
                'urgency': 'high'
            })

        if state['has_sources'] > 0 and not state['has_outline']:
            recs.append({
                'priority': 85,
                'command': '/bookstrap:outline',
                'reason': f'Sources available ({state["has_sources"]}) - create outline to structure content',
                'category': 'planning',
                'urgency': 'high'
            })

        return recs

    def _check_research_gaps(self, state: Dict) -> List[Dict]:
        """Check for research gaps and pending tasks"""

        recs = []

        if state['open_knowledge_gaps'] > 0:
            if state['pending_research_tasks'] == 0:
                recs.append({
                    'priority': 80,
                    'command': '/bookstrap:plan-research',
                    'reason': f'{state["open_knowledge_gaps"]} knowledge gaps detected - generate research tasks',
                    'category': 'research',
                    'urgency': 'high'
                })
            else:
                recs.append({
                    'priority': 75,
                    'command': '/bookstrap:research-path',
                    'reason': f'{state["pending_research_tasks"]} research tasks pending - resolve knowledge gaps',
                    'category': 'research',
                    'urgency': 'high'
                })

        elif state['pending_research_tasks'] > 0:
            recs.append({
                'priority': 70,
                'command': '/bookstrap:research-path',
                'reason': f'{state["pending_research_tasks"]} research tasks ready to execute',
                'category': 'research',
                'urgency': 'medium'
            })

        return recs

    def _check_writing_progress(self, state: Dict) -> List[Dict]:
        """Check writing progress and suggest next steps"""

        recs = []

        if state['has_outline'] and state['pending_write_tasks'] == 0 and state['draft_sections'] == 0:
            recs.append({
                'priority': 65,
                'command': '/bookstrap:plan-write',
                'reason': 'Outline ready - generate writing tasks from sections',
                'category': 'writing',
                'urgency': 'medium'
            })

        elif state['pending_write_tasks'] > 0:
            recs.append({
                'priority': 60,
                'command': '/bookstrap:write-path',
                'reason': f'{state["pending_write_tasks"]} sections ready to write',
                'category': 'writing',
                'urgency': 'medium'
            })

        return recs

    def _check_editing_needs(self, state: Dict) -> List[Dict]:
        """Check if editing is needed"""

        recs = []

        if state['draft_sections'] >= 3:
            recs.append({
                'priority': 55,
                'command': '/bookstrap:edit-path',
                'reason': f'{state["draft_sections"]} draft sections ready for review',
                'category': 'editing',
                'urgency': 'medium'
            })

        elif state['draft_sections'] > 0 and state['pending_write_tasks'] == 0:
            recs.append({
                'priority': 50,
                'command': '/bookstrap:edit-path',
                'reason': f'All writing complete - review {state["draft_sections"]} draft sections',
                'category': 'editing',
                'urgency': 'medium'
            })

        return recs

    def _check_export_readiness(self, state: Dict) -> List[Dict]:
        """Check if content is ready for export"""

        recs = []

        if state['edited_sections'] >= 5:
            recs.append({
                'priority': 40,
                'command': '/bookstrap:export-chapter',
                'reason': f'{state["edited_sections"]} edited sections ready for export',
                'category': 'export',
                'urgency': 'low'
            })

        if state['edited_sections'] > 0 and state['draft_sections'] == 0:
            recs.append({
                'priority': 35,
                'command': '/bookstrap:export-book',
                'reason': 'All sections edited - ready for full book export',
                'category': 'export',
                'urgency': 'low'
            })

        return recs

    def format_recommendations(self, recommendations: List[Dict]) -> str:
        """Format recommendations for display"""

        if not recommendations:
            return "No specific recommendations - project is up to date!"

        lines = []
        lines.append("## Recommended Next Steps")
        lines.append("")

        # Group by urgency
        critical = [r for r in recommendations if r['urgency'] == 'critical']
        high = [r for r in recommendations if r['urgency'] == 'high']
        medium = [r for r in recommendations if r['urgency'] == 'medium']
        low = [r for r in recommendations if r['urgency'] == 'low']

        if critical:
            lines.append("### Critical")
            for rec in critical:
                lines.append(f"- **`{rec['command']}`**: {rec['reason']}")
            lines.append("")

        if high:
            lines.append("### High Priority")
            for rec in high:
                lines.append(f"- **`{rec['command']}`**: {rec['reason']}")
            lines.append("")

        if medium:
            lines.append("### Medium Priority")
            for rec in medium:
                lines.append(f"- `{rec['command']}`: {rec['reason']}")
            lines.append("")

        if low:
            lines.append("### Optional")
            for rec in low:
                lines.append(f"- `{rec['command']}`: {rec['reason']}")
            lines.append("")

        return "\n".join(lines)


def main():
    """Example usage"""
    from config_loader import load_config

    config = load_config()
    db_client = SurrealDBClient(config)

    engine = RecommendationEngine(db_client, config)

    recommendations = engine.get_recommendations()

    print(engine.format_recommendations(recommendations))


if __name__ == '__main__':
    main()
