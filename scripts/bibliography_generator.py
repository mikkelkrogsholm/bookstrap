#!/usr/bin/env python3
"""
Source Bibliography Generator

Generates formatted bibliographies from database sources.
"""

import json
import sys
from typing import Dict, List, Any, Optional
from datetime import datetime
from surreal_client import SurrealDBClient
from logger import get_logger

logger = get_logger(__name__)


class BibliographyGenerator:
    """Generate bibliographies in various formats"""

    def __init__(self, db_client: SurrealDBClient):
        self.db = db_client

    def generate_bibliography(
        self,
        format_style: str = 'chicago',
        filter_by: Optional[str] = None,
        min_reliability: Optional[str] = None
    ) -> str:
        """
        Generate a bibliography from all sources.

        Args:
            format_style: Citation format (chicago, mla, apa)
            filter_by: Optional filter (e.g., 'chapter:3')
            min_reliability: Minimum reliability level

        Returns:
            Formatted bibliography string
        """
        logger.info(f"Generating bibliography in {format_style} format")

        # Get sources
        sources = self._get_sources(filter_by, min_reliability)

        # Sort sources alphabetically by title
        sources.sort(key=lambda x: x.get('title', '').lower())

        # Format bibliography
        if format_style == 'chicago':
            bib = self._format_chicago(sources)
        elif format_style == 'mla':
            bib = self._format_mla(sources)
        elif format_style == 'apa':
            bib = self._format_apa(sources)
        else:
            bib = self._format_simple(sources)

        return bib

    def _get_sources(
        self,
        filter_by: Optional[str],
        min_reliability: Optional[str]
    ) -> List[Dict]:
        """Get sources from database with filters"""

        query = "SELECT * FROM source"
        conditions = []

        if min_reliability:
            reliability_order = {'high': 3, 'medium': 2, 'low': 1}
            min_level = reliability_order.get(min_reliability, 1)

            if min_level >= 2:
                conditions.append("reliability IN ['high', 'medium']")
            elif min_level >= 3:
                conditions.append("reliability = 'high'")

        if filter_by:
            # Parse filter (e.g., 'chapter:3')
            if ':' in filter_by:
                field, value = filter_by.split(':', 1)
                conditions.append(f"{field} = {value}")

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY title ASC"

        return self.db.query(query) or []

    def _format_chicago(self, sources: List[Dict]) -> str:
        """Format in Chicago style"""

        lines = ["# Bibliography\n"]

        for source in sources:
            title = source.get('title', 'Untitled')
            author = source.get('author', 'Unknown')
            source_type = source.get('source_type', 'web')
            url = source.get('url', '')
            year = source.get('year', '')

            if source_type == 'book':
                citation = f"{author}. *{title}*"
                if year:
                    citation += f". {year}"
                citation += "."
            elif source_type == 'academic':
                journal = source.get('journal', '')
                citation = f"{author}. \"{title}.\""
                if journal:
                    citation += f" *{journal}*"
                if year:
                    citation += f" ({year})"
                citation += "."
            else:  # web or other
                citation = f"{author}. \"{title}.\""
                if year:
                    citation += f" {year}."
                if url:
                    citation += f" {url}."

            lines.append(f"- {citation}")

        return "\n".join(lines)

    def _format_mla(self, sources: List[Dict]) -> str:
        """Format in MLA style"""

        lines = ["# Works Cited\n"]

        for source in sources:
            title = source.get('title', 'Untitled')
            author = source.get('author', 'Unknown')
            url = source.get('url', '')
            year = source.get('year', '')

            # MLA: Author. "Title." Year. URL.
            citation = f"{author}. \"{title}.\""
            if year:
                citation += f" {year}."
            if url:
                citation += f" {url}."

            lines.append(f"- {citation}")

        return "\n".join(lines)

    def _format_apa(self, sources: List[Dict]) -> str:
        """Format in APA style"""

        lines = ["# References\n"]

        for source in sources:
            title = source.get('title', 'Untitled')
            author = source.get('author', 'Unknown')
            year = source.get('year', '')
            url = source.get('url', '')

            # APA: Author. (Year). Title. URL
            citation = f"{author}"
            if year:
                citation += f" ({year})"
            citation += f". *{title}*."
            if url:
                citation += f" Retrieved from {url}"

            lines.append(f"- {citation}")

        return "\n".join(lines)

    def _format_simple(self, sources: List[Dict]) -> str:
        """Simple list format"""

        lines = ["# Sources\n"]

        for source in sources:
            title = source.get('title', 'Untitled')
            reliability = source.get('reliability', 'unknown')
            url = source.get('url', '')

            citation = f"**{title}** ({reliability} reliability)"
            if url:
                citation += f"\n  {url}"

            lines.append(f"- {citation}")

        return "\n".join(lines)

    def generate_cited_sources(self, chapter: Optional[int] = None) -> str:
        """Generate list of sources actually cited in manuscript"""

        logger.info("Generating cited sources list")

        query = """
        SELECT DISTINCT
            source.title,
            source.author,
            source.reliability,
            source.url,
            count(section->cites->source) as citation_count
        FROM section->cites->source
        """

        if chapter:
            query += f" WHERE section.chapter = {chapter}"

        query += " GROUP BY source.id, source.title, source.author, source.reliability, source.url"
        query += " ORDER BY citation_count DESC"

        cited_sources = self.db.query(query) or []

        lines = ["# Cited Sources\n"]
        lines.append(f"_Total sources cited: {len(cited_sources)}_\n")

        for source in cited_sources:
            title = source.get('title', 'Untitled')
            count = source.get('citation_count', 0)
            reliability = source.get('reliability', 'unknown')

            citation = f"**{title}** ({count} citations, {reliability} reliability)"

            lines.append(f"- {citation}")

        return "\n".join(lines)


def main():
    """CLI interface"""
    import argparse
    from config_loader import load_config

    parser = argparse.ArgumentParser(description='Bibliography Generator')
    parser.add_argument('--format', choices=['chicago', 'mla', 'apa', 'simple'],
                        default='chicago', help='Citation format')
    parser.add_argument('--chapter', type=int, help='Filter by chapter')
    parser.add_argument('--min-reliability', choices=['high', 'medium', 'low'],
                        help='Minimum source reliability')
    parser.add_argument('--cited-only', action='store_true',
                        help='Only include sources actually cited')
    parser.add_argument('--output', help='Output file path')

    args = parser.parse_args()

    config = load_config()
    db_client = SurrealDBClient(config)
    generator = BibliographyGenerator(db_client)

    if args.cited_only:
        bibliography = generator.generate_cited_sources(args.chapter)
    else:
        filter_by = f"chapter:{args.chapter}" if args.chapter else None
        bibliography = generator.generate_bibliography(
            args.format,
            filter_by,
            args.min_reliability
        )

    if args.output:
        with open(args.output, 'w') as f:
            f.write(bibliography)
        print(f"Bibliography saved to {args.output}")
    else:
        print(bibliography)


if __name__ == '__main__':
    main()
