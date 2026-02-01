#!/usr/bin/env python3
"""
Database Migration Support

Handles schema migrations and data transformations for SurrealDB.
"""

import json
import os
import sys
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path
from surreal_client import SurrealDBClient
from logger import get_logger

logger = get_logger(__name__)


class MigrationManager:
    """Manage database schema migrations"""

    def __init__(self, db_client: SurrealDBClient, migrations_dir: str = './migrations'):
        self.db = db_client
        self.migrations_dir = Path(migrations_dir)
        self.migrations_dir.mkdir(exist_ok=True)

    def create_migration(self, name: str, description: str = '') -> str:
        """Create a new migration file"""

        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        filename = f"{timestamp}_{name}.json"
        filepath = self.migrations_dir / filename

        migration = {
            'version': timestamp,
            'name': name,
            'description': description,
            'created_at': datetime.now().isoformat(),
            'up': [],
            'down': []
        }

        with open(filepath, 'w') as f:
            json.dump(migration, f, indent=2)

        logger.info(f"Created migration: {filepath}")
        return str(filepath)

    def list_migrations(self) -> List[Dict]:
        """List all available migrations"""

        migrations = []

        for file in sorted(self.migrations_dir.glob('*.json')):
            try:
                with open(file, 'r') as f:
                    migration = json.load(f)
                    migration['filepath'] = str(file)
                    migrations.append(migration)
            except Exception as e:
                logger.error(f"Failed to load migration {file}: {e}")

        return migrations

    def get_applied_migrations(self) -> List[str]:
        """Get list of applied migrations from database"""

        try:
            result = self.db.query(
                "SELECT version FROM migration ORDER BY version ASC"
            )
            return [m.get('version') for m in result] if result else []
        except Exception as e:
            logger.warning(f"Migrations table doesn't exist yet: {e}")
            self._create_migrations_table()
            return []

    def _create_migrations_table(self):
        """Create migrations tracking table"""

        schema = """
        DEFINE TABLE migration SCHEMAFULL;
        DEFINE FIELD version ON TABLE migration TYPE string;
        DEFINE FIELD name ON TABLE migration TYPE string;
        DEFINE FIELD applied_at ON TABLE migration TYPE datetime;
        DEFINE INDEX migration_version ON TABLE migration COLUMNS version UNIQUE;
        """

        self.db.query(schema)
        logger.info("Created migrations table")

    def pending_migrations(self) -> List[Dict]:
        """Get migrations that haven't been applied yet"""

        applied = set(self.get_applied_migrations())
        all_migrations = self.list_migrations()

        pending = [
            m for m in all_migrations
            if m['version'] not in applied
        ]

        return pending

    def apply_migration(self, migration: Dict) -> bool:
        """Apply a single migration"""

        logger.info(f"Applying migration: {migration['name']} ({migration['version']})")

        try:
            # Execute all 'up' queries
            for query in migration['up']:
                logger.debug(f"Executing: {query[:100]}...")
                self.db.query(query)

            # Record migration
            self.db.query(
                """
                CREATE migration SET
                    version = $version,
                    name = $name,
                    applied_at = time::now()
                """,
                {
                    'version': migration['version'],
                    'name': migration['name']
                }
            )

            logger.info(f"Migration {migration['version']} applied successfully")
            return True

        except Exception as e:
            logger.error(f"Migration failed: {e}")
            return False

    def rollback_migration(self, migration: Dict) -> bool:
        """Rollback a migration"""

        logger.info(f"Rolling back migration: {migration['name']} ({migration['version']})")

        try:
            # Execute all 'down' queries
            for query in migration['down']:
                logger.debug(f"Executing: {query[:100]}...")
                self.db.query(query)

            # Remove migration record
            self.db.query(
                f"DELETE migration WHERE version = '{migration['version']}'"
            )

            logger.info(f"Migration {migration['version']} rolled back successfully")
            return True

        except Exception as e:
            logger.error(f"Rollback failed: {e}")
            return False

    def migrate_up(self, target_version: Optional[str] = None) -> int:
        """Apply all pending migrations up to target version"""

        pending = self.pending_migrations()

        if target_version:
            pending = [m for m in pending if m['version'] <= target_version]

        applied_count = 0

        for migration in pending:
            if self.apply_migration(migration):
                applied_count += 1
            else:
                logger.error(f"Migration stopped at {migration['version']}")
                break

        logger.info(f"Applied {applied_count} migrations")
        return applied_count

    def migrate_down(self, steps: int = 1) -> int:
        """Rollback the last N migrations"""

        applied = self.get_applied_migrations()
        all_migrations = {m['version']: m for m in self.list_migrations()}

        # Get last N applied migrations
        to_rollback = applied[-steps:] if len(applied) >= steps else applied
        to_rollback.reverse()  # Rollback in reverse order

        rolled_back_count = 0

        for version in to_rollback:
            migration = all_migrations.get(version)
            if migration and self.rollback_migration(migration):
                rolled_back_count += 1
            else:
                logger.error(f"Rollback stopped at {version}")
                break

        logger.info(f"Rolled back {rolled_back_count} migrations")
        return rolled_back_count


def main():
    """CLI interface for migrations"""
    import argparse
    from config_loader import load_config

    parser = argparse.ArgumentParser(description='Database Migration Manager')
    subparsers = parser.add_subparsers(dest='command', help='Migration commands')

    # Create migration
    create_parser = subparsers.add_parser('create', help='Create new migration')
    create_parser.add_argument('name', help='Migration name')
    create_parser.add_argument('--description', default='', help='Migration description')

    # List migrations
    subparsers.add_parser('list', help='List all migrations')

    # Show pending
    subparsers.add_parser('pending', help='Show pending migrations')

    # Migrate up
    up_parser = subparsers.add_parser('up', help='Apply pending migrations')
    up_parser.add_argument('--target', help='Target version')

    # Migrate down
    down_parser = subparsers.add_parser('down', help='Rollback migrations')
    down_parser.add_argument('--steps', type=int, default=1, help='Number of migrations to rollback')

    args = parser.parse_args()

    config = load_config()
    db_client = SurrealDBClient(config)
    manager = MigrationManager(db_client)

    if args.command == 'create':
        filepath = manager.create_migration(args.name, args.description)
        print(f"Created migration: {filepath}")
        print("Edit the file to add 'up' and 'down' queries")

    elif args.command == 'list':
        migrations = manager.list_migrations()
        applied = set(manager.get_applied_migrations())

        print("All Migrations:")
        for m in migrations:
            status = "✓" if m['version'] in applied else " "
            print(f"  [{status}] {m['version']} - {m['name']}")

    elif args.command == 'pending':
        pending = manager.pending_migrations()
        print(f"Pending Migrations ({len(pending)}):")
        for m in pending:
            print(f"  - {m['version']} - {m['name']}")

    elif args.command == 'up':
        count = manager.migrate_up(args.target)
        print(f"Applied {count} migrations")

    elif args.command == 'down':
        count = manager.migrate_down(args.steps)
        print(f"Rolled back {count} migrations")

    else:
        parser.print_help()


if __name__ == '__main__':
    main()
