#!/bin/bash
# config.sh - Shell configuration helper for Bookstrap
# Source this file: source scripts/config.sh
#
# This script extracts database configuration from bookstrap.config.json
# and exports shell variables for use in other scripts.
#
# Variables exported:
#   DB_HOST      - Database host (default: localhost)
#   DB_PORT      - Database port (default: 2665)
#   DB_NAMESPACE - SurrealDB namespace (default: bookstrap)
#   DB_DATABASE  - SurrealDB database (default: my_book)
#   DB_USERNAME  - Database username (default: root)
#   DB_PASSWORD  - Database password (from env or default: root)
#   DB_URL       - Full HTTP URL for database
#   CONFIG_FILE  - Path to config file being used

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"

# Find config file (project root first, then templates)
if [ -f "$PROJECT_ROOT/bookstrap.config.json" ]; then
    CONFIG_FILE="$PROJECT_ROOT/bookstrap.config.json"
elif [ -f "$PROJECT_ROOT/templates/bookstrap.config.json" ]; then
    CONFIG_FILE="$PROJECT_ROOT/templates/bookstrap.config.json"
else
    CONFIG_FILE=""
fi

# Extract values with defaults using jq if available
if [ -n "$CONFIG_FILE" ] && command -v jq &> /dev/null; then
    DB_HOST=$(jq -r '.surrealdb.host // "localhost"' "$CONFIG_FILE")
    DB_PORT=$(jq -r '.surrealdb.port // 2665' "$CONFIG_FILE")
    DB_NAMESPACE=$(jq -r '.surrealdb.namespace // "bookstrap"' "$CONFIG_FILE")
    DB_DATABASE=$(jq -r '.surrealdb.database // "my_book"' "$CONFIG_FILE")
    DB_USERNAME=$(jq -r '.surrealdb.username // "root"' "$CONFIG_FILE")
    DB_PASSWORD_ENV=$(jq -r '.surrealdb.password_env // "SURREALDB_PASSWORD"' "$CONFIG_FILE")
else
    # Fallback defaults if no config or jq not available
    DB_HOST="localhost"
    DB_PORT="2665"
    DB_NAMESPACE="bookstrap"
    DB_DATABASE="my_book"
    DB_USERNAME="root"
    DB_PASSWORD_ENV="SURREALDB_PASSWORD"
fi

# Resolve password from environment variable or use default
# Use eval for indirect variable expansion (compatible with bash and zsh)
if [ -n "$DB_PASSWORD_ENV" ]; then
    eval "DB_PASSWORD=\${$DB_PASSWORD_ENV:-root}"
else
    # Default password for local development
    DB_PASSWORD="root"
fi

# Construct database URL
DB_URL="http://${DB_HOST}:${DB_PORT}"

# Export all variables
export DB_HOST
export DB_PORT
export DB_NAMESPACE
export DB_DATABASE
export DB_USERNAME
export DB_PASSWORD
export DB_URL
export CONFIG_FILE
