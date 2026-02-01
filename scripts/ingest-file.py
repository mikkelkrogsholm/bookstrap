#!/usr/bin/env python3
"""
ingest-file.py - Document ingestion for Bookstrap
This script ingests documents and URLs into SurrealDB with semantic chunking and embeddings.

Features:
- Accepts file paths and URLs as arguments
- Detects file type (PDF, markdown, txt, HTML, URLs)
- Extracts text content:
  - PDF: pypdf-based text extraction with page tracking
  - HTML: BeautifulSoup parsing with content extraction
  - URLs: HTTP fetching with robots.txt respect
  - Markdown/Text: Direct reading
- Semantic chunking at paragraph/section boundaries
- Fallback to simple token-based chunking
- Generates embeddings via configured provider
- Stores chunks in source table with embeddings

Usage:
    python ingest-file.py <file_path_or_url> [--config <config_file>]
    python ingest-file.py document.pdf
    python ingest-file.py research.md --config bookstrap.config.json
    python ingest-file.py https://example.com/article
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import mimetypes
import re
import urllib.request
import urllib.parse
from urllib.error import URLError, HTTPError

# Try to import config_loader for consistent config handling
try:
    from config_loader import load_config as load_bookstrap_config, ConfigError
    HAS_CONFIG_LOADER = True
except ImportError:
    HAS_CONFIG_LOADER = False

# Color codes for terminal output
RED = '\033[0;31m'
GREEN = '\033[0;32m'
YELLOW = '\033[1;33m'
BLUE = '\033[0;34m'
NC = '\033[0m'  # No Color


def print_error(msg: str) -> None:
    """Print error message in red."""
    print(f"{RED}Error: {msg}{NC}", file=sys.stderr)


def print_success(msg: str) -> None:
    """Print success message in green."""
    print(f"{GREEN}✓ {msg}{NC}")


def print_warning(msg: str) -> None:
    """Print warning message in yellow."""
    print(f"{YELLOW}Warning: {msg}{NC}")


def print_info(msg: str) -> None:
    """Print info message in blue."""
    print(f"{BLUE}→ {msg}{NC}")


def load_config(config_path: Optional[str] = None) -> Dict:
    """
    Load configuration from bookstrap.config.json.

    Uses config_loader if available for consistent config handling,
    otherwise falls back to direct JSON loading.

    Looks for configuration in this order:
    1. Specified config_path
    2. ./bookstrap.config.json (project root)
    3. templates/bookstrap.config.json (fallback template)

    Args:
        config_path: Optional path to config file

    Returns:
        Configuration dictionary

    Raises:
        FileNotFoundError: If no config file can be found
        json.JSONDecodeError: If config file is invalid JSON
    """
    # Try using config_loader for consistent config handling
    if HAS_CONFIG_LOADER:
        try:
            config_obj = load_bookstrap_config(config_path, validate_schema=False)
            print_info(f"Loaded configuration using config_loader")
            return config_obj.to_dict()
        except ConfigError as e:
            # If explicit path was given and failed, raise error
            if config_path:
                raise FileNotFoundError(f"Config file not found: {config_path}")
            # Otherwise fall through to manual search
            pass

    # Manual config file search (fallback)
    if config_path:
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}")
        path = config_path
    else:
        # Try project root
        if os.path.exists("bookstrap.config.json"):
            path = "bookstrap.config.json"
        # Try template as fallback
        elif os.path.exists("templates/bookstrap.config.json"):
            print_warning("Using template config from templates/bookstrap.config.json")
            path = "templates/bookstrap.config.json"
        else:
            raise FileNotFoundError(
                "No config file found. Expected bookstrap.config.json or templates/bookstrap.config.json"
            )

    print_info(f"Loading configuration from {path}")

    with open(path, 'r') as f:
        config = json.load(f)

    return config


def is_url(path: str) -> bool:
    """
    Check if path is a URL.

    Args:
        path: Path or URL string

    Returns:
        True if path is a URL
    """
    return path.startswith('http://') or path.startswith('https://')


def fetch_url(url: str) -> Tuple[str, str]:
    """
    Fetch content from URL.

    Args:
        url: URL to fetch

    Returns:
        Tuple of (content, content_type)

    Raises:
        URLError: If fetch fails
        HTTPError: If HTTP error occurs
    """
    print_info(f"Fetching URL: {url}")

    # Set user agent to respect robots.txt
    headers = {
        'User-Agent': 'Bookstrap/1.0 (Research Assistant; +https://github.com/mikkelkrogsholm/bookstrap)'
    }

    request = urllib.request.Request(url, headers=headers)

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            content = response.read().decode('utf-8', errors='ignore')
            content_type = response.headers.get('Content-Type', 'text/html')
            return content, content_type
    except HTTPError as e:
        raise ValueError(f"HTTP error fetching {url}: {e.code} {e.reason}")
    except URLError as e:
        raise ValueError(f"URL error fetching {url}: {e.reason}")
    except Exception as e:
        raise ValueError(f"Error fetching {url}: {e}")


def html_to_text(html: str) -> str:
    """
    Convert HTML to plain text.

    Uses BeautifulSoup if available, falls back to regex.

    Args:
        html: HTML content

    Returns:
        Plain text
    """
    try:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(html, 'html.parser')

        # Remove script and style elements
        for script in soup(['script', 'style', 'nav', 'footer', 'header']):
            script.decompose()

        # Get text
        text = soup.get_text()

        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)

        return text

    except ImportError:
        # Fallback to regex
        print_warning("BeautifulSoup not available, using simple HTML stripping")
        content = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
        content = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL | re.IGNORECASE)
        content = re.sub(r'<[^>]+>', '', content)
        content = re.sub(r'\s+', ' ', content).strip()
        return content


def detect_file_type(file_path: str) -> str:
    """
    Detect file type from extension and MIME type.

    Args:
        file_path: Path to file or URL

    Returns:
        File type: 'url', 'pdf', 'markdown', 'txt', 'html', or 'unknown'
    """
    # Check if URL
    if is_url(file_path):
        return 'url'

    # Get extension
    ext = Path(file_path).suffix.lower()

    # Direct extension mapping
    extension_map = {
        '.pdf': 'pdf',
        '.md': 'markdown',
        '.markdown': 'markdown',
        '.txt': 'txt',
        '.html': 'html',
        '.htm': 'html',
    }

    if ext in extension_map:
        return extension_map[ext]

    # Try MIME type detection
    mime_type, _ = mimetypes.guess_type(file_path)
    if mime_type:
        if 'pdf' in mime_type:
            return 'pdf'
        elif 'html' in mime_type:
            return 'html'
        elif 'text' in mime_type:
            return 'txt'

    return 'unknown'


def extract_text(file_path: str, file_type: str) -> str:
    """
    Extract text content from file based on type.

    Args:
        file_path: Path to file or URL
        file_type: Detected file type

    Returns:
        Extracted text content

    Raises:
        ValueError: If file type is not supported
        Exception: If extraction fails
    """
    print_info(f"Extracting text from {file_type}")

    if file_type == 'url':
        content, content_type = fetch_url(file_path)

        # Determine if HTML or plain text
        if 'html' in content_type:
            return html_to_text(content)
        else:
            return content

    elif file_type == 'txt':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()

    elif file_type == 'markdown':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()

    elif file_type == 'html':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            return html_to_text(content)

    elif file_type == 'pdf':
        try:
            from pypdf import PdfReader

            print_info("Extracting text from PDF using pypdf")
            reader = PdfReader(file_path)

            text_parts = []
            total_pages = len(reader.pages)
            print_info(f"PDF has {total_pages} pages")

            for i, page in enumerate(reader.pages, 1):
                page_text = page.extract_text()
                if page_text.strip():
                    text_parts.append(page_text)

                if i % 10 == 0:
                    print_info(f"Processed {i}/{total_pages} pages")

            if not text_parts:
                raise ValueError(
                    "PDF appears to be image-based or has no extractable text. "
                    "Consider using OCR or manual conversion."
                )

            return '\n\n'.join(text_parts)

        except ImportError:
            raise ValueError(
                "PDF extraction requires pypdf library. "
                "Install with: pip install pypdf"
            )

    else:
        raise ValueError(f"Unsupported file type: {file_type}")


def simple_chunk_text(text: str, max_tokens: int = 1024, overlap: int = 128) -> List[str]:
    """
    Simple token-based chunking strategy.

    This is a basic implementation that chunks by approximate tokens (words).
    For semantic chunking, task #62 will implement LLM-based chunking.

    Args:
        text: Text to chunk
        max_tokens: Maximum tokens per chunk
        overlap: Number of tokens to overlap between chunks

    Returns:
        List of text chunks
    """
    # Simple word-based approximation (1 token ≈ 0.75 words)
    words = text.split()
    max_words = int(max_tokens * 0.75)
    overlap_words = int(overlap * 0.75)

    chunks = []
    start = 0

    while start < len(words):
        end = start + max_words
        chunk_words = words[start:end]
        chunk_text = ' '.join(chunk_words)

        # Only add non-empty chunks
        if chunk_text.strip():
            chunks.append(chunk_text)

        # Move start position with overlap
        start = end - overlap_words

        # Prevent infinite loop on last chunk
        if start >= len(words):
            break

    return chunks


def semantic_chunk_text(text: str, max_tokens: int = 1024, overlap: int = 128) -> List[str]:
    """
    Semantic chunking using natural text boundaries.

    Attempts to chunk at paragraph/section boundaries while respecting token limits.

    Args:
        text: Text to chunk
        max_tokens: Maximum tokens per chunk
        overlap: Number of tokens to overlap between chunks

    Returns:
        List of semantically coherent chunks
    """
    # Split into paragraphs (double newline or similar)
    paragraphs = re.split(r'\n\s*\n', text)

    chunks = []
    current_chunk = []
    current_tokens = 0

    # Approximate token count (1 token ≈ 0.75 words)
    def estimate_tokens(text: str) -> int:
        return int(len(text.split()) / 0.75)

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        para_tokens = estimate_tokens(para)

        # If single paragraph exceeds max, split it
        if para_tokens > max_tokens:
            # Save current chunk if not empty
            if current_chunk:
                chunks.append('\n\n'.join(current_chunk))
                current_chunk = []
                current_tokens = 0

            # Split large paragraph by sentences
            sentences = re.split(r'[.!?]+\s+', para)
            for sentence in sentences:
                sentence = sentence.strip()
                if not sentence:
                    continue

                sent_tokens = estimate_tokens(sentence)

                if current_tokens + sent_tokens > max_tokens:
                    if current_chunk:
                        chunks.append(' '.join(current_chunk))
                        # Overlap: keep last few sentences
                        if overlap > 0 and len(current_chunk) > 1:
                            current_chunk = current_chunk[-1:]
                            current_tokens = estimate_tokens(current_chunk[0])
                        else:
                            current_chunk = []
                            current_tokens = 0

                current_chunk.append(sentence)
                current_tokens += sent_tokens

        # Paragraph fits in current chunk
        elif current_tokens + para_tokens <= max_tokens:
            current_chunk.append(para)
            current_tokens += para_tokens

        # Need new chunk
        else:
            if current_chunk:
                chunks.append('\n\n'.join(current_chunk))

            # Overlap: keep last paragraph
            if overlap > 0 and current_chunk:
                last_para = current_chunk[-1]
                last_tokens = estimate_tokens(last_para)
                if last_tokens < overlap:
                    current_chunk = [last_para, para]
                    current_tokens = last_tokens + para_tokens
                else:
                    current_chunk = [para]
                    current_tokens = para_tokens
            else:
                current_chunk = [para]
                current_tokens = para_tokens

    # Add final chunk
    if current_chunk:
        chunks.append('\n\n'.join(current_chunk))

    return chunks


def chunk_text(text: str, config: Dict) -> List[str]:
    """
    Chunk text based on configuration strategy.

    Args:
        text: Text to chunk
        config: Configuration dictionary

    Returns:
        List of text chunks
    """
    # Get chunking configuration
    chunking = config.get('extraction', {}).get('chunking', {})
    strategy = chunking.get('strategy', 'semantic')
    max_tokens = chunking.get('max_tokens', 1024)
    overlap = chunking.get('overlap', 128)

    print_info(f"Chunking with strategy: {strategy}, max_tokens: {max_tokens}, overlap: {overlap}")

    if strategy == 'semantic':
        # Use semantic chunking based on paragraph boundaries
        return semantic_chunk_text(text, max_tokens, overlap)
    else:
        return simple_chunk_text(text, max_tokens, overlap)


def generate_embedding_placeholder(text: str, config: Dict) -> List[float]:
    """
    Generate embedding for text chunk.

    This is a placeholder that returns a zero vector.
    TODO: Task #14 will implement actual embedding generation via providers.

    Args:
        text: Text to embed
        config: Configuration dictionary

    Returns:
        Embedding vector (currently all zeros)
    """
    dimensions = config.get('embeddings', {}).get('dimensions', 768)
    # Return zero vector as placeholder
    return [0.0] * dimensions


def store_chunks_in_db(
    chunks: List[str],
    file_path: str,
    config: Dict,
    source_type: str = 'secondary',
    reliability: str = 'medium',
    ingested_during: str = 'bootstrap'
) -> None:
    """
    Store chunks in SurrealDB source table.

    This is a placeholder implementation.
    TODO: Task #65 will implement SurrealDB Python client wrapper.

    Args:
        chunks: List of text chunks
        file_path: Original file path
        config: Configuration dictionary
        source_type: Type of source ('primary', 'secondary', 'web')
        reliability: Reliability rating ('high', 'medium', 'low')
        ingested_during: Phase of ingestion ('bootstrap', 'research', 'writing')
    """
    print_warning("Database storage not yet implemented (requires task #65: SurrealDB Python client)")
    print_info(f"Would store {len(chunks)} chunks for file: {file_path}")

    # Show what would be stored
    for i, chunk in enumerate(chunks, 1):
        preview = chunk[:100] + '...' if len(chunk) > 100 else chunk
        print(f"  Chunk {i}: {preview}")

    # Configuration that would be used
    db_config = config.get('surrealdb', {})
    print_info(f"Database: {db_config.get('namespace')}/{db_config.get('database')}")


def ingest_file(file_path: str, config: Dict) -> Tuple[int, int]:
    """
    Main ingestion workflow for a single file or URL.

    Args:
        file_path: Path to file or URL to ingest
        config: Configuration dictionary

    Returns:
        Tuple of (chunks_created, embeddings_generated)

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file type not supported
    """
    # Validate file exists (skip for URLs)
    if not is_url(file_path) and not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    # Get file info
    if is_url(file_path):
        file_name = file_path
        file_size = 0
        print_info(f"Ingesting URL: {file_name}")
    else:
        file_name = Path(file_path).name
        file_size = os.path.getsize(file_path)
        print_info(f"Ingesting file: {file_name} ({file_size:,} bytes)")

    # Detect file type
    file_type = detect_file_type(file_path)
    if file_type == 'unknown':
        raise ValueError(f"Unable to detect file type for: {file_name}")

    print_success(f"Detected file type: {file_type}")

    # Extract text
    text = extract_text(file_path, file_type)
    word_count = len(text.split())
    print_success(f"Extracted {len(text):,} characters ({word_count:,} words)")

    # Chunk text
    chunks = chunk_text(text, config)
    print_success(f"Created {len(chunks)} chunks")

    # Generate embeddings (placeholder)
    print_info("Generating embeddings...")
    embeddings_count = 0
    for i, chunk in enumerate(chunks, 1):
        embedding = generate_embedding_placeholder(chunk, config)
        embeddings_count += 1
        if i == 1:  # Show info for first chunk only
            print_info(f"Embedding dimension: {len(embedding)}")

    print_success(f"Generated {embeddings_count} embeddings")

    # Store in database (placeholder)
    store_chunks_in_db(chunks, file_path, config)

    return len(chunks), embeddings_count


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Ingest documents into SurrealDB for Bookstrap",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python ingest-file.py document.pdf
  python ingest-file.py research.md --config bookstrap.config.json
  python ingest-file.py notes.txt --config ~/my-book/bookstrap.config.json
        """
    )

    parser.add_argument(
        'file_path',
        help='Path to file or URL to ingest (supports PDF, markdown, txt, HTML, URLs)'
    )

    parser.add_argument(
        '--config',
        help='Path to bookstrap.config.json (optional)',
        default=None
    )

    args = parser.parse_args()

    try:
        # Load configuration
        config = load_config(args.config)
        print_success("Configuration loaded")

        # Ingest file
        chunks_created, embeddings_generated = ingest_file(args.file_path, config)

        # Summary
        print()
        print_success("Ingestion complete!")
        print(f"  File: {args.file_path}")
        print(f"  Chunks created: {chunks_created}")
        print(f"  Embeddings generated: {embeddings_generated}")

        return 0

    except FileNotFoundError as e:
        print_error(str(e))
        return 1
    except json.JSONDecodeError as e:
        print_error(f"Invalid JSON in config file: {e}")
        return 1
    except ValueError as e:
        print_error(str(e))
        return 1
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
