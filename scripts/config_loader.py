#!/usr/bin/env python3
"""
config_loader.py - Configuration loader for Bookstrap

Loads and validates bookstrap.config.json with:
- Multi-source config merging (project root, user config, defaults)
- JSON schema validation
- Environment variable substitution for secrets
- Typed access to configuration sections
- Validation error reporting

Usage:
    from config_loader import load_config, ConfigError

    try:
        config = load_config()
        db_host = config['surrealdb']['host']
        api_key = config.get_env_value('embeddings.api_key_env')
    except ConfigError as e:
        print(f"Configuration error: {e}")
"""

import os
import json
from typing import Any, Dict, List, Optional
from pathlib import Path
import re

try:
    from jsonschema import validate, ValidationError
except ImportError:
    raise ImportError(
        "jsonschema not installed. Install with: pip install jsonschema"
    )

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None


class ConfigError(Exception):
    """Base exception for configuration errors."""
    pass


class ConfigNotFoundError(ConfigError):
    """Raised when config file cannot be found."""
    pass


class ConfigValidationError(ConfigError):
    """Raised when config validation fails."""
    pass


class Config:
    """
    Configuration object with typed access and environment variable support.
    """

    def __init__(self, data: Dict[str, Any], schema: Optional[Dict] = None):
        """
        Initialize configuration.

        Args:
            data: Configuration dictionary
            schema: Optional JSON schema for validation
        """
        self._data = data
        self._schema = schema

        if schema:
            self._validate()

    def _validate(self) -> None:
        """
        Validate configuration against schema.

        Raises:
            ConfigValidationError: If validation fails
        """
        try:
            validate(instance=self._data, schema=self._schema)
        except ValidationError as e:
            raise ConfigValidationError(f"Configuration validation failed: {e.message}")

    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-notation path.

        Args:
            key_path: Dot-separated path (e.g., 'surrealdb.host')
            default: Default value if key not found

        Returns:
            Configuration value or default

        Example:
            host = config.get('surrealdb.host')
            max_tokens = config.get('extraction.chunking.max_tokens', 1024)
        """
        keys = key_path.split('.')
        value = self._data

        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default

        return value

    def get_env_value(self, env_key_path: str) -> Optional[str]:
        """
        Get environment variable value referenced in config.

        Args:
            env_key_path: Path to env var name in config (e.g., 'embeddings.api_key_env')

        Returns:
            Environment variable value or None

        Example:
            # If config has: {"embeddings": {"api_key_env": "GEMINI_API_KEY"}}
            api_key = config.get_env_value('embeddings.api_key_env')
            # Returns value of GEMINI_API_KEY from environment
        """
        env_var_name = self.get(env_key_path)
        if env_var_name:
            return os.getenv(env_var_name)
        return None

    def __getitem__(self, key: str) -> Any:
        """Dictionary-style access."""
        return self._data[key]

    def __contains__(self, key: str) -> bool:
        """Check if key exists."""
        return key in self._data

    def to_dict(self) -> Dict[str, Any]:
        """Get raw configuration dictionary."""
        return self._data.copy()


def find_config_file(
    config_path: Optional[str] = None,
    search_paths: Optional[List[str]] = None
) -> str:
    """
    Find configuration file in search paths.

    Args:
        config_path: Explicit config file path
        search_paths: List of paths to search (default: ['.', 'templates', '~/.bookstrap'])

    Returns:
        Path to config file

    Raises:
        ConfigNotFoundError: If config file not found
    """
    # If explicit path provided, use it
    if config_path:
        if os.path.exists(config_path):
            return config_path
        raise ConfigNotFoundError(f"Config file not found: {config_path}")

    # Default search paths
    if search_paths is None:
        search_paths = [
            '.',
            'templates',
            os.path.expanduser('~/.bookstrap'),
        ]

    # Search for config file
    for search_path in search_paths:
        config_file = os.path.join(search_path, 'bookstrap.config.json')
        if os.path.exists(config_file):
            return config_file

    raise ConfigNotFoundError(
        "No configuration file found. Searched paths: " +
        ", ".join(search_paths)
    )


def load_schema(schema_path: Optional[str] = None) -> Dict:
    """
    Load JSON schema for validation.

    Args:
        schema_path: Path to schema file (default: ./bookstrap.schema.json)

    Returns:
        Schema dictionary
    """
    if schema_path is None:
        # Try to find schema in common locations
        for path in ['.', '..']:
            candidate = os.path.join(path, 'bookstrap.schema.json')
            if os.path.exists(candidate):
                schema_path = candidate
                break

    if schema_path and os.path.exists(schema_path):
        with open(schema_path, 'r') as f:
            return json.load(f)

    # No schema found, return None
    return None


def merge_configs(base: Dict, override: Dict) -> Dict:
    """
    Deep merge two configuration dictionaries.

    Args:
        base: Base configuration
        override: Configuration to merge (takes precedence)

    Returns:
        Merged configuration
    """
    result = base.copy()

    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            # Recursively merge nested dicts
            result[key] = merge_configs(result[key], value)
        else:
            # Override value
            result[key] = value

    return result


def substitute_env_vars(config: Dict) -> Dict:
    """
    Substitute environment variables in config values.

    Replaces ${VAR_NAME} and $VAR_NAME patterns with environment values.

    Args:
        config: Configuration dictionary

    Returns:
        Configuration with substituted values
    """
    def substitute_value(value: Any) -> Any:
        if isinstance(value, str):
            # Match ${VAR} or $VAR patterns
            pattern = r'\$\{([^}]+)\}|\$([A-Z_][A-Z0-9_]*)'

            def replacer(match):
                var_name = match.group(1) or match.group(2)
                return os.getenv(var_name, match.group(0))

            return re.sub(pattern, replacer, value)
        elif isinstance(value, dict):
            return {k: substitute_value(v) for k, v in value.items()}
        elif isinstance(value, list):
            return [substitute_value(item) for item in value]
        else:
            return value

    return substitute_value(config)


def load_config(
    config_path: Optional[str] = None,
    validate_schema: bool = True,
    load_env: bool = True
) -> Config:
    """
    Load and validate Bookstrap configuration.

    Args:
        config_path: Path to config file (auto-detected if None)
        validate_schema: Whether to validate against schema
        load_env: Whether to load .env file

    Returns:
        Config object

    Raises:
        ConfigNotFoundError: If config file not found
        ConfigValidationError: If validation fails
        ConfigError: For other configuration errors

    Example:
        config = load_config()
        db_config = config['surrealdb']
        api_key = config.get_env_value('embeddings.api_key_env')
    """
    # Load .env file if available
    if load_env and load_dotenv:
        load_dotenv()

    # Find config file
    config_file = find_config_file(config_path)

    # Load config
    try:
        with open(config_file, 'r') as f:
            config_data = json.load(f)
    except json.JSONDecodeError as e:
        raise ConfigError(f"Invalid JSON in {config_file}: {e}")

    # Substitute environment variables
    config_data = substitute_env_vars(config_data)

    # Load and validate schema
    schema = None
    if validate_schema:
        schema = load_schema()
        if not schema:
            # Schema not found, skip validation
            validate_schema = False

    # Create config object
    return Config(config_data, schema if validate_schema else None)


def validate_required_env_vars(config: Config) -> List[str]:
    """
    Check that all required environment variables are set.

    Args:
        config: Configuration object

    Returns:
        List of missing environment variable names (empty if all present)

    Example:
        missing = validate_required_env_vars(config)
        if missing:
            print(f"Missing required environment variables: {', '.join(missing)}")
    """
    missing = []

    # Check common required env vars
    required_checks = [
        ('embeddings.api_key_env', 'embeddings.provider'),
        ('surrealdb.password_env', None),
        ('research.api_key_env', 'research.provider'),
    ]

    for env_key_path, provider_path in required_checks:
        # Skip if provider not configured
        if provider_path and not config.get(provider_path):
            continue

        env_var_name = config.get(env_key_path)
        if env_var_name and not os.getenv(env_var_name):
            missing.append(env_var_name)

    return missing


def main():
    """Example usage and testing."""
    try:
        print("Loading configuration...")
        config = load_config()

        print("\nConfiguration loaded successfully!")
        print(f"Database: {config.get('surrealdb.namespace')}/{config.get('surrealdb.database')}")
        print(f"Embeddings provider: {config.get('embeddings.provider')}")
        print(f"Research provider: {config.get('research.provider')}")

        # Check environment variables
        print("\nChecking required environment variables...")
        missing = validate_required_env_vars(config)

        if missing:
            print(f"Missing environment variables: {', '.join(missing)}")
        else:
            print("All required environment variables are set")

        # Show API key presence (not values)
        gemini_key = config.get_env_value('embeddings.api_key_env')
        tavily_key = config.get_env_value('research.api_key_env')

        print(f"\nGEMINI_API_KEY: {'Set' if gemini_key else 'Not set'}")
        print(f"TAVILY_API_KEY: {'Set' if tavily_key else 'Not set'}")

    except ConfigError as e:
        print(f"Configuration error: {e}")
        return 1

    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main())
