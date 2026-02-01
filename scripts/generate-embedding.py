#!/usr/bin/env python3
"""
generate-embedding.py - Multi-provider embedding generation for Bookstrap
This script generates embeddings from text using various embedding providers.

Supported Providers:
- Gemini (text-embedding-004)
- OpenAI (text-embedding-3-small)
- Ollama (nomic-embed-text)
- LM Studio (local models)

Features:
- Reads provider configuration from bookstrap.config.json
- Handles API authentication via environment variables
- Includes retry logic with exponential backoff
- Rate limiting support
- Returns embedding vectors as JSON

Usage:
    python generate-embedding.py "Your text here" [--config <config_file>]
    python generate-embedding.py "Knowledge representation" --config bookstrap.config.json
    echo "Text to embed" | python generate-embedding.py --stdin
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import urllib.request
import urllib.error
import urllib.parse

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
    print(f"{BLUE}{msg}{NC}")


def load_config(config_path: str) -> Dict[str, Any]:
    """Load and validate configuration from JSON file.

    Uses config_loader if available for consistent config handling,
    otherwise falls back to direct JSON loading.
    """
    # Try using config_loader for consistent config handling
    if HAS_CONFIG_LOADER:
        try:
            config_obj = load_bookstrap_config(config_path, validate_schema=False)
            config = config_obj.to_dict()
        except ConfigError as e:
            print_error(f"Configuration error: {e}")
            sys.exit(1)
        except Exception:
            # Fall back to direct loading
            config = _load_config_direct(config_path)
    else:
        config = _load_config_direct(config_path)

    # Validate required embeddings config
    if 'embeddings' not in config:
        print_error("Missing 'embeddings' section in config")
        sys.exit(1)

    embeddings = config['embeddings']
    required_fields = ['provider', 'model', 'dimensions']

    for field in required_fields:
        if field not in embeddings:
            print_error(f"Missing required field 'embeddings.{field}' in config")
            sys.exit(1)

    # Validate provider-specific requirements
    provider = embeddings['provider']

    if provider in ['gemini', 'openai']:
        if 'api_key_env' not in embeddings:
            print_error(f"Provider '{provider}' requires 'api_key_env' in config")
            sys.exit(1)

    if provider in ['ollama', 'lmstudio']:
        if 'base_url' not in embeddings:
            print_error(f"Provider '{provider}' requires 'base_url' in config")
            sys.exit(1)

    return config


def _load_config_direct(config_path: str) -> Dict[str, Any]:
    """Direct JSON config loading fallback."""
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print_error(f"Config file not found: {config_path}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print_error(f"Invalid JSON in config file: {e}")
        sys.exit(1)


def get_api_key(env_var: str) -> str:
    """Retrieve API key from environment variable."""
    api_key = os.environ.get(env_var)
    if not api_key:
        print_error(f"Environment variable '{env_var}' not set")
        sys.exit(1)
    return api_key


def retry_with_backoff(func, max_retries: int = 3, initial_delay: float = 1.0):
    """
    Retry a function with exponential backoff.

    Args:
        func: Function to retry (should raise exception on failure)
        max_retries: Maximum number of retry attempts
        initial_delay: Initial delay in seconds (doubles each retry)

    Returns:
        Function result if successful

    Raises:
        Last exception if all retries fail
    """
    delay = initial_delay
    last_exception = None

    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            last_exception = e
            if attempt < max_retries - 1:
                print_warning(f"Attempt {attempt + 1} failed: {str(e)}. Retrying in {delay}s...")
                time.sleep(delay)
                delay *= 2  # Exponential backoff
            else:
                print_error(f"All {max_retries} attempts failed")

    raise last_exception


def http_request(url: str, data: Optional[Dict] = None, headers: Optional[Dict] = None, method: str = 'POST') -> Dict:
    """
    Make HTTP request with proper error handling.

    Args:
        url: Request URL
        data: JSON data to send (for POST/PUT)
        headers: HTTP headers
        method: HTTP method (GET, POST, etc.)

    Returns:
        Parsed JSON response

    Raises:
        urllib.error.HTTPError: On HTTP errors
        urllib.error.URLError: On network errors
    """
    if headers is None:
        headers = {'Content-Type': 'application/json'}

    req_data = None
    if data is not None:
        req_data = json.dumps(data).encode('utf-8')

    request = urllib.request.Request(url, data=req_data, headers=headers, method=method)

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            response_data = response.read().decode('utf-8')
            return json.loads(response_data)
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8') if e.fp else 'No error details'
        raise Exception(f"HTTP {e.code}: {error_body}")
    except urllib.error.URLError as e:
        raise Exception(f"Network error: {e.reason}")


def generate_embedding_gemini(text: str, config: Dict[str, Any]) -> List[float]:
    """
    Generate embedding using Google Gemini API.

    Args:
        text: Text to embed
        config: Configuration dictionary

    Returns:
        Embedding vector as list of floats
    """
    embeddings_config = config['embeddings']
    api_key = get_api_key(embeddings_config['api_key_env'])
    model = embeddings_config['model']

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:embedContent?key={api_key}"

    payload = {
        "content": {
            "parts": [{"text": text}]
        }
    }

    def make_request():
        response = http_request(url, data=payload)
        if 'embedding' not in response or 'values' not in response['embedding']:
            raise Exception("Invalid response format from Gemini API")
        return response['embedding']['values']

    return retry_with_backoff(make_request)


def generate_embedding_openai(text: str, config: Dict[str, Any]) -> List[float]:
    """
    Generate embedding using OpenAI API.

    Args:
        text: Text to embed
        config: Configuration dictionary

    Returns:
        Embedding vector as list of floats
    """
    embeddings_config = config['embeddings']
    api_key = get_api_key(embeddings_config['api_key_env'])
    model = embeddings_config['model']

    url = "https://api.openai.com/v1/embeddings"

    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }

    payload = {
        "model": model,
        "input": text
    }

    def make_request():
        response = http_request(url, data=payload, headers=headers)
        if 'data' not in response or len(response['data']) == 0:
            raise Exception("Invalid response format from OpenAI API")
        return response['data'][0]['embedding']

    return retry_with_backoff(make_request)


def generate_embedding_ollama(text: str, config: Dict[str, Any]) -> List[float]:
    """
    Generate embedding using Ollama (local).

    Args:
        text: Text to embed
        config: Configuration dictionary

    Returns:
        Embedding vector as list of floats
    """
    embeddings_config = config['embeddings']
    base_url = embeddings_config['base_url'].rstrip('/')
    model = embeddings_config['model']

    url = f"{base_url}/api/embeddings"

    payload = {
        "model": model,
        "prompt": text
    }

    def make_request():
        response = http_request(url, data=payload)
        if 'embedding' not in response:
            raise Exception("Invalid response format from Ollama API")
        return response['embedding']

    return retry_with_backoff(make_request)


def generate_embedding_lmstudio(text: str, config: Dict[str, Any]) -> List[float]:
    """
    Generate embedding using LM Studio (local).

    Args:
        text: Text to embed
        config: Configuration dictionary

    Returns:
        Embedding vector as list of floats
    """
    embeddings_config = config['embeddings']
    base_url = embeddings_config['base_url'].rstrip('/')
    model = embeddings_config['model']

    # LM Studio uses OpenAI-compatible API
    url = f"{base_url}/v1/embeddings"

    payload = {
        "model": model,
        "input": text
    }

    def make_request():
        response = http_request(url, data=payload)
        if 'data' not in response or len(response['data']) == 0:
            raise Exception("Invalid response format from LM Studio API")
        return response['data'][0]['embedding']

    return retry_with_backoff(make_request)


def generate_embedding(text: str, config: Dict[str, Any]) -> List[float]:
    """
    Generate embedding using configured provider.

    Args:
        text: Text to embed
        config: Configuration dictionary

    Returns:
        Embedding vector as list of floats

    Raises:
        ValueError: If provider is not supported
    """
    if not text or not text.strip():
        print_error("Input text is empty")
        sys.exit(1)

    provider = config['embeddings']['provider']

    print_info(f"Generating embedding with {provider}...")

    if provider == 'gemini':
        return generate_embedding_gemini(text, config)
    elif provider == 'openai':
        return generate_embedding_openai(text, config)
    elif provider == 'ollama':
        return generate_embedding_ollama(text, config)
    elif provider == 'lmstudio':
        return generate_embedding_lmstudio(text, config)
    else:
        print_error(f"Unsupported provider: {provider}")
        sys.exit(1)


def validate_embedding(embedding: List[float], expected_dims: int) -> bool:
    """
    Validate embedding dimensions match configuration.

    Args:
        embedding: Embedding vector
        expected_dims: Expected number of dimensions

    Returns:
        True if valid, False otherwise
    """
    actual_dims = len(embedding)
    if actual_dims != expected_dims:
        print_warning(f"Dimension mismatch: got {actual_dims}, expected {expected_dims}")
        return False
    return True


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Generate embeddings using configured provider',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate embedding for text
  python generate-embedding.py "Your text here"

  # Use custom config file
  python generate-embedding.py "Text" --config /path/to/config.json

  # Read from stdin
  echo "Text to embed" | python generate-embedding.py --stdin

  # Pretty print output
  python generate-embedding.py "Text" --pretty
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
        help='Read text from stdin instead of command line argument'
    )

    parser.add_argument(
        '--config',
        type=str,
        default='bookstrap.config.json',
        help='Path to configuration file (default: bookstrap.config.json)'
    )

    parser.add_argument(
        '--pretty',
        action='store_true',
        help='Pretty print JSON output'
    )

    parser.add_argument(
        '--validate',
        action='store_true',
        help='Validate embedding dimensions against config'
    )

    args = parser.parse_args()

    # Get text input
    if args.stdin:
        text = sys.stdin.read().strip()
    elif args.text:
        text = args.text
    else:
        print_error("No input text provided. Use positional argument or --stdin")
        parser.print_help()
        sys.exit(1)

    # Load configuration
    config = load_config(args.config)

    try:
        # Generate embedding
        start_time = time.time()
        embedding = generate_embedding(text, config)
        elapsed_time = time.time() - start_time

        # Validate if requested
        if args.validate:
            expected_dims = config['embeddings']['dimensions']
            if not validate_embedding(embedding, expected_dims):
                sys.exit(1)

        # Prepare output
        output = {
            'text': text,
            'embedding': embedding,
            'dimensions': len(embedding),
            'provider': config['embeddings']['provider'],
            'model': config['embeddings']['model'],
            'generated_at': datetime.utcnow().isoformat() + 'Z',
            'elapsed_seconds': round(elapsed_time, 3)
        }

        # Print JSON output
        if args.pretty:
            print(json.dumps(output, indent=2))
        else:
            print(json.dumps(output))

        print_success(f"Generated {len(embedding)}-dimensional embedding in {elapsed_time:.2f}s")

    except Exception as e:
        print_error(f"Failed to generate embedding: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
