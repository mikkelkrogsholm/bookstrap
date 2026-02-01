#!/usr/bin/env python3
"""
chunk.py - Standalone semantic chunking utility for Bookstrap

Provides text chunking strategies for document processing:
- Simple token-based chunking
- Semantic chunking at paragraph/section boundaries
- Configurable overlap for context preservation

Usage:
    from chunk import chunk_text, semantic_chunk, simple_chunk

    # Semantic chunking (recommended)
    chunks = semantic_chunk(text, max_tokens=1024, overlap=128)

    # Simple token-based chunking
    chunks = simple_chunk(text, max_tokens=512, overlap=64)

    # With config object
    chunks = chunk_text(text, config)
"""

import re
from typing import List, Dict, Any, Optional


def estimate_tokens(text: str) -> int:
    """
    Estimate token count from text.

    Uses simple word-based approximation (1 token ≈ 0.75 words).
    For more accurate counting, consider using tiktoken library.

    Args:
        text: Text to estimate tokens for

    Returns:
        Estimated token count
    """
    words = text.split()
    return int(len(words) / 0.75)


def simple_chunk(text: str, max_tokens: int = 1024, overlap: int = 128) -> List[str]:
    """
    Simple token-based chunking strategy.

    Splits text into chunks of approximately max_tokens size with overlap.
    Does not consider semantic boundaries.

    Args:
        text: Text to chunk
        max_tokens: Maximum tokens per chunk
        overlap: Number of tokens to overlap between chunks

    Returns:
        List of text chunks

    Example:
        chunks = simple_chunk("Long text here...", max_tokens=512, overlap=64)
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


def semantic_chunk(text: str, max_tokens: int = 1024, overlap: int = 128) -> List[str]:
    """
    Semantic chunking using natural text boundaries.

    Attempts to chunk at paragraph/section boundaries while respecting token limits.
    Preserves semantic coherence by keeping related content together.

    Args:
        text: Text to chunk
        max_tokens: Maximum tokens per chunk
        overlap: Number of tokens to overlap between chunks

    Returns:
        List of semantically coherent chunks

    Example:
        chunks = semantic_chunk(document_text, max_tokens=1024, overlap=128)
    """
    # Split into paragraphs (double newline or similar)
    paragraphs = re.split(r'\n\s*\n', text)

    chunks = []
    current_chunk = []
    current_tokens = 0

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


def chunk_text(text: str, config: Optional[Dict[str, Any]] = None,
               strategy: str = 'semantic', max_tokens: int = 1024,
               overlap: int = 128) -> List[str]:
    """
    Chunk text based on configuration or parameters.

    Args:
        text: Text to chunk
        config: Optional configuration dictionary (takes precedence)
        strategy: Chunking strategy ('semantic' or 'simple')
        max_tokens: Maximum tokens per chunk
        overlap: Number of tokens to overlap between chunks

    Returns:
        List of text chunks

    Example:
        # With config object
        config = {'extraction': {'chunking': {'strategy': 'semantic', 'max_tokens': 512}}}
        chunks = chunk_text(text, config=config)

        # With parameters
        chunks = chunk_text(text, strategy='simple', max_tokens=256, overlap=32)
    """
    # Get chunking configuration if provided
    if config:
        chunking = config.get('extraction', {}).get('chunking', {})
        strategy = chunking.get('strategy', strategy)
        max_tokens = chunking.get('max_tokens', max_tokens)
        overlap = chunking.get('overlap', overlap)

    if strategy == 'semantic':
        return semantic_chunk(text, max_tokens, overlap)
    else:
        return simple_chunk(text, max_tokens, overlap)


def main():
    """CLI interface for testing chunking."""
    import argparse
    import sys

    parser = argparse.ArgumentParser(
        description='Chunk text using semantic or simple strategies',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Semantic chunking from file
  python chunk.py document.txt --strategy semantic --max-tokens 1024

  # Simple chunking from stdin
  echo "Long text here" | python chunk.py --stdin --strategy simple

  # Show token estimates
  python chunk.py file.txt --show-tokens
        """
    )

    parser.add_argument(
        'input',
        nargs='?',
        help='Input file (use - or --stdin for stdin)'
    )

    parser.add_argument(
        '--stdin',
        action='store_true',
        help='Read from stdin'
    )

    parser.add_argument(
        '--strategy',
        choices=['semantic', 'simple'],
        default='semantic',
        help='Chunking strategy (default: semantic)'
    )

    parser.add_argument(
        '--max-tokens',
        type=int,
        default=1024,
        help='Maximum tokens per chunk (default: 1024)'
    )

    parser.add_argument(
        '--overlap',
        type=int,
        default=128,
        help='Token overlap between chunks (default: 128)'
    )

    parser.add_argument(
        '--show-tokens',
        action='store_true',
        help='Show estimated token counts'
    )

    parser.add_argument(
        '--separator',
        default='---',
        help='Separator between chunks (default: ---)'
    )

    args = parser.parse_args()

    # Read input
    if args.stdin or args.input == '-':
        text = sys.stdin.read()
    elif args.input:
        with open(args.input, 'r', encoding='utf-8') as f:
            text = f.read()
    else:
        parser.print_help()
        sys.exit(1)

    # Chunk text
    chunks = chunk_text(text, strategy=args.strategy,
                       max_tokens=args.max_tokens, overlap=args.overlap)

    # Output results
    print(f"Chunked into {len(chunks)} chunks using {args.strategy} strategy", file=sys.stderr)
    print(f"Max tokens: {args.max_tokens}, Overlap: {args.overlap}", file=sys.stderr)
    print("", file=sys.stderr)

    for i, chunk in enumerate(chunks, 1):
        if args.show_tokens:
            tokens = estimate_tokens(chunk)
            print(f"# Chunk {i} ({tokens} tokens)")
        else:
            print(f"# Chunk {i}")

        print(chunk)

        if i < len(chunks):
            print(f"\n{args.separator}\n")

    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main())
