#!/usr/bin/env python3
"""
ingest-file.py - Document ingestion for Bookstrap
This script ingests documents into SurrealDB with semantic chunking and embeddings.

Features:
- Accepts file path as argument
- Detects file type (PDF, markdown, txt, HTML)
- Extracts text content
- Performs semantic chunking based on config (max_tokens, overlap)
- Generates embeddings via configured provider
- Stores chunks in source table with embeddings

Usage:
    python ingest-file.py <file_path> [--config <config_file>]
    python ingest-file.py document.pdf
    python ingest-file.py research.md --config bookstrap.config.json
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
    # Try specified path first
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


def detect_file_type(file_path: str) -> str:
    """
    Detect file type from extension and MIME type.

    Args:
        file_path: Path to file

    Returns:
        File type: 'pdf', 'markdown', 'txt', 'html', or 'unknown'
    """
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
        file_path: Path to file
        file_type: Detected file type

    Returns:
        Extracted text content

    Raises:
        ValueError: If file type is not supported
        Exception: If extraction fails
    """
    print_info(f"Extracting text from {file_type} file")

    if file_type == 'txt':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()

    elif file_type == 'markdown':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()

    elif file_type == 'html':
        # Simple HTML tag stripping for now
        # TODO: Use BeautifulSoup for better parsing in future
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            # Remove script and style tags with their content
            content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
            content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL | re.IGNORECASE)
            # Remove HTML tags
            content = re.sub(r'<[^>]+>', '', content)
            # Clean up whitespace
            content = re.sub(r'\s+', ' ', content).strip()
            return content

    elif file_type == 'pdf':
        # PDF extraction not yet implemented - requires PyPDF2 or similar
        raise ValueError(
            "PDF extraction not yet implemented. "
            "Please convert to text or markdown first, or wait for task #64 implementation."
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
        # For now, fall back to simple chunking
        # TODO: Task #62 will implement LLM-based semantic chunking
        print_warning("Semantic chunking not yet implemented, using simple token-based chunking")
        return simple_chunk_text(text, max_tokens, overlap)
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
    Main ingestion workflow for a single file.

    Args:
        file_path: Path to file to ingest
        config: Configuration dictionary

    Returns:
        Tuple of (chunks_created, embeddings_generated)

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file type not supported
    """
    # Validate file exists
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    # Get file info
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
        help='Path to file to ingest'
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
