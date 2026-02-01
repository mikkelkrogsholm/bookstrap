#!/usr/bin/env python3
"""
export-book.py - Export full book with TOC and metadata

Exports complete manuscript from SurrealDB to:
- Markdown with table of contents
- Plain text manuscript format
- JSON with full metadata
- HTML with navigation

Usage:
    python export-book.py --format markdown --output manuscript.md
    python export-book.py --format html --output manuscript.html
    python export-book.py --format json --output manuscript.json
"""

import argparse
import json
import sys
import os
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime


def generate_toc(chapters: List[Dict[str, Any]], format: str = 'markdown') -> str:
    """
    Generate table of contents.

    Args:
        chapters: List of chapter data
        format: TOC format ('markdown', 'html', 'text')

    Returns:
        Formatted table of contents
    """
    if format == 'markdown':
        lines = ['# Table of Contents', '']
        for chapter in chapters:
            num = chapter.get('chapter_num', 0)
            title = chapter.get('title', f'Chapter {num}')
            lines.append(f'{num}. [{title}](#chapter-{num})')
        return '\n'.join(lines)

    elif format == 'html':
        lines = ['<nav id="toc">', '<h2>Table of Contents</h2>', '<ol>']
        for chapter in chapters:
            num = chapter.get('chapter_num', 0)
            title = chapter.get('title', f'Chapter {num}')
            lines.append(f'  <li><a href="#chapter-{num}">{title}</a></li>')
        lines.extend(['</ol>', '</nav>'])
        return '\n'.join(lines)

    elif format == 'text':
        lines = ['TABLE OF CONTENTS', '', '']
        for chapter in chapters:
            num = chapter.get('chapter_num', 0)
            title = chapter.get('title', f'Chapter {num}')
            lines.append(f'{num}. {title}')
        return '\n'.join(lines)

    return ''


def export_as_markdown(book_data: Dict[str, Any], include_toc: bool = True) -> str:
    """
    Export book as Markdown.

    Args:
        book_data: Book data with chapters
        include_toc: Whether to include table of contents

    Returns:
        Markdown formatted string
    """
    lines = []

    # Add frontmatter
    metadata = book_data.get('metadata', {})
    if metadata:
        lines.append('---')
        for key, value in metadata.items():
            lines.append(f'{key}: {value}')
        lines.append('---')
        lines.append('')

    # Add title
    title = metadata.get('title', 'Untitled Manuscript')
    author = metadata.get('author', 'Unknown Author')
    lines.append(f'# {title}')
    lines.append(f'*by {author}*')
    lines.append('')

    # Add table of contents
    if include_toc:
        chapters = book_data.get('chapters', [])
        toc = generate_toc(chapters, 'markdown')
        lines.append(toc)
        lines.append('')
        lines.append('---')
        lines.append('')

    # Add chapters
    for chapter in book_data.get('chapters', []):
        num = chapter.get('chapter_num', 0)
        title = chapter.get('title', f'Chapter {num}')
        content = chapter.get('content', '')

        lines.append(f'<a name="chapter-{num}"></a>')
        lines.append(f'## Chapter {num}: {title}')
        lines.append('')
        lines.append(content)
        lines.append('')
        lines.append('---')
        lines.append('')

    return '\n'.join(lines)


def export_as_text(book_data: Dict[str, Any], include_toc: bool = True) -> str:
    """
    Export book as plain text manuscript.

    Args:
        book_data: Book data with chapters
        include_toc: Whether to include table of contents

    Returns:
        Plain text string
    """
    lines = []

    # Add title page
    metadata = book_data.get('metadata', {})
    title = metadata.get('title', 'Untitled Manuscript')
    author = metadata.get('author', 'Unknown Author')

    lines.append('')
    lines.append('')
    lines.append(title.upper())
    lines.append('')
    lines.append(f'by {author}')
    lines.append('')
    lines.append('')
    lines.append('')

    # Add TOC
    if include_toc:
        chapters = book_data.get('chapters', [])
        toc = generate_toc(chapters, 'text')
        lines.append(toc)
        lines.append('')
        lines.append('=' * 60)
        lines.append('')
        lines.append('')

    # Add chapters
    for chapter in book_data.get('chapters', []):
        num = chapter.get('chapter_num', 0)
        title = chapter.get('title', f'Chapter {num}')
        content = chapter.get('content', '')

        lines.append(f'CHAPTER {num}')
        lines.append(title.upper())
        lines.append('')
        lines.append(content)
        lines.append('')
        lines.append('')
        lines.append('# # #')
        lines.append('')
        lines.append('')

    return '\n'.join(lines)


def export_as_json(book_data: Dict[str, Any], pretty: bool = True) -> str:
    """
    Export book as JSON.

    Args:
        book_data: Book data
        pretty: Whether to pretty-print

    Returns:
        JSON string
    """
    return json.dumps(book_data, indent=2 if pretty else None)


def export_as_html(book_data: Dict[str, Any], include_toc: bool = True) -> str:
    """
    Export book as HTML.

    Args:
        book_data: Book data with chapters
        include_toc: Whether to include table of contents

    Returns:
        HTML string
    """
    metadata = book_data.get('metadata', {})
    title = metadata.get('title', 'Untitled Manuscript')
    author = metadata.get('author', 'Unknown Author')

    # Build TOC
    toc_html = ''
    if include_toc:
        chapters = book_data.get('chapters', [])
        toc_html = generate_toc(chapters, 'html')

    # Build chapter HTML
    chapters_html = []
    for chapter in book_data.get('chapters', []):
        num = chapter.get('chapter_num', 0)
        chapter_title = chapter.get('title', f'Chapter {num}')
        content = chapter.get('content', '')

        # Simple paragraph conversion
        html_content = content.replace('\n\n', '</p><p>')
        html_content = f'<p>{html_content}</p>'

        chapter_html = f"""
    <section id="chapter-{num}" class="chapter">
        <h2>Chapter {num}: {chapter_title}</h2>
        {html_content}
    </section>
"""
        chapters_html.append(chapter_html)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="author" content="{author}">
    <title>{title}</title>
    <style>
        body {{
            font-family: Georgia, serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 2rem;
            line-height: 1.6;
        }}
        header {{
            text-align: center;
            margin-bottom: 4rem;
        }}
        h1 {{
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
        }}
        .author {{
            font-style: italic;
            font-size: 1.2rem;
            margin-bottom: 2rem;
        }}
        nav#toc {{
            margin: 2rem 0 4rem;
            padding: 1rem;
            background: #f5f5f5;
            border-radius: 5px;
        }}
        nav#toc h2 {{
            margin-top: 0;
        }}
        nav#toc ol {{
            padding-left: 1.5rem;
        }}
        .chapter {{
            margin-bottom: 4rem;
        }}
        .chapter h2 {{
            font-size: 2rem;
            margin-bottom: 2rem;
            text-align: center;
        }}
        .chapter p {{
            margin-bottom: 1rem;
            text-indent: 2rem;
        }}
        .chapter p:first-of-type {{
            text-indent: 0;
        }}
    </style>
</head>
<body>
    <header>
        <h1>{title}</h1>
        <p class="author">by {author}</p>
    </header>

    {toc_html}

    <main>
{''.join(chapters_html)}
    </main>

    <footer>
        <p style="text-align: center; font-style: italic; margin-top: 4rem;">
            Generated by Bookstrap on {datetime.utcnow().strftime('%Y-%m-%d')}
        </p>
    </footer>
</body>
</html>"""

    return html


def query_book_from_db(config: Optional[Dict] = None) -> Dict[str, Any]:
    """
    Query complete book from SurrealDB.

    Args:
        config: Optional configuration

    Returns:
        Book data dictionary
    """
    # This would use surreal_client.py to query all chapters
    # For now, return mock data
    return {
        'metadata': {
            'title': 'Sample Novel',
            'author': 'Jane Author',
            'created': datetime.utcnow().isoformat() + 'Z',
            'wordcount': 85000,
            'status': 'draft'
        },
        'chapters': [
            {
                'chapter_num': 1,
                'title': 'The Beginning',
                'content': 'Sample content for chapter 1...',
                'wordcount': 3500
            },
            {
                'chapter_num': 2,
                'title': 'The Journey',
                'content': 'Sample content for chapter 2...',
                'wordcount': 4200
            },
            {
                'chapter_num': 3,
                'title': 'The Revelation',
                'content': 'Sample content for chapter 3...',
                'wordcount': 3800
            }
        ]
    }


def main():
    """CLI interface for book export."""
    parser = argparse.ArgumentParser(
        description='Export full book with TOC and metadata',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Export as Markdown
  python export-book.py --format markdown --output manuscript.md

  # Export as HTML
  python export-book.py --format html --output manuscript.html

  # Export as JSON
  python export-book.py --format json --output manuscript.json

  # Export without TOC
  python export-book.py --format text --no-toc --output manuscript.txt
        """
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
        '--no-toc',
        action='store_true',
        help='Exclude table of contents'
    )

    args = parser.parse_args()

    try:
        # Load config
        config = None
        if os.path.exists(args.config):
            with open(args.config, 'r') as f:
                config = json.load(f)

        # Query book from database
        print("Querying book from database...", file=sys.stderr)
        book_data = query_book_from_db(config)

        chapter_count = len(book_data.get('chapters', []))
        print(f"Found {chapter_count} chapters", file=sys.stderr)

        # Export based on format
        include_toc = not args.no_toc

        if args.format == 'markdown':
            output = export_as_markdown(book_data, include_toc)
        elif args.format == 'text':
            output = export_as_text(book_data, include_toc)
        elif args.format == 'json':
            output = export_as_json(book_data)
        elif args.format == 'html':
            output = export_as_html(book_data, include_toc)
        else:
            print(f"Error: Unknown format: {args.format}", file=sys.stderr)
            return 1

        # Write output
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output)
            print(f"Exported book to {args.output}", file=sys.stderr)
        else:
            print(output)

        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
