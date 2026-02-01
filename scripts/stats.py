#!/usr/bin/env python3
"""
stats.py - Statistics query script for corpus analysis

Provides analysis and statistics for Bookstrap content:
- Word counts (total, by chapter, by entity)
- Entity counts (characters, locations, events, concepts)
- Relationship graphs
- Timeline coverage
- Source statistics

Usage:
    python stats.py                          # Show all statistics
    python stats.py --type wordcount         # Word count statistics only
    python stats.py --type entities          # Entity statistics only
    python stats.py --type timeline          # Timeline statistics
    python stats.py --json                   # Output as JSON
"""

import argparse
import json
import sys
import os
from typing import Dict, Any, Optional, List
from datetime import datetime


def query_wordcount_stats(config: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Query word count statistics from database.

    Returns:
        Dictionary with word count statistics
    """
    # This would query SurrealDB for actual stats
    # For now, return mock data
    return {
        'total_words': 85000,
        'by_chapter': [
            {'chapter': 1, 'words': 3500, 'title': 'The Beginning'},
            {'chapter': 2, 'words': 4200, 'title': 'The Journey'},
            {'chapter': 3, 'words': 3800, 'title': 'The Revelation'},
        ],
        'average_per_chapter': 3833,
        'longest_chapter': {'chapter': 2, 'words': 4200},
        'shortest_chapter': {'chapter': 1, 'words': 3500}
    }


def query_entity_stats(config: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Query entity statistics from database.

    Returns:
        Dictionary with entity statistics
    """
    return {
        'total_entities': 156,
        'by_type': {
            'characters': 45,
            'locations': 28,
            'events': 52,
            'concepts': 31
        },
        'relationships': 87,
        'top_characters': [
            {'name': 'Anna', 'mentions': 156},
            {'name': 'Jean', 'mentions': 89},
            {'name': 'Marie', 'mentions': 67}
        ],
        'top_locations': [
            {'name': 'Lyon', 'mentions': 203},
            {'name': 'Paris', 'mentions': 45},
            {'name': 'Safe House', 'mentions': 38}
        ]
    }


def query_timeline_stats(config: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Query timeline statistics from database.

    Returns:
        Dictionary with timeline statistics
    """
    return {
        'total_events': 52,
        'dated_events': 38,
        'relative_events': 14,
        'date_range': {
            'earliest': '1943-01-15',
            'latest': '1943-12-28'
        },
        'events_by_month': [
            {'month': '1943-01', 'count': 8},
            {'month': '1943-02', 'count': 12},
            {'month': '1943-03', 'count': 15}
        ]
    }


def query_source_stats(config: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Query source document statistics.

    Returns:
        Dictionary with source statistics
    """
    return {
        'total_sources': 24,
        'by_type': {
            'pdf': 8,
            'markdown': 10,
            'url': 6
        },
        'total_chunks': 487,
        'average_chunks_per_source': 20
    }


def query_graph_stats(config: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Query relationship graph statistics.

    Returns:
        Dictionary with graph statistics
    """
    return {
        'total_relationships': 87,
        'by_type': {
            'knows': 34,
            'located_in': 18,
            'participates_in': 22,
            'related_to': 13
        },
        'most_connected': [
            {'entity': 'Anna', 'connections': 23},
            {'entity': 'Lyon', 'connections': 18},
            {'entity': 'Resistance Network', 'connections': 15}
        ]
    }


def format_stats_text(stats: Dict[str, Any], stat_type: str) -> str:
    """
    Format statistics as human-readable text.

    Args:
        stats: Statistics dictionary
        stat_type: Type of statistics

    Returns:
        Formatted text string
    """
    lines = []

    if stat_type == 'wordcount':
        lines.append("WORD COUNT STATISTICS")
        lines.append("=" * 50)
        lines.append(f"Total words: {stats['total_words']:,}")
        lines.append(f"Average per chapter: {stats['average_per_chapter']:,}")
        lines.append("")
        lines.append("By chapter:")
        for chapter in stats['by_chapter']:
            lines.append(f"  Chapter {chapter['chapter']}: {chapter['words']:,} words - {chapter['title']}")

    elif stat_type == 'entities':
        lines.append("ENTITY STATISTICS")
        lines.append("=" * 50)
        lines.append(f"Total entities: {stats['total_entities']:,}")
        lines.append("")
        lines.append("By type:")
        for entity_type, count in stats['by_type'].items():
            lines.append(f"  {entity_type.capitalize()}: {count}")
        lines.append("")
        lines.append("Top characters:")
        for char in stats['top_characters']:
            lines.append(f"  {char['name']}: {char['mentions']} mentions")

    elif stat_type == 'timeline':
        lines.append("TIMELINE STATISTICS")
        lines.append("=" * 50)
        lines.append(f"Total events: {stats['total_events']}")
        lines.append(f"Dated events: {stats['dated_events']}")
        lines.append(f"Date range: {stats['date_range']['earliest']} to {stats['date_range']['latest']}")
        lines.append("")
        lines.append("Events by month:")
        for month in stats['events_by_month']:
            lines.append(f"  {month['month']}: {month['count']} events")

    elif stat_type == 'sources':
        lines.append("SOURCE STATISTICS")
        lines.append("=" * 50)
        lines.append(f"Total sources: {stats['total_sources']}")
        lines.append(f"Total chunks: {stats['total_chunks']}")
        lines.append("")
        lines.append("By type:")
        for source_type, count in stats['by_type'].items():
            lines.append(f"  {source_type.upper()}: {count}")

    elif stat_type == 'graph':
        lines.append("RELATIONSHIP GRAPH STATISTICS")
        lines.append("=" * 50)
        lines.append(f"Total relationships: {stats['total_relationships']}")
        lines.append("")
        lines.append("By type:")
        for rel_type, count in stats['by_type'].items():
            lines.append(f"  {rel_type}: {count}")
        lines.append("")
        lines.append("Most connected entities:")
        for entity in stats['most_connected']:
            lines.append(f"  {entity['entity']}: {entity['connections']} connections")

    return '\n'.join(lines)


def main():
    """CLI interface for statistics queries."""
    parser = argparse.ArgumentParser(
        description='Statistics query script for corpus analysis',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Show all statistics
  python stats.py

  # Word count statistics only
  python stats.py --type wordcount

  # Entity statistics as JSON
  python stats.py --type entities --json

  # Timeline statistics
  python stats.py --type timeline

  # All statistics as JSON
  python stats.py --json
        """
    )

    parser.add_argument(
        '--type',
        choices=['wordcount', 'entities', 'timeline', 'sources', 'graph', 'all'],
        default='all',
        help='Type of statistics to display (default: all)'
    )

    parser.add_argument(
        '--json',
        action='store_true',
        help='Output as JSON instead of formatted text'
    )

    parser.add_argument(
        '--config',
        default='bookstrap.config.json',
        help='Path to config file (default: bookstrap.config.json)'
    )

    args = parser.parse_args()

    try:
        # Load config
        config = None
        if os.path.exists(args.config):
            with open(args.config, 'r') as f:
                config = json.load(f)

        # Query statistics based on type
        all_stats = {}

        if args.type in ['wordcount', 'all']:
            all_stats['wordcount'] = query_wordcount_stats(config)

        if args.type in ['entities', 'all']:
            all_stats['entities'] = query_entity_stats(config)

        if args.type in ['timeline', 'all']:
            all_stats['timeline'] = query_timeline_stats(config)

        if args.type in ['sources', 'all']:
            all_stats['sources'] = query_source_stats(config)

        if args.type in ['graph', 'all']:
            all_stats['graph'] = query_graph_stats(config)

        # Output results
        if args.json:
            # JSON output
            output = {
                'generated_at': datetime.utcnow().isoformat() + 'Z',
                'statistics': all_stats
            }
            print(json.dumps(output, indent=2))

        else:
            # Text output
            for stat_type, stats in all_stats.items():
                output = format_stats_text(stats, stat_type)
                print(output)
                print("\n")

        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
