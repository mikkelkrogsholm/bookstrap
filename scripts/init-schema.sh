#!/bin/bash
# init-schema.sh - Initialize SurrealDB schema
# This script ensures SurrealDB is running, reads connection details from
# bookstrap.config.json, and executes the schema/bookstrap.surql file to
# set up the database schema.

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"

# Paths
START_SURREAL_SCRIPT="$SCRIPT_DIR/start-surreal.sh"
CONFIG_FILE="$PROJECT_ROOT/bookstrap.config.json"
SCHEMA_FILE="$PROJECT_ROOT/schema/bookstrap.surql"

echo "Initializing SurrealDB schema..."

# Check if jq is installed for JSON parsing
if ! command -v jq &> /dev/null; then
    echo -e "${RED}Error: 'jq' is required but not installed.${NC}"
    echo "Please install jq (e.g., 'brew install jq' on macOS)"
    exit 1
fi

# Check if schema file exists
if [ ! -f "$SCHEMA_FILE" ]; then
    echo -e "${RED}Error: Schema file not found at $SCHEMA_FILE${NC}"
    exit 1
fi

# Check if config file exists, otherwise use template
if [ ! -f "$CONFIG_FILE" ]; then
    echo -e "${YELLOW}Warning: bookstrap.config.json not found, using template${NC}"
    CONFIG_FILE="$PROJECT_ROOT/templates/bookstrap.config.json"

    if [ ! -f "$CONFIG_FILE" ]; then
        echo -e "${RED}Error: Template config file not found${NC}"
        exit 1
    fi
fi

# Read configuration from bookstrap.config.json
echo "Reading configuration from $(basename "$CONFIG_FILE")..."

DB_HOST=$(jq -r '.surrealdb.host // "localhost"' "$CONFIG_FILE")
DB_PORT=$(jq -r '.surrealdb.port // 8000' "$CONFIG_FILE")
DB_NAMESPACE=$(jq -r '.surrealdb.namespace // "bookstrap"' "$CONFIG_FILE")
DB_DATABASE=$(jq -r '.surrealdb.database // "my_book"' "$CONFIG_FILE")
DB_USERNAME=$(jq -r '.surrealdb.username // "root"' "$CONFIG_FILE")
DB_PASSWORD_ENV=$(jq -r '.surrealdb.password_env // "SURREALDB_PASSWORD"' "$CONFIG_FILE")

# Get password from environment variable or use default
if [ -n "$DB_PASSWORD_ENV" ] && [ -n "${!DB_PASSWORD_ENV}" ]; then
    DB_PASSWORD="${!DB_PASSWORD_ENV}"
else
    # Default password for local development
    DB_PASSWORD="root"
fi

DB_URL="http://${DB_HOST}:${DB_PORT}"

echo -e "${GREEN}✓${NC} Configuration loaded:"
echo "  Database URL: $DB_URL"
echo "  Namespace: $DB_NAMESPACE"
echo "  Database: $DB_DATABASE"
echo "  Username: $DB_USERNAME"

# Ensure SurrealDB is running
echo ""
echo "Ensuring SurrealDB is running..."

if [ ! -f "$START_SURREAL_SCRIPT" ]; then
    echo -e "${RED}Error: start-surreal.sh not found at $START_SURREAL_SCRIPT${NC}"
    exit 1
fi

# Run start-surreal.sh to ensure database is ready
if ! "$START_SURREAL_SCRIPT"; then
    echo -e "${RED}Error: Failed to start SurrealDB${NC}"
    exit 1
fi

echo ""
echo "Importing schema from bookstrap.surql..."

# Check if surreal CLI is available
if ! command -v surreal &> /dev/null; then
    echo -e "${RED}Error: 'surreal' CLI is not installed.${NC}"
    echo "Please install SurrealDB CLI: https://surrealdb.com/docs/surrealdb/cli"
    exit 1
fi

# Import the schema using surreal import command
if surreal import \
    --conn "$DB_URL" \
    --user "$DB_USERNAME" \
    --pass "$DB_PASSWORD" \
    --ns "$DB_NAMESPACE" \
    --db "$DB_DATABASE" \
    "$SCHEMA_FILE"; then

    echo ""
    echo -e "${GREEN}✓${NC} Schema initialization successful!"
    echo -e "${GREEN}✓${NC} Database '$DB_DATABASE' in namespace '$DB_NAMESPACE' is ready"
    exit 0
else
    echo ""
    echo -e "${RED}Error: Schema import failed${NC}"
    echo "Please check the schema file for syntax errors or database connectivity"
    exit 1
fi
