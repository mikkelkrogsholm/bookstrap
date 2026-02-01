#!/usr/bin/env python3
"""
Writer Agent Enhanced Methods

Provides specialized methods for the writer agent:
- Pre-write consistency checking
- Post-write entity extraction
- Knowledge gap flagging
- Citation tracking
"""

import json
import subprocess
import sys
from typing import Dict, List, Any, Optional, Tuple
from surreal_client import SurrealDBClient
from logger import get_logger

logger = get_logger(__name__)


class WriterMethods:
    """Enhanced methods for the writer agent"""

    def __init__(self, db_client: SurrealDBClient, config: Dict[str, Any]):
        self.db = db_client
        self.config = config

    def pre_write_consistency_check(
        self,
        task_metadata: Dict[str, Any],
        section_id: str
    ) -> Tuple[bool, List[str]]:
        """
        Run pre-write consistency checks before writing a section.

        Args:
            task_metadata: Task metadata containing consistency_checks
            section_id: Section identifier for context

        Returns:
            Tuple of (all_passed, list of violations)
        """
        logger.info(f"Running pre-write consistency checks for section {section_id}")

        violations = []
        consistency_checks = task_metadata.get('consistency_checks', [])

        if isinstance(consistency_checks, str):
            try:
                consistency_checks = json.loads(consistency_checks)
            except json.JSONDecodeError:
                logger.error("Failed to parse consistency_checks JSON")
                return False, ["Failed to parse consistency checks"]

        for check in consistency_checks:
            check_type = check.get('type')
            check_query = check.get('query')
            expected = check.get('expected')
            message = check.get('message', 'Consistency check failed')

            try:
                result = self.db.query(check_query)

                if check_type == 'exists':
                    # Expect at least one result
                    if not result or len(result) == 0:
                        violations.append(f"{message}: No matching records found")

                elif check_type == 'not_exists':
                    # Expect no results
                    if result and len(result) > 0:
                        violations.append(f"{message}: Found {len(result)} matching records")

                elif check_type == 'equals':
                    # Expect specific value
                    if result and len(result) > 0:
                        actual = result[0].get(expected['field'])
                        if actual != expected['value']:
                            violations.append(
                                f"{message}: Expected {expected['value']}, got {actual}"
                            )
                    else:
                        violations.append(f"{message}: No data to check")

                elif check_type == 'count':
                    # Expect specific count
                    count = len(result) if result else 0
                    if count < expected.get('min', 0):
                        violations.append(
                            f"{message}: Found {count}, expected at least {expected['min']}"
                        )
                    if expected.get('max') and count > expected['max']:
                        violations.append(
                            f"{message}: Found {count}, expected at most {expected['max']}"
                        )

            except Exception as e:
                logger.error(f"Consistency check failed: {e}")
                violations.append(f"{message}: Query error - {str(e)}")

        all_passed = len(violations) == 0

        if all_passed:
            logger.info("All pre-write consistency checks passed")
        else:
            logger.warning(f"Found {len(violations)} consistency violations")
            for v in violations:
                logger.warning(f"  - {v}")

        return all_passed, violations

    def post_write_extraction(
        self,
        section_content: str,
        section_id: str,
        chapter: int,
        sequence: int
    ) -> Dict[str, Any]:
        """
        Extract entities from newly written section content.

        Args:
            section_content: The written section text
            section_id: Section database ID
            chapter: Chapter number
            sequence: Sequence number

        Returns:
            Dictionary with extracted entities by type
        """
        logger.info(f"Extracting entities from section {section_id}")

        try:
            # Run entity extraction script
            result = subprocess.run(
                [
                    'python',
                    './scripts/extract-entities.py',
                    '--text', section_content,
                    '--output', '/tmp/entities.json',
                    '--entity-types', 'character,location,event,concept'
                ],
                capture_output=True,
                text=True,
                check=True
            )

            # Load extracted entities
            with open('/tmp/entities.json', 'r') as f:
                entities = json.load(f)

            logger.info(
                f"Extracted {sum(len(v) for v in entities.values())} entities"
            )

            # Store entity relationships to section
            self._link_entities_to_section(entities, section_id)

            return entities

        except subprocess.CalledProcessError as e:
            logger.error(f"Entity extraction failed: {e.stderr}")
            return {}
        except Exception as e:
            logger.error(f"Post-write extraction error: {e}")
            return {}

    def _link_entities_to_section(
        self,
        entities: Dict[str, List[Dict]],
        section_id: str
    ):
        """Create graph relationships between entities and section"""

        # Link characters
        for char in entities.get('characters', []):
            char_id = char.get('id')
            if char_id:
                self.db.query(
                    f"RELATE character:{char_id}->appears_in->section:{section_id}"
                )

        # Link locations
        for loc in entities.get('locations', []):
            loc_id = loc.get('id')
            if loc_id:
                self.db.query(
                    f"RELATE section:{section_id}->located_in->location:{loc_id}"
                )

        # Link events
        for event in entities.get('events', []):
            event_id = event.get('id')
            if event_id:
                self.db.query(
                    f"RELATE section:{section_id}->depicts->event:{event_id}"
                )

        # Link concepts
        for concept in entities.get('concepts', []):
            concept_id = concept.get('id')
            if concept_id:
                self.db.query(
                    f"RELATE section:{section_id}->discusses->concept:{concept_id}"
                )

    def flag_knowledge_gap(
        self,
        question: str,
        context: str,
        required_knowledge: List[str],
        section_ref: Optional[str] = None
    ) -> str:
        """
        Flag a knowledge gap when insufficient information exists.

        Args:
            question: The question that needs answering
            context: Where this knowledge is needed
            required_knowledge: List of specific knowledge items needed
            section_ref: Optional section reference

        Returns:
            Knowledge gap ID
        """
        logger.warning(f"Flagging knowledge gap: {question}")

        gap_data = {
            'question': question,
            'context': context,
            'required_knowledge': required_knowledge,
            'resolved': False,
            'created_at': 'time::now()',
            'section_ref': section_ref
        }

        query = f"""
        CREATE knowledge_gap SET
            question = $question,
            context = $context,
            required_knowledge = $required_knowledge,
            resolved = false,
            created_at = time::now(),
            section_ref = $section_ref
        """

        result = self.db.query(query, gap_data)
        gap_id = result[0]['id'] if result else None

        logger.info(f"Created knowledge gap: {gap_id}")

        return gap_id

    def track_citations(
        self,
        section_id: str,
        source_ids: List[str],
        citation_map: Optional[Dict[int, List[str]]] = None
    ) -> int:
        """
        Track which sources were cited in a section.

        Args:
            section_id: Section database ID
            source_ids: List of source IDs cited
            citation_map: Optional mapping of paragraph number to source IDs

        Returns:
            Number of citations created
        """
        logger.info(f"Tracking citations for section {section_id}")

        citations_created = 0

        for source_id in source_ids:
            try:
                # Create citation relationship
                query = f"""
                RELATE section:{section_id}->cites->source:{source_id} SET
                    cited_at = time::now()
                """
                self.db.query(query)
                citations_created += 1

            except Exception as e:
                logger.error(f"Failed to create citation for {source_id}: {e}")

        # If detailed citation map provided, store it as metadata
        if citation_map:
            try:
                self.db.query(
                    f"""
                    UPDATE section:{section_id} SET
                        citation_map = $citation_map
                    """,
                    {'citation_map': citation_map}
                )
            except Exception as e:
                logger.error(f"Failed to update citation map: {e}")

        logger.info(f"Created {citations_created} citation relationships")

        return citations_created

    def check_knowledge_coverage(
        self,
        required_knowledge: List[str],
        theme_description: str
    ) -> Tuple[bool, List[str], Dict[str, int]]:
        """
        Check if required knowledge exists in the corpus.

        Args:
            required_knowledge: List of required knowledge items
            theme_description: Description for semantic search

        Returns:
            Tuple of (is_sufficient, missing_items, coverage_stats)
        """
        logger.info("Checking knowledge coverage")

        missing_items = []
        coverage_stats = {
            'total_required': len(required_knowledge),
            'found': 0,
            'semantic_matches': 0,
            'exact_matches': 0
        }

        for item in required_knowledge:
            # Check for exact entity matches
            query = f"""
            SELECT * FROM [character, location, event, concept]
            WHERE name CONTAINS $item OR description CONTAINS $item
            LIMIT 1
            """
            result = self.db.query(query, {'item': item})

            if result and len(result) > 0:
                coverage_stats['found'] += 1
                coverage_stats['exact_matches'] += 1
            else:
                # Try semantic search
                # Note: This would need embedding generation in practice
                semantic_query = f"""
                SELECT * FROM chunk
                WHERE content CONTAINS $item
                LIMIT 2
                """
                semantic_result = self.db.query(semantic_query, {'item': item})

                if semantic_result and len(semantic_result) >= 2:
                    coverage_stats['found'] += 1
                    coverage_stats['semantic_matches'] += 1
                else:
                    missing_items.append(item)

        is_sufficient = len(missing_items) == 0

        if is_sufficient:
            logger.info("Knowledge coverage is sufficient")
        else:
            logger.warning(f"Missing knowledge for: {', '.join(missing_items)}")

        return is_sufficient, missing_items, coverage_stats


def main():
    """Example usage"""
    from config_loader import load_config

    config = load_config()
    db_client = SurrealDBClient(config)

    writer = WriterMethods(db_client, config)

    # Example: Check consistency
    task_metadata = {
        'consistency_checks': [
            {
                'type': 'exists',
                'query': "SELECT * FROM character:anna",
                'message': 'Character Anna must exist'
            }
        ]
    }

    passed, violations = writer.pre_write_consistency_check(
        task_metadata,
        'section_test'
    )

    print(f"Consistency check: {'PASSED' if passed else 'FAILED'}")
    if violations:
        for v in violations:
            print(f"  - {v}")


if __name__ == '__main__':
    main()
