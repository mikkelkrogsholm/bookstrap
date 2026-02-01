#!/usr/bin/env python3
"""
hybrid_rag.py - Hybrid RAG query builder for Bookstrap

Combines multiple retrieval strategies for comprehensive knowledge retrieval:
- Semantic search (vector similarity)
- Graph traversal (relationship-based)
- Timeline queries (temporal ordering)
- Full-text search (keyword matching)

Usage:
    from hybrid_rag import HybridRAG, build_query

    # Initialize RAG system
    rag = HybridRAG(config, surreal_client)

    # Build hybrid query
    results = rag.query("What happened in Lyon during 1943?",
                        strategies=['semantic', 'graph', 'timeline'])

    # Build custom query
    query = build_query(
        semantic_query="resistance operations",
        graph_entities=["Lyon", "Anna"],
        timeline_range=("1943-01-01", "1943-12-31")
    )
"""

import json
import re
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime


class HybridRAG:
    """
    Hybrid RAG query builder combining multiple retrieval strategies.
    """

    def __init__(self, config: Dict[str, Any], surreal_client: Any = None):
        """
        Initialize hybrid RAG system.

        Args:
            config: Configuration dictionary
            surreal_client: SurrealDB client instance (optional)
        """
        self.config = config
        self.db = surreal_client
        self.default_strategies = ['semantic', 'graph', 'timeline']

    def query(self, query_text: str,
             strategies: Optional[List[str]] = None,
             max_results: int = 10,
             min_score: float = 0.7) -> Dict[str, Any]:
        """
        Execute hybrid query combining multiple strategies.

        Args:
            query_text: Natural language query
            strategies: List of strategies to use (default: all)
            max_results: Maximum results per strategy
            min_score: Minimum similarity score (0-1)

        Returns:
            Dictionary containing results from each strategy

        Example:
            results = rag.query("What happened in Lyon during 1943?")
        """
        if strategies is None:
            strategies = self.default_strategies

        results = {
            'query': query_text,
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'strategies_used': strategies,
            'results': {}
        }

        # Extract query components
        entities = self._extract_entities(query_text)
        dates = self._extract_dates(query_text)
        keywords = self._extract_keywords(query_text)

        # Execute each strategy
        if 'semantic' in strategies:
            results['results']['semantic'] = self._semantic_search(
                query_text, max_results, min_score
            )

        if 'graph' in strategies and entities:
            results['results']['graph'] = self._graph_search(
                entities, max_results
            )

        if 'timeline' in strategies and dates:
            results['results']['timeline'] = self._timeline_search(
                dates, entities, max_results
            )

        if 'fulltext' in strategies and keywords:
            results['results']['fulltext'] = self._fulltext_search(
                keywords, max_results
            )

        # Merge and rank results
        results['merged'] = self._merge_results(results['results'])

        return results

    def _extract_entities(self, query: str) -> List[str]:
        """
        Extract potential entity names from query.

        Simple heuristic: capitalized words and quoted strings.
        """
        entities = []

        # Extract quoted strings
        quoted = re.findall(r'"([^"]+)"', query)
        entities.extend(quoted)

        # Extract capitalized words (potential proper nouns)
        words = query.split()
        for word in words:
            word = word.strip('.,!?;:')
            if word and word[0].isupper() and word.lower() not in ['what', 'when', 'where', 'who', 'how', 'why']:
                entities.append(word)

        return list(set(entities))

    def _extract_dates(self, query: str) -> List[str]:
        """
        Extract dates from query.

        Matches patterns like: 1943, 1943-01, 1943-01-15, "during 1943"
        """
        dates = []

        # Match ISO dates (YYYY-MM-DD, YYYY-MM, YYYY)
        iso_dates = re.findall(r'\b(\d{4}(?:-\d{2}(?:-\d{2})?)?)\b', query)
        dates.extend(iso_dates)

        # Match "in/during YYYY"
        year_matches = re.findall(r'(?:in|during)\s+(\d{4})', query, re.IGNORECASE)
        dates.extend(year_matches)

        return list(set(dates))

    def _extract_keywords(self, query: str) -> List[str]:
        """
        Extract keywords from query.

        Removes stop words and returns significant terms.
        """
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
            'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'should', 'could', 'may', 'might', 'must', 'can', 'what',
            'when', 'where', 'who', 'why', 'how'
        }

        words = re.findall(r'\b\w+\b', query.lower())
        keywords = [w for w in words if w not in stop_words and len(w) > 2]

        return keywords

    def _semantic_search(self, query: str, max_results: int, min_score: float) -> List[Dict]:
        """
        Perform semantic vector search.

        Uses embedding similarity to find relevant chunks.
        """
        if not self.db:
            return []

        # This would call generate-embedding.py to get query embedding
        # then use SurrealDB vector search
        # Placeholder implementation:
        return {
            'strategy': 'semantic',
            'query': query,
            'results': [],
            'note': 'Requires embedding generation and vector search'
        }

    def _graph_search(self, entities: List[str], max_results: int) -> List[Dict]:
        """
        Perform graph traversal to find related entities.

        Finds entities connected to query entities via relationships.
        """
        if not self.db:
            return []

        # This would use SurrealDB graph traversal queries
        # Placeholder implementation:
        return {
            'strategy': 'graph',
            'entities': entities,
            'results': [],
            'note': 'Requires SurrealDB graph queries'
        }

    def _timeline_search(self, dates: List[str], entities: List[str], max_results: int) -> List[Dict]:
        """
        Search timeline for events in date range with related entities.
        """
        if not self.db:
            return []

        # This would query timeline table for events
        # Placeholder implementation:
        return {
            'strategy': 'timeline',
            'dates': dates,
            'entities': entities,
            'results': [],
            'note': 'Requires timeline table queries'
        }

    def _fulltext_search(self, keywords: List[str], max_results: int) -> List[Dict]:
        """
        Perform full-text keyword search.
        """
        if not self.db:
            return []

        # This would use SurrealDB full-text search
        # Placeholder implementation:
        return {
            'strategy': 'fulltext',
            'keywords': keywords,
            'results': [],
            'note': 'Requires full-text search implementation'
        }

    def _merge_results(self, strategy_results: Dict[str, Any]) -> List[Dict]:
        """
        Merge and rank results from multiple strategies.

        Uses weighted scoring to combine results.
        """
        # Placeholder: would implement result fusion/ranking
        return {
            'total_results': 0,
            'note': 'Result merging not yet implemented'
        }


def build_query(semantic_query: Optional[str] = None,
               graph_entities: Optional[List[str]] = None,
               timeline_range: Optional[Tuple[str, str]] = None,
               keywords: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Build structured hybrid query from components.

    Args:
        semantic_query: Natural language query for semantic search
        graph_entities: Entity names for graph traversal
        timeline_range: Date range tuple (start, end)
        keywords: Keywords for full-text search

    Returns:
        Structured query dictionary

    Example:
        query = build_query(
            semantic_query="resistance operations",
            graph_entities=["Lyon", "Anna"],
            timeline_range=("1943-01-01", "1943-12-31")
        )
    """
    query = {
        'type': 'hybrid',
        'components': {}
    }

    if semantic_query:
        query['components']['semantic'] = {
            'query': semantic_query
        }

    if graph_entities:
        query['components']['graph'] = {
            'entities': graph_entities
        }

    if timeline_range:
        query['components']['timeline'] = {
            'start_date': timeline_range[0],
            'end_date': timeline_range[1]
        }

    if keywords:
        query['components']['fulltext'] = {
            'keywords': keywords
        }

    return query


def main():
    """CLI interface for hybrid RAG queries."""
    import argparse
    import sys

    parser = argparse.ArgumentParser(
        description='Hybrid RAG query builder',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Natural language query
  python hybrid_rag.py "What happened in Lyon during 1943?"

  # Specify strategies
  python hybrid_rag.py "Anna's operations" --strategies semantic graph

  # Build structured query
  python hybrid_rag.py --entities Lyon Anna --dates 1943-01 1943-12
        """
    )

    parser.add_argument(
        'query',
        nargs='?',
        help='Natural language query'
    )

    parser.add_argument(
        '--strategies',
        nargs='+',
        choices=['semantic', 'graph', 'timeline', 'fulltext'],
        help='Retrieval strategies to use'
    )

    parser.add_argument(
        '--entities',
        nargs='+',
        help='Entity names for graph search'
    )

    parser.add_argument(
        '--dates',
        nargs=2,
        help='Date range for timeline search (start end)'
    )

    parser.add_argument(
        '--keywords',
        nargs='+',
        help='Keywords for full-text search'
    )

    parser.add_argument(
        '--config',
        default='bookstrap.config.json',
        help='Path to config file'
    )

    parser.add_argument(
        '--pretty',
        action='store_true',
        help='Pretty print JSON output'
    )

    args = parser.parse_args()

    try:
        # Load config
        with open(args.config, 'r') as f:
            config = json.load(f)

        # Initialize RAG
        rag = HybridRAG(config)

        # Build query
        if args.query:
            # Natural language query
            results = rag.query(args.query, strategies=args.strategies)
        else:
            # Structured query
            timeline_range = tuple(args.dates) if args.dates else None
            query = build_query(
                graph_entities=args.entities,
                timeline_range=timeline_range,
                keywords=args.keywords
            )
            results = query

        # Output
        print(json.dumps(results, indent=2 if args.pretty else None))
        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
