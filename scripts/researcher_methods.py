#!/usr/bin/env python3
"""
Researcher Agent Enhanced Methods

Provides specialized methods for the researcher agent:
- Complete source ingestion workflow
- Gap resolution verification
"""

import json
import subprocess
import sys
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from surreal_client import SurrealDBClient
from logger import get_logger

logger = get_logger(__name__)


class ResearcherMethods:
    """Enhanced methods for the researcher agent"""

    def __init__(self, db_client: SurrealDBClient, config: Dict[str, Any]):
        self.db = db_client
        self.config = config

    def source_ingestion_workflow(
        self,
        source_url: str,
        source_title: str,
        source_type: str,
        reliability: str,
        gap_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Complete workflow for ingesting a source.

        Executes the full pipeline:
        1. Fetch/download source content
        2. Chunk the content semantically
        3. Generate embeddings
        4. Store in database
        5. Extract entities
        6. Create relationships
        7. Update timeline
        8. Resolve knowledge gap if applicable

        Args:
            source_url: URL or file path of source
            source_title: Title of the source
            source_type: Type (primary, secondary, web, academic, etc.)
            reliability: Reliability level (high, medium, low)
            gap_id: Optional knowledge gap this resolves

        Returns:
            Dictionary with ingestion results and statistics
        """
        logger.info(f"Starting source ingestion workflow for: {source_title}")

        results = {
            'source_id': None,
            'chunks_created': 0,
            'entities_extracted': {},
            'relationships_created': 0,
            'timeline_events': 0,
            'gap_resolved': False,
            'errors': []
        }

        try:
            # Step 1: Ingest the file
            logger.info("Step 1: Ingesting source file")
            ingest_result = self._ingest_source_file(source_url, source_title)

            if not ingest_result['success']:
                results['errors'].append(f"Ingestion failed: {ingest_result['error']}")
                return results

            source_id = ingest_result['source_id']
            results['source_id'] = source_id
            results['chunks_created'] = ingest_result['chunks_created']

            # Step 2: Extract entities
            logger.info("Step 2: Extracting entities")
            entities = self._extract_entities(source_id)
            results['entities_extracted'] = {
                'characters': len(entities.get('characters', [])),
                'locations': len(entities.get('locations', [])),
                'events': len(entities.get('events', [])),
                'concepts': len(entities.get('concepts', []))
            }

            # Step 3: Create relationships
            logger.info("Step 3: Creating entity relationships")
            rel_count = self._create_relationships(source_id, entities)
            results['relationships_created'] = rel_count

            # Step 4: Update timeline
            logger.info("Step 4: Updating timeline")
            timeline_count = self._update_timeline(entities.get('events', []))
            results['timeline_events'] = timeline_count

            # Step 5: Store metadata
            logger.info("Step 5: Storing source metadata")
            self._store_source_metadata(
                source_id,
                source_type,
                reliability,
                source_url
            )

            # Step 6: Resolve knowledge gap
            if gap_id:
                logger.info(f"Step 6: Resolving knowledge gap {gap_id}")
                gap_resolved = self._resolve_gap(gap_id, source_id)
                results['gap_resolved'] = gap_resolved

            logger.info("Source ingestion workflow completed successfully")

        except Exception as e:
            logger.error(f"Source ingestion workflow failed: {e}")
            results['errors'].append(str(e))

        return results

    def _ingest_source_file(
        self,
        source_url: str,
        source_title: str
    ) -> Dict[str, Any]:
        """Use ingest-file.py to process the source"""

        try:
            # Determine if URL or file
            is_url = source_url.startswith('http://') or source_url.startswith('https://')

            cmd = [
                'python',
                './scripts/ingest-file.py',
                '--title', source_title,
                '--strategy', 'semantic',
                '--max-tokens', '1024',
                '--overlap', '128'
            ]

            if is_url:
                cmd.extend(['--url', source_url])
            else:
                cmd.extend(['--file', source_url])

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )

            # Parse output to get source_id
            output = result.stdout
            source_id = None
            chunks_created = 0

            for line in output.split('\n'):
                if 'source_id:' in line.lower():
                    source_id = line.split(':')[1].strip()
                elif 'chunks created:' in line.lower():
                    chunks_created = int(line.split(':')[1].strip())

            return {
                'success': True,
                'source_id': source_id,
                'chunks_created': chunks_created
            }

        except subprocess.CalledProcessError as e:
            logger.error(f"Ingestion failed: {e.stderr}")
            return {
                'success': False,
                'error': e.stderr
            }
        except Exception as e:
            logger.error(f"Ingestion error: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def _extract_entities(self, source_id: str) -> Dict[str, List[Dict]]:
        """Extract entities from ingested source"""

        try:
            result = subprocess.run(
                [
                    'python',
                    './scripts/extract-entities.py',
                    '--source-id', source_id,
                    '--entity-types', 'character,location,event,concept',
                    '--output', f'/tmp/entities_{source_id}.json'
                ],
                capture_output=True,
                text=True,
                check=True
            )

            # Load extracted entities
            with open(f'/tmp/entities_{source_id}.json', 'r') as f:
                entities = json.load(f)

            return entities

        except Exception as e:
            logger.error(f"Entity extraction failed: {e}")
            return {}

    def _create_relationships(
        self,
        source_id: str,
        entities: Dict[str, List[Dict]]
    ) -> int:
        """Create graph relationships between entities and source"""

        rel_count = 0

        # Source supports concepts
        for concept in entities.get('concepts', []):
            concept_id = concept.get('id')
            if concept_id:
                try:
                    self.db.query(
                        f"RELATE source:{source_id}->supports->concept:{concept_id}"
                    )
                    rel_count += 1
                except Exception as e:
                    logger.error(f"Failed to create relationship: {e}")

        # Events precede/follow relationships
        events = sorted(
            entities.get('events', []),
            key=lambda x: x.get('sequence', 0)
        )

        for i in range(len(events) - 1):
            event1_id = events[i].get('id')
            event2_id = events[i + 1].get('id')

            if event1_id and event2_id:
                try:
                    self.db.query(
                        f"RELATE event:{event1_id}->precedes->event:{event2_id}"
                    )
                    rel_count += 1
                except Exception as e:
                    logger.error(f"Failed to create event relationship: {e}")

        # Character relationships (if mentioned together)
        characters = entities.get('characters', [])
        for i, char1 in enumerate(characters):
            for char2 in characters[i + 1:]:
                char1_id = char1.get('id')
                char2_id = char2.get('id')

                if char1_id and char2_id:
                    try:
                        self.db.query(
                            f"RELATE character:{char1_id}->mentioned_with->character:{char2_id}"
                        )
                        rel_count += 1
                    except Exception as e:
                        logger.debug(f"Character relationship skipped: {e}")

        return rel_count

    def _update_timeline(self, events: List[Dict]) -> int:
        """Update timeline with chronological event sequence"""

        timeline_count = 0

        # Sort events by date if available
        dated_events = [e for e in events if e.get('date')]
        dated_events.sort(key=lambda x: x['date'])

        # Assign sequence numbers
        for i, event in enumerate(dated_events):
            event_id = event.get('id')
            if event_id:
                try:
                    self.db.query(
                        f"""
                        UPDATE event:{event_id} SET
                            sequence = {i + 1},
                            date = $date
                        """,
                        {'date': event['date']}
                    )
                    timeline_count += 1
                except Exception as e:
                    logger.error(f"Failed to update timeline: {e}")

        return timeline_count

    def _store_source_metadata(
        self,
        source_id: str,
        source_type: str,
        reliability: str,
        url: str
    ):
        """Update source record with metadata"""

        try:
            self.db.query(
                f"""
                UPDATE source:{source_id} SET
                    source_type = $source_type,
                    reliability = $reliability,
                    url = $url,
                    ingested_at = time::now(),
                    ingested_during = 'research'
                """,
                {
                    'source_type': source_type,
                    'reliability': reliability,
                    'url': url
                }
            )
        except Exception as e:
            logger.error(f"Failed to store source metadata: {e}")

    def _resolve_gap(self, gap_id: str, source_id: str) -> bool:
        """Mark knowledge gap as resolved"""

        try:
            self.db.query(
                f"""
                UPDATE knowledge_gap:{gap_id} SET
                    resolved = true,
                    resolved_by = source:{source_id},
                    resolved_at = time::now()
                """
            )
            logger.info(f"Resolved knowledge gap: {gap_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to resolve gap: {e}")
            return False

    def verify_gap_resolution(
        self,
        gap_id: str,
        verification_queries: List[Dict[str, Any]]
    ) -> Tuple[bool, List[str]]:
        """
        Verify that a knowledge gap has been adequately resolved.

        Args:
            gap_id: Knowledge gap ID
            verification_queries: List of queries to verify resolution

        Returns:
            Tuple of (is_resolved, list of issues)
        """
        logger.info(f"Verifying resolution of gap {gap_id}")

        issues = []

        # Get the gap details
        gap_query = f"SELECT * FROM knowledge_gap:{gap_id}"
        gap_result = self.db.query(gap_query)

        if not gap_result or len(gap_result) == 0:
            return False, ["Knowledge gap not found"]

        gap = gap_result[0]

        # Check if marked as resolved
        if not gap.get('resolved'):
            issues.append("Gap not marked as resolved")

        # Run verification queries
        for check in verification_queries:
            query = check.get('query')
            min_results = check.get('min_results', 1)
            description = check.get('description', 'Verification check')

            try:
                result = self.db.query(query)
                result_count = len(result) if result else 0

                if result_count < min_results:
                    issues.append(
                        f"{description}: Found {result_count} results, "
                        f"expected at least {min_results}"
                    )

            except Exception as e:
                issues.append(f"{description}: Query failed - {str(e)}")

        is_resolved = len(issues) == 0

        if is_resolved:
            logger.info(f"Gap {gap_id} is adequately resolved")
        else:
            logger.warning(f"Gap {gap_id} resolution incomplete: {len(issues)} issues")
            for issue in issues:
                logger.warning(f"  - {issue}")

        return is_resolved, issues


def main():
    """Example usage"""
    from config_loader import load_config

    config = load_config()
    db_client = SurrealDBClient(config)

    researcher = ResearcherMethods(db_client, config)

    # Example: Ingest a source
    results = researcher.source_ingestion_workflow(
        source_url='https://example.com/article.html',
        source_title='Example Article',
        source_type='web',
        reliability='medium',
        gap_id='gap_001'
    )

    print(f"Ingestion Results:")
    print(f"  Source ID: {results['source_id']}")
    print(f"  Chunks: {results['chunks_created']}")
    print(f"  Entities: {results['entities_extracted']}")
    print(f"  Relationships: {results['relationships_created']}")
    print(f"  Timeline events: {results['timeline_events']}")
    print(f"  Gap resolved: {results['gap_resolved']}")

    if results['errors']:
        print(f"  Errors: {results['errors']}")


if __name__ == '__main__':
    main()
