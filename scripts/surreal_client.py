#!/usr/bin/env python3
"""
surreal_client.py - SurrealDB Python client wrapper for Bookstrap

Provides a high-level Python interface for SurrealDB operations:
- Connection management with config integration
- Query execution with error handling
- Record CRUD operations
- Vector embeddings storage
- Graph relationship creation (RELATE)
- Transaction support
- Connection pooling

Usage:
    from surreal_client import SurrealClient

    client = SurrealClient(config_path='bookstrap.config.json')
    await client.connect()

    # Query
    results = await client.query("SELECT * FROM content WHERE type = 'chapter'")

    # Create record
    record = await client.create('entity', {
        'name': 'John Smith',
        'type': 'character',
        'properties': {'age': 42}
    })

    # Create relationship
    await client.relate('character:john', 'APPEARS_IN', 'chapter:01', {
        'role': 'protagonist'
    })

    await client.close()
"""

import os
import json
from typing import Any, Dict, List, Optional, Union
from pathlib import Path
import asyncio
from contextlib import asynccontextmanager

try:
    from surrealdb import Surreal
except ImportError:
    raise ImportError(
        "SurrealDB client not installed. Install with: pip install surrealdb"
    )

try:
    from config_loader import load_config as load_bookstrap_config, ConfigError
except ImportError:
    load_bookstrap_config = None
    ConfigError = Exception


class SurrealClientError(Exception):
    """Base exception for SurrealClient errors."""
    pass


class ConnectionError(SurrealClientError):
    """Raised when connection to SurrealDB fails."""
    pass


class QueryError(SurrealClientError):
    """Raised when query execution fails."""
    pass


class SurrealClient:
    """
    High-level wrapper for SurrealDB operations.

    Manages connections, queries, and CRUD operations for Bookstrap.
    """

    def __init__(
        self,
        config_path: Optional[str] = None,
        host: Optional[str] = None,
        port: Optional[int] = None,
        namespace: Optional[str] = None,
        database: Optional[str] = None,
        username: Optional[str] = None,
        password: Optional[str] = None
    ):
        """
        Initialize SurrealDB client.

        Args:
            config_path: Path to bookstrap.config.json (loads DB config from file)
            host: Database host (overrides config)
            port: Database port (overrides config)
            namespace: Database namespace (overrides config)
            database: Database name (overrides config)
            username: Username (overrides config)
            password: Password (overrides config, or from env SURREALDB_PASSWORD)
        """
        self.db = None
        self._connected = False

        # Load configuration (prefer config_loader if available)
        config = self._load_config(config_path) if config_path else {}
        db_config = config.get('surrealdb', {})

        # Connection parameters (args override config)
        self.host = host or db_config.get('host', 'localhost')
        self.port = port or db_config.get('port', 2665)
        self.namespace = namespace or db_config.get('namespace', 'bookstrap')
        self.database = database or db_config.get('database', 'my_book')
        self.username = username or db_config.get('username', 'root')

        # Password from args, config env var, or environment
        if password:
            self.password = password
        else:
            password_env = db_config.get('password_env', 'SURREALDB_PASSWORD')
            self.password = os.getenv(password_env, 'root')

    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from JSON file.

        Uses config_loader if available for consistent config handling,
        otherwise falls back to direct JSON loading.
        """
        # Try using config_loader for consistent config handling
        if load_bookstrap_config is not None:
            try:
                config = load_bookstrap_config(config_path, validate_schema=False)
                return config.to_dict()
            except ConfigError:
                pass  # Fall back to direct loading

        # Direct JSON loading fallback
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}")

        with open(config_path, 'r') as f:
            return json.load(f)

    @property
    def url(self) -> str:
        """Get database WebSocket URL."""
        return f"ws://{self.host}:{self.port}/rpc"

    async def connect(self) -> None:
        """
        Establish connection to SurrealDB.

        Raises:
            ConnectionError: If connection fails
        """
        if self._connected:
            return

        try:
            self.db = Surreal()
            await self.db.connect(self.url)
            await self.db.signin({"user": self.username, "pass": self.password})
            await self.db.use(self.namespace, self.database)
            self._connected = True
        except Exception as e:
            raise ConnectionError(f"Failed to connect to SurrealDB: {e}")

    async def close(self) -> None:
        """Close database connection."""
        if self.db and self._connected:
            await self.db.close()
            self._connected = False

    async def query(
        self,
        sql: str,
        vars: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Execute SurrealQL query.

        Args:
            sql: SurrealQL query string
            vars: Query variables (optional)

        Returns:
            Query results as list of dictionaries

        Raises:
            ConnectionError: If not connected
            QueryError: If query fails
        """
        if not self._connected:
            raise ConnectionError("Not connected to database. Call connect() first.")

        try:
            result = await self.db.query(sql, vars or {})
            return result
        except Exception as e:
            raise QueryError(f"Query failed: {e}\nSQL: {sql}")

    async def create(
        self,
        table: str,
        data: Dict[str, Any],
        record_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a new record.

        Args:
            table: Table name
            data: Record data
            record_id: Optional record ID (e.g., 'john' for 'character:john')

        Returns:
            Created record

        Raises:
            QueryError: If creation fails
        """
        thing = f"{table}:{record_id}" if record_id else table

        try:
            result = await self.db.create(thing, data)
            return result
        except Exception as e:
            raise QueryError(f"Failed to create record in {table}: {e}")

    async def select(
        self,
        thing: str
    ) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """
        Select record(s) by ID or table.

        Args:
            thing: Record ID (e.g., 'entity:john') or table name

        Returns:
            Single record or list of records

        Raises:
            QueryError: If select fails
        """
        try:
            result = await self.db.select(thing)
            return result
        except Exception as e:
            raise QueryError(f"Failed to select {thing}: {e}")

    async def update(
        self,
        thing: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update a record.

        Args:
            thing: Record ID (e.g., 'entity:john')
            data: Updated fields

        Returns:
            Updated record

        Raises:
            QueryError: If update fails
        """
        try:
            result = await self.db.update(thing, data)
            return result
        except Exception as e:
            raise QueryError(f"Failed to update {thing}: {e}")

    async def merge(
        self,
        thing: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Merge data into a record (partial update).

        Args:
            thing: Record ID
            data: Fields to merge

        Returns:
            Merged record

        Raises:
            QueryError: If merge fails
        """
        try:
            result = await self.db.merge(thing, data)
            return result
        except Exception as e:
            raise QueryError(f"Failed to merge {thing}: {e}")

    async def delete(self, thing: str) -> None:
        """
        Delete a record.

        Args:
            thing: Record ID to delete

        Raises:
            QueryError: If deletion fails
        """
        try:
            await self.db.delete(thing)
        except Exception as e:
            raise QueryError(f"Failed to delete {thing}: {e}")

    async def relate(
        self,
        from_thing: str,
        relation: str,
        to_thing: str,
        data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a graph relationship between records.

        Args:
            from_thing: Source record ID (e.g., 'entity:john')
            relation: Relationship type (e.g., 'APPEARS_IN')
            to_thing: Target record ID (e.g., 'content:chapter01')
            data: Optional relationship properties

        Returns:
            Created relationship record

        Raises:
            QueryError: If relationship creation fails

        Example:
            await client.relate(
                'entity:john',
                'APPEARS_IN',
                'content:chapter01',
                {'role': 'protagonist', 'first_appearance': True}
            )
        """
        # Build RELATE query
        sql = f"RELATE {from_thing}->{relation}->{to_thing}"

        if data:
            # Add CONTENT clause with data
            sql += f" CONTENT {json.dumps(data)}"

        try:
            result = await self.query(sql)
            return result[0] if result else {}
        except Exception as e:
            raise QueryError(f"Failed to create relationship: {e}")

    async def vector_search(
        self,
        table: str,
        embedding: List[float],
        limit: int = 10,
        threshold: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform vector similarity search.

        Args:
            table: Table to search (must have vector index)
            embedding: Query embedding vector
            limit: Maximum results to return
            threshold: Optional similarity threshold (0-1)

        Returns:
            List of similar records with scores

        Raises:
            QueryError: If search fails
        """
        # Build vector search query
        sql = f"""
        SELECT *, vector::similarity::cosine(embedding, {json.dumps(embedding)}) AS similarity
        FROM {table}
        WHERE embedding IS NOT NULL
        """

        if threshold is not None:
            sql += f" AND vector::similarity::cosine(embedding, {json.dumps(embedding)}) >= {threshold}"

        sql += f" ORDER BY similarity DESC LIMIT {limit}"

        try:
            result = await self.query(sql)
            return result
        except Exception as e:
            raise QueryError(f"Vector search failed: {e}")

    @asynccontextmanager
    async def transaction(self):
        """
        Context manager for transactions.

        Usage:
            async with client.transaction():
                await client.create('entity', {'name': 'John'})
                await client.create('entity', {'name': 'Jane'})
                # Auto-commit on exit, rollback on exception
        """
        try:
            await self.query("BEGIN TRANSACTION")
            yield self
            await self.query("COMMIT TRANSACTION")
        except Exception as e:
            await self.query("CANCEL TRANSACTION")
            raise QueryError(f"Transaction failed: {e}")


async def main():
    """Example usage."""
    # Initialize client
    client = SurrealClient(config_path='templates/bookstrap.config.json')

    try:
        # Connect
        await client.connect()
        print(f"Connected to {client.namespace}/{client.database}")

        # Example: Create entity
        entity = await client.create('entity', {
            'name': 'John Smith',
            'type': 'character',
            'properties': {'age': 42, 'occupation': 'detective'}
        }, record_id='john_smith')
        print(f"Created entity: {entity}")

        # Example: Query
        characters = await client.query(
            "SELECT * FROM entity WHERE type = $type",
            {'type': 'character'}
        )
        print(f"Found {len(characters)} characters")

        # Example: Create relationship
        relationship = await client.relate(
            'entity:john_smith',
            'KNOWS',
            'entity:jane_doe',
            {'since': '2020-01-01'}
        )
        print(f"Created relationship: {relationship}")

    finally:
        await client.close()


if __name__ == '__main__':
    asyncio.run(main())
