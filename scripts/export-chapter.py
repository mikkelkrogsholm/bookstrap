#!/usr/bin/env python3
"""
export-chapter.py - Export individual chapters to various formats

Exports chapters from SurrealDB to:
- Markdown (.md)
- Plain text (.txt)
- JSON (with metadata)
- HTML (basic formatting)

Usage:
    python export-chapter.py --chapter 3 --format markdown --output chapter-03.md
    python export-chapter.py --chapter 3 --format json --output chapter-03.json
    python export-chapter.py --chapter 3 --format html --output chapter-03.html
"""

import argparse
import json
import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime


def export_as_markdown(chapter_data: Dict[str, Any], include_metadata: bool = True) -> str:
    """
    Export chapter as Markdown.

    Args:
        chapter_data: Chapter data dictionary
        include_metadata: Whether to include YAML frontmatter

    Returns:
        Markdown formatted string
    """
    lines = []

    if include_metadata:
        # Add YAML frontmatter
        lines.append('---')
        for key, value in chapter_data.get('metadata', {}).items():
            lines.append(f'{key}: {value}')
        lines.append('---')
        lines.append('')

    # Add chapter title
    chapter_num = chapter_data.get('chapter_num', 1)
    title = chapter_data.get('title', f'Chapter {chapter_num}')
    lines.append(f'# Chapter {chapter_num}: {title}')
    lines.append('')

    # Add content
    content = chapter_data.get('content', '')
    lines.append(content)

    return '\n'.join(lines)


def export_as_text(chapter_data: Dict[str, Any]) -> str:
    """
    Export chapter as plain text.

    Args:
        chapter_data: Chapter data dictionary

    Returns:
        Plain text string
    """
    lines = []

    # Add chapter title
    chapter_num = chapter_data.get('chapter_num', 1)
    title = chapter_data.get('title', f'Chapter {chapter_num}')
    lines.append(f'CHAPTER {chapter_num}: {title.upper()}')
    lines.append('')

    # Add content
    content = chapter_data.get('content', '')
    lines.append(content)

    return '\n'.join(lines)


def export_as_json(chapter_data: Dict[str, Any], pretty: bool = True) -> str:
    """
    Export chapter as JSON.

    Args:
        chapter_data: Chapter data dictionary
        pretty: Whether to pretty-print JSON

    Returns:
        JSON string
    """
    return json.dumps(chapter_data, indent=2 if pretty else None)


def export_as_html(chapter_data: Dict[str, Any]) -> str:
    """
    Export chapter as HTML.

    Args:
        chapter_data: Chapter data dictionary

    Returns:
        HTML string
    """
    chapter_num = chapter_data.get('chapter_num', 1)
    title = chapter_data.get('title', f'Chapter {chapter_num}')
    content = chapter_data.get('content', '')

    # Convert markdown-style formatting to HTML
    # This is a simple conversion - for full markdown support, use a library
    html_content = content
    html_content = html_content.replace('\n\n', '</p><p>')
    html_content = f'<p>{html_content}</p>'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Chapter {chapter_num}: {title}</title>
    <style>
        body {{
            font-family: Georgia, serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 2rem;
            line-height: 1.6;
        }}
        h1 {{
            font-size: 2rem;
            margin-bottom: 2rem;
            text-align: center;
        }}
        p {{
            margin-bottom: 1rem;
            text-indent: 2rem;
        }}
        p:first-of-type {{
            text-indent: 0;
        }}
    </style>
</head>
<body>
    <h1>Chapter {chapter_num}: {title}</h1>
    {html_content}
</body>
</html>"""

    return html


def query_chapter_from_db(chapter_num: int, config: Optional[Dict] = None) -> Optional[Dict[str, Any]]:
    """
    Query chapter from SurrealDB.

    Args:
        chapter_num: Chapter number to query
        config: Optional configuration dictionary

    Returns:
        Chapter data dictionary or None if not found
    """
    # This would use surreal_client.py to query the database
    # For now, return mock data
    return {
        'chapter_num': chapter_num,
        'title': f'Sample Chapter {chapter_num}',
        'content': 'Sample content for the chapter...',
        'metadata': {
            'wordcount': 3500,
            'status': 'draft',
            'created': datetime.utcnow().isoformat() + 'Z'
        }
    }


def main():
    """CLI interface for chapter export."""
    parser = argparse.ArgumentParser(
        description='Export individual chapters to various formats',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Export as Markdown
  python export-chapter.py --chapter 3 --format markdown --output chapter-03.md

  # Export as JSON
  python export-chapter.py --chapter 3 --format json --output chapter-03.json

  # Export as HTML
  python export-chapter.py --chapter 3 --format html --output chapter-03.html

  # Export to stdout
  python export-chapter.py --chapter 3 --format text
        """
    )

    parser.add_argument(
        '--chapter',
        type=int,
        required=True,
        help='Chapter number to export'
    )

    parser.add_argument(
        '--format',
        choices=['markdown', 'text', 'json', 'html'],
        default='markdown',
        help='Export format (default: markdown)'
    )

    parser.add_argument(
        '--output',
        help='Output file (default: stdout)'
    )

    parser.add_argument(
        '--config',
        default='bookstrap.config.json',
        help='Path to config file (default: bookstrap.config.json)'
    )

    parser.add_argument(
        '--no-metadata',
        action='store_true',
        help='Exclude metadata from markdown export'
    )

    args = parser.parse_args()

    try:
        # Load config
        config = None
        if os.path.exists(args.config):
            with open(args.config, 'r') as f:
                config = json.load(f)

        # Query chapter from database
        print(f"Querying chapter {args.chapter} from database...", file=sys.stderr)
        chapter_data = query_chapter_from_db(args.chapter, config)

        if not chapter_data:
            print(f"Error: Chapter {args.chapter} not found", file=sys.stderr)
            return 1

        # Export based on format
        if args.format == 'markdown':
            output = export_as_markdown(chapter_data, include_metadata=not args.no_metadata)
        elif args.format == 'text':
            output = export_as_text(chapter_data)
        elif args.format == 'json':
            output = export_as_json(chapter_data)
        elif args.format == 'html':
            output = export_as_html(chapter_data)
        else:
            print(f"Error: Unknown format: {args.format}", file=sys.stderr)
            return 1

        # Write output
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output)
            print(f"Exported chapter {args.chapter} to {args.output}", file=sys.stderr)
        else:
            print(output)

        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
