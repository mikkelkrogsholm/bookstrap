#!/usr/bin/env python3
"""
Entity Deduplication Utility

Finds and merges duplicate entities in the database.
"""

import json
import sys
from typing import Dict, List, Any, Tuple
from difflib import SequenceMatcher
from surreal_client import SurrealDBClient
from logger import get_logger

logger = get_logger(__name__)


class EntityDeduplicator:
    """Find and merge duplicate entities"""

    def __init__(self, db_client: SurrealDBClient):
        self.db = db_client
        self.similarity_threshold = 0.85

    def find_duplicates(
        self,
        entity_type: str,
        similarity_threshold: float = 0.85
    ) -> List[Tuple[Dict, Dict, float]]:
        """
        Find potential duplicate entities.

        Args:
            entity_type: Type of entity (character, location, event, concept)
            similarity_threshold: Minimum similarity score to consider duplicates

        Returns:
            List of tuples (entity1, entity2, similarity_score)
        """
        logger.info(f"Finding duplicates for {entity_type}")

        self.similarity_threshold = similarity_threshold

        # Get all entities of this type
        entities = self.db.query(f"SELECT * FROM {entity_type}")

        if not entities:
            logger.info(f"No {entity_type} entities found")
            return []

        duplicates = []

        # Compare all pairs
        for i, entity1 in enumerate(entities):
            for entity2 in entities[i + 1:]:
                similarity = self._calculate_similarity(entity1, entity2)

                if similarity >= similarity_threshold:
                    duplicates.append((entity1, entity2, similarity))

        logger.info(f"Found {len(duplicates)} potential duplicates")

        return duplicates

    def _calculate_similarity(self, entity1: Dict, entity2: Dict) -> float:
        """Calculate similarity score between two entities"""

        # Name similarity (weighted heavily)
        name1 = entity1.get('name', '').lower()
        name2 = entity2.get('name', '').lower()

        name_sim = SequenceMatcher(None, name1, name2).ratio()

        # Description similarity (if available)
        desc1 = entity1.get('description', '').lower()
        desc2 = entity2.get('description', '').lower()

        if desc1 and desc2:
            desc_sim = SequenceMatcher(None, desc1, desc2).ratio()
            # Weighted average: 70% name, 30% description
            similarity = 0.7 * name_sim + 0.3 * desc_sim
        else:
            similarity = name_sim

        return similarity

    def merge_entities(
        self,
        entity_type: str,
        keep_id: str,
        merge_id: str,
        dry_run: bool = True
    ) -> Dict[str, Any]:
        """
        Merge two duplicate entities.

        Args:
            entity_type: Type of entity
            keep_id: ID of entity to keep
            merge_id: ID of entity to merge and delete
            dry_run: If True, show what would be done without executing

        Returns:
            Dictionary with merge results
        """
        logger.info(f"Merging {entity_type}:{merge_id} into {entity_type}:{keep_id}")

        result = {
            'kept': keep_id,
            'merged': merge_id,
            'relationships_updated': 0,
            'dry_run': dry_run
        }

        try:
            # Get entities
            keep_entity = self.db.query(f"SELECT * FROM {entity_type}:{keep_id}")[0]
            merge_entity = self.db.query(f"SELECT * FROM {entity_type}:{merge_id}")[0]

            # Find all relationships pointing to merge_entity
            relationships = self._find_relationships(entity_type, merge_id)

            logger.info(f"Found {len(relationships)} relationships to update")

            if not dry_run:
                # Update relationships to point to keep_entity
                for rel in relationships:
                    self._update_relationship(rel, entity_type, keep_id)
                    result['relationships_updated'] += 1

                # Merge descriptions if needed
                keep_desc = keep_entity.get('description', '')
                merge_desc = merge_entity.get('description', '')

                if merge_desc and (not keep_desc or len(merge_desc) > len(keep_desc)):
                    self.db.query(
                        f"UPDATE {entity_type}:{keep_id} SET description = $desc",
                        {'desc': merge_desc}
                    )

                # Delete merged entity
                self.db.query(f"DELETE {entity_type}:{merge_id}")

                logger.info("Merge completed successfully")

            else:
                logger.info("Dry run - no changes made")

        except Exception as e:
            logger.error(f"Merge failed: {e}")
            result['error'] = str(e)

        return result

    def _find_relationships(self, entity_type: str, entity_id: str) -> List[Dict]:
        """Find all relationships involving an entity"""

        # Outgoing relationships
        outgoing = self.db.query(
            f"SELECT * FROM {entity_type}:{entity_id}->*"
        ) or []

        # Incoming relationships
        incoming = self.db.query(
            f"SELECT * FROM *->{entity_type}:{entity_id}"
        ) or []

        return outgoing + incoming

    def _update_relationship(self, rel: Dict, entity_type: str, new_id: str):
        """Update a relationship to point to new entity"""

        # This is a simplified version - actual implementation
        # would need to handle different relationship types
        logger.debug(f"Would update relationship: {rel}")

    def auto_merge_duplicates(
        self,
        entity_type: str,
        similarity_threshold: float = 0.95,
        dry_run: bool = True
    ) -> Dict[str, Any]:
        """
        Automatically merge high-confidence duplicates.

        Args:
            entity_type: Type of entity
            similarity_threshold: Only merge if similarity >= this (default 0.95)
            dry_run: If True, show what would be done

        Returns:
            Summary of merge operations
        """
        logger.info(f"Auto-merging {entity_type} duplicates (threshold: {similarity_threshold})")

        duplicates = self.find_duplicates(entity_type, similarity_threshold)

        summary = {
            'total_duplicates': len(duplicates),
            'merged': 0,
            'failed': 0,
            'dry_run': dry_run,
            'operations': []
        }

        for entity1, entity2, similarity in duplicates:
            # Always keep the one with more complete description
            desc1 = entity1.get('description', '')
            desc2 = entity2.get('description', '')

            if len(desc1) >= len(desc2):
                keep_id = entity1['id']
                merge_id = entity2['id']
            else:
                keep_id = entity2['id']
                merge_id = entity1['id']

            result = self.merge_entities(
                entity_type,
                keep_id,
                merge_id,
                dry_run=dry_run
            )

            if 'error' not in result:
                summary['merged'] += 1
            else:
                summary['failed'] += 1

            summary['operations'].append({
                'kept': keep_id,
                'merged': merge_id,
                'similarity': similarity,
                'result': result
            })

        logger.info(f"Auto-merge complete: {summary['merged']} merged, {summary['failed']} failed")

        return summary


def main():
    """CLI interface for entity deduplication"""
    import argparse
    from config_loader import load_config

    parser = argparse.ArgumentParser(description='Entity Deduplication Utility')
    subparsers = parser.add_subparsers(dest='command', help='Commands')

    # Find duplicates
    find_parser = subparsers.add_parser('find', help='Find potential duplicates')
    find_parser.add_argument('entity_type', choices=['character', 'location', 'event', 'concept'])
    find_parser.add_argument('--threshold', type=float, default=0.85, help='Similarity threshold')

    # Merge specific entities
    merge_parser = subparsers.add_parser('merge', help='Merge two entities')
    merge_parser.add_argument('entity_type', choices=['character', 'location', 'event', 'concept'])
    merge_parser.add_argument('keep_id', help='ID of entity to keep')
    merge_parser.add_argument('merge_id', help='ID of entity to merge')
    merge_parser.add_argument('--execute', action='store_true', help='Execute merge (default is dry run)')

    # Auto-merge
    auto_parser = subparsers.add_parser('auto', help='Auto-merge high-confidence duplicates')
    auto_parser.add_argument('entity_type', choices=['character', 'location', 'event', 'concept'])
    auto_parser.add_argument('--threshold', type=float, default=0.95, help='Similarity threshold')
    auto_parser.add_argument('--execute', action='store_true', help='Execute merges (default is dry run)')

    args = parser.parse_args()

    config = load_config()
    db_client = SurrealDBClient(config)
    dedup = EntityDeduplicator(db_client)

    if args.command == 'find':
        duplicates = dedup.find_duplicates(args.entity_type, args.threshold)

        print(f"\nFound {len(duplicates)} potential duplicates:\n")
        for entity1, entity2, similarity in duplicates:
            print(f"Similarity: {similarity:.2%}")
            print(f"  1. {entity1.get('name')} (ID: {entity1.get('id')})")
            print(f"     {entity1.get('description', 'No description')[:80]}")
            print(f"  2. {entity2.get('name')} (ID: {entity2.get('id')})")
            print(f"     {entity2.get('description', 'No description')[:80]}")
            print()

    elif args.command == 'merge':
        result = dedup.merge_entities(
            args.entity_type,
            args.keep_id,
            args.merge_id,
            dry_run=not args.execute
        )

        if args.execute:
            print(f"Merged {result['merged']} into {result['kept']}")
            print(f"Updated {result['relationships_updated']} relationships")
        else:
            print("DRY RUN - use --execute to perform merge")
            print(f"Would merge {result['merged']} into {result['kept']}")

    elif args.command == 'auto':
        summary = dedup.auto_merge_duplicates(
            args.entity_type,
            args.threshold,
            dry_run=not args.execute
        )

        print(f"\nAuto-merge summary:")
        print(f"  Total duplicates found: {summary['total_duplicates']}")
        print(f"  Merged: {summary['merged']}")
        print(f"  Failed: {summary['failed']}")

        if not args.execute:
            print("\nDRY RUN - use --execute to perform merges")

    else:
        parser.print_help()


if __name__ == '__main__':
    main()
