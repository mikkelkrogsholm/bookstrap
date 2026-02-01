#!/usr/bin/env python3
"""
embed.py - Standalone embedding generation wrapper for Bookstrap

Wrapper around generate-embedding.py for easy programmatic access.
Provides simple interface for generating embeddings from Python code.

Usage:
    from embed import generate_embedding, batch_embed

    # Single text
    embedding = generate_embedding("Text to embed", config)

    # Batch processing
    texts = ["text 1", "text 2", "text 3"]
    embeddings = batch_embed(texts, config)
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional


class EmbeddingError(Exception):
    """Raised when embedding generation fails."""
    pass


def generate_embedding(text: str, config: Optional[Dict[str, Any]] = None,
                      config_path: str = 'bookstrap.config.json') -> List[float]:
    """
    Generate embedding for a single text using configured provider.

    Args:
        text: Text to embed
        config: Optional config dictionary (if not provided, loads from file)
        config_path: Path to config file (default: bookstrap.config.json)

    Returns:
        Embedding vector as list of floats

    Raises:
        EmbeddingError: If embedding generation fails

    Example:
        embedding = generate_embedding("Knowledge representation", config)
        print(f"Generated {len(embedding)}-dimensional embedding")
    """
    if not text or not text.strip():
        raise EmbeddingError("Input text is empty")

    # Find generate-embedding.py script
    script_dir = Path(__file__).parent
    embedding_script = script_dir / 'generate-embedding.py'

    if not embedding_script.exists():
        raise EmbeddingError(f"generate-embedding.py not found at {embedding_script}")

    # Build command
    cmd = [sys.executable, str(embedding_script)]

    if config:
        # Write config to temp file
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(config, f)
            temp_config = f.name

        cmd.extend(['--config', temp_config])
    else:
        cmd.extend(['--config', config_path])

    cmd.append(text)

    try:
        # Run embedding script
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode != 0:
            raise EmbeddingError(f"Embedding generation failed: {result.stderr}")

        # Parse JSON output
        output = json.loads(result.stdout)
        return output['embedding']

    except subprocess.TimeoutExpired:
        raise EmbeddingError("Embedding generation timed out after 60 seconds")
    except json.JSONDecodeError as e:
        raise EmbeddingError(f"Failed to parse embedding output: {e}")
    except Exception as e:
        raise EmbeddingError(f"Embedding generation error: {e}")
    finally:
        # Clean up temp config if created
        if config:
            import os
            try:
                os.unlink(temp_config)
            except:
                pass


def batch_embed(texts: List[str], config: Optional[Dict[str, Any]] = None,
               config_path: str = 'bookstrap.config.json',
               show_progress: bool = False) -> List[List[float]]:
    """
    Generate embeddings for multiple texts in batch.

    Args:
        texts: List of texts to embed
        config: Optional config dictionary
        config_path: Path to config file
        show_progress: Whether to print progress messages

    Returns:
        List of embedding vectors

    Raises:
        EmbeddingError: If any embedding generation fails

    Example:
        texts = ["text 1", "text 2", "text 3"]
        embeddings = batch_embed(texts, config, show_progress=True)
    """
    embeddings = []

    for i, text in enumerate(texts, 1):
        if show_progress:
            print(f"Embedding {i}/{len(texts)}...", file=sys.stderr)

        try:
            embedding = generate_embedding(text, config, config_path)
            embeddings.append(embedding)
        except EmbeddingError as e:
            raise EmbeddingError(f"Failed to embed text {i}: {e}")

    return embeddings


def get_embedding_dimensions(config: Optional[Dict[str, Any]] = None,
                             config_path: str = 'bookstrap.config.json') -> int:
    """
    Get embedding dimensions from configuration.

    Args:
        config: Optional config dictionary
        config_path: Path to config file

    Returns:
        Number of dimensions in embedding vector

    Example:
        dims = get_embedding_dimensions(config)
        print(f"Embeddings are {dims}-dimensional")
    """
    if config:
        return config.get('embeddings', {}).get('dimensions', 768)
    else:
        # Load config from file
        with open(config_path, 'r') as f:
            loaded_config = json.load(f)
            return loaded_config.get('embeddings', {}).get('dimensions', 768)


def get_embedding_provider(config: Optional[Dict[str, Any]] = None,
                           config_path: str = 'bookstrap.config.json') -> str:
    """
    Get configured embedding provider.

    Args:
        config: Optional config dictionary
        config_path: Path to config file

    Returns:
        Provider name (e.g., 'gemini', 'openai', 'ollama')

    Example:
        provider = get_embedding_provider(config)
        print(f"Using {provider} for embeddings")
    """
    if config:
        return config.get('embeddings', {}).get('provider', 'unknown')
    else:
        # Load config from file
        with open(config_path, 'r') as f:
            loaded_config = json.load(f)
            return loaded_config.get('embeddings', {}).get('provider', 'unknown')


def main():
    """CLI interface for embedding generation."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Generate embeddings using configured provider',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate single embedding
  python embed.py "Your text here"

  # Batch embed from file (one text per line)
  python embed.py --batch texts.txt

  # Read from stdin
  echo "Text to embed" | python embed.py --stdin

  # Show provider info
  python embed.py --info
        """
    )

    parser.add_argument(
        'text',
        nargs='?',
        help='Text to generate embedding for'
    )

    parser.add_argument(
        '--stdin',
        action='store_true',
        help='Read text from stdin'
    )

    parser.add_argument(
        '--batch',
        type=str,
        help='Batch embed from file (one text per line)'
    )

    parser.add_argument(
        '--config',
        type=str,
        default='bookstrap.config.json',
        help='Path to config file (default: bookstrap.config.json)'
    )

    parser.add_argument(
        '--info',
        action='store_true',
        help='Show embedding provider information'
    )

    parser.add_argument(
        '--pretty',
        action='store_true',
        help='Pretty print JSON output'
    )

    args = parser.parse_args()

    try:
        if args.info:
            # Show provider info
            provider = get_embedding_provider(config_path=args.config)
            dimensions = get_embedding_dimensions(config_path=args.config)
            print(f"Embedding Provider: {provider}")
            print(f"Dimensions: {dimensions}")
            return 0

        # Get input
        if args.batch:
            # Batch mode: read file with one text per line
            with open(args.batch, 'r', encoding='utf-8') as f:
                texts = [line.strip() for line in f if line.strip()]

            print(f"Generating embeddings for {len(texts)} texts...", file=sys.stderr)
            embeddings = batch_embed(texts, config_path=args.config, show_progress=True)

            # Output JSON array
            output = {
                'count': len(embeddings),
                'dimensions': len(embeddings[0]) if embeddings else 0,
                'embeddings': embeddings
            }
            print(json.dumps(output, indent=2 if args.pretty else None))

        elif args.stdin:
            # Read from stdin
            text = sys.stdin.read().strip()
            embedding = generate_embedding(text, config_path=args.config)

            output = {
                'text': text,
                'embedding': embedding,
                'dimensions': len(embedding)
            }
            print(json.dumps(output, indent=2 if args.pretty else None))

        elif args.text:
            # Single text
            embedding = generate_embedding(args.text, config_path=args.config)

            output = {
                'text': args.text,
                'embedding': embedding,
                'dimensions': len(embedding)
            }
            print(json.dumps(output, indent=2 if args.pretty else None))

        else:
            parser.print_help()
            return 1

        return 0

    except EmbeddingError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
