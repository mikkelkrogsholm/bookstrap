#!/usr/bin/env python3
"""
Relationship and Timeline Visualization Exports

Generate visual representations of database relationships and timelines.
"""

import json
import sys
from typing import Dict, List, Any
from surreal_client import SurrealDBClient
from logger import get_logger

logger = get_logger(__name__)


class VisualizationExporter:
    """Export visualizations in various formats"""

    def __init__(self, db_client: SurrealDBClient):
        self.db = db_client

    def export_relationship_graph(
        self,
        format: str = 'dot',
        output_file: str = 'relationships.dot'
    ):
        """
        Export entity relationships as a graph visualization.

        Args:
            format: Output format (dot, json, mermaid)
            output_file: Output file path
        """
        logger.info(f"Exporting relationship graph as {format}")

        # Get all entities and relationships
        entities = self._get_all_entities()
        relationships = self._get_all_relationships()

        if format == 'dot':
            content = self._generate_graphviz_dot(entities, relationships)
        elif format == 'mermaid':
            content = self._generate_mermaid(entities, relationships)
        elif format == 'json':
            content = json.dumps({
                'entities': entities,
                'relationships': relationships
            }, indent=2)
        else:
            raise ValueError(f"Unknown format: {format}")

        with open(output_file, 'w') as f:
            f.write(content)

        logger.info(f"Exported to {output_file}")

    def _get_all_entities(self) -> List[Dict]:
        """Get all entities from database"""

        entities = []

        for table in ['character', 'location', 'event', 'concept']:
            result = self.db.query(f"SELECT id, name, type FROM {table}")
            if result:
                for entity in result:
                    entity['entity_type'] = table
                    entities.append(entity)

        return entities

    def _get_all_relationships(self) -> List[Dict]:
        """Get all relationships from database"""

        # This is simplified - actual implementation would query edge tables
        relationships = []

        queries = [
            "SELECT in, out, 'knows' as type FROM knows",
            "SELECT in, out, 'precedes' as type FROM precedes",
            "SELECT in, out, 'supports' as type FROM supports",
            "SELECT in, out, 'located_in' as type FROM located_in",
        ]

        for query in queries:
            try:
                result = self.db.query(query)
                if result:
                    relationships.extend(result)
            except:
                pass

        return relationships

    def _generate_graphviz_dot(
        self,
        entities: List[Dict],
        relationships: List[Dict]
    ) -> str:
        """Generate Graphviz DOT format"""

        lines = ["digraph EntityGraph {"]
        lines.append("  rankdir=LR;")
        lines.append("  node [shape=box];")
        lines.append("")

        # Add nodes
        for entity in entities:
            entity_id = entity['id'].replace(':', '_')
            name = entity.get('name', 'Unknown')
            entity_type = entity.get('entity_type', 'unknown')

            color = {
                'character': 'lightblue',
                'location': 'lightgreen',
                'event': 'lightyellow',
                'concept': 'lightcoral'
            }.get(entity_type, 'white')

            lines.append(f'  {entity_id} [label="{name}", style=filled, fillcolor={color}];')

        lines.append("")

        # Add edges
        for rel in relationships:
            source = rel['in'].replace(':', '_')
            target = rel['out'].replace(':', '_')
            rel_type = rel.get('type', 'related')

            lines.append(f'  {source} -> {target} [label="{rel_type}"];')

        lines.append("}")

        return "\n".join(lines)

    def _generate_mermaid(
        self,
        entities: List[Dict],
        relationships: List[Dict]
    ) -> str:
        """Generate Mermaid diagram format"""

        lines = ["graph LR"]

        # Add nodes with styling
        for entity in entities:
            entity_id = entity['id'].replace(':', '_')
            name = entity.get('name', 'Unknown')
            entity_type = entity.get('entity_type', 'unknown')

            if entity_type == 'character':
                lines.append(f'  {entity_id}["{name}"]:::character')
            elif entity_type == 'location':
                lines.append(f'  {entity_id}{{"{name}"}}:::location')
            elif entity_type == 'event':
                lines.append(f'  {entity_id}("{name}"):::event')
            else:
                lines.append(f'  {entity_id}["{name}"]')

        # Add edges
        for rel in relationships:
            source = rel['in'].replace(':', '_')
            target = rel['out'].replace(':', '_')
            rel_type = rel.get('type', 'related')

            lines.append(f'  {source} -->|{rel_type}| {target}')

        # Add styling
        lines.append("")
        lines.append("  classDef character fill:#bbdefb")
        lines.append("  classDef location fill:#c8e6c9")
        lines.append("  classDef event fill:#fff9c4")

        return "\n".join(lines)

    def export_timeline(
        self,
        format: str = 'markdown',
        output_file: str = 'timeline.md'
    ):
        """
        Export timeline visualization.

        Args:
            format: Output format (markdown, json, mermaid)
            output_file: Output file path
        """
        logger.info(f"Exporting timeline as {format}")

        # Get events ordered by sequence
        events = self.db.query("""
            SELECT * FROM event
            ORDER BY sequence ASC
        """) or []

        if format == 'markdown':
            content = self._generate_timeline_markdown(events)
        elif format == 'mermaid':
            content = self._generate_timeline_mermaid(events)
        elif format == 'json':
            content = json.dumps(events, indent=2)
        else:
            raise ValueError(f"Unknown format: {format}")

        with open(output_file, 'w') as f:
            f.write(content)

        logger.info(f"Exported to {output_file}")

    def _generate_timeline_markdown(self, events: List[Dict]) -> str:
        """Generate timeline in markdown format"""

        lines = ["# Timeline\n"]

        for event in events:
            seq = event.get('sequence', 0)
            name = event.get('name', 'Unknown Event')
            date = event.get('date', 'Unknown date')
            desc = event.get('description', '')

            lines.append(f"## {seq}. {name}")
            lines.append(f"**Date:** {date}\n")
            if desc:
                lines.append(desc)
            lines.append("")

        return "\n".join(lines)

    def _generate_timeline_mermaid(self, events: List[Dict]) -> str:
        """Generate timeline in Mermaid format"""

        lines = ["gantt"]
        lines.append("  title Event Timeline")
        lines.append("  dateFormat YYYY-MM-DD")
        lines.append("")

        for event in events:
            name = event.get('name', 'Unknown')
            date = event.get('date', '2026-01-01')

            # Mermaid gantt format
            lines.append(f"  {name} : {date}, 1d")

        return "\n".join(lines)


def main():
    """CLI interface"""
    import argparse
    from config_loader import load_config

    parser = argparse.ArgumentParser(description='Visualization Exporter')
    subparsers = parser.add_subparsers(dest='command')

    # Relationship graph
    graph_parser = subparsers.add_parser('graph', help='Export relationship graph')
    graph_parser.add_argument('--format', choices=['dot', 'mermaid', 'json'],
                              default='dot')
    graph_parser.add_argument('--output', default='relationships.dot')

    # Timeline
    timeline_parser = subparsers.add_parser('timeline', help='Export timeline')
    timeline_parser.add_argument('--format', choices=['markdown', 'mermaid', 'json'],
                                 default='markdown')
    timeline_parser.add_argument('--output', default='timeline.md')

    args = parser.parse_args()

    config = load_config()
    db_client = SurrealDBClient(config)
    exporter = VisualizationExporter(db_client)

    if args.command == 'graph':
        exporter.export_relationship_graph(args.format, args.output)
        print(f"Relationship graph exported to {args.output}")

        if args.format == 'dot':
            print("\nGenerate image with:")
            print(f"  dot -Tpng {args.output} -o relationships.png")

    elif args.command == 'timeline':
        exporter.export_timeline(args.format, args.output)
        print(f"Timeline exported to {args.output}")

    else:
        parser.print_help()


if __name__ == '__main__':
    main()
