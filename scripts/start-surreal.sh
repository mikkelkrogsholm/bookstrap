#!/bin/bash
# start-surreal.sh - Start SurrealDB using docker-compose
# This script checks Docker availability, manages the SurrealDB container,
# and waits for the database to be ready before returning.

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"

# Load configuration from config.sh
source "$SCRIPT_DIR/config.sh"

# Container name from docker-compose.yml
CONTAINER_NAME="bookstrap-db"

# Health check configuration (uses DB_URL from config.sh)
HEALTH_CHECK_URL="${DB_URL}/health"
MAX_WAIT_TIME=60  # seconds
CHECK_INTERVAL=2  # seconds

# Detect docker-compose command (docker-compose or docker compose)
if command -v docker-compose &> /dev/null; then
    DOCKER_COMPOSE="docker-compose"
elif docker compose version &> /dev/null 2>&1; then
    DOCKER_COMPOSE="docker compose"
else
    echo -e "${RED}Error: Neither 'docker-compose' nor 'docker compose' is available.${NC}"
    echo "Please install Docker Compose and try again."
    exit 1
fi

echo "Starting SurrealDB..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}Error: Docker is not running.${NC}"
    echo "Please start Docker and try again."
    exit 1
fi

echo -e "${GREEN}✓${NC} Docker is running"

# Check if container already exists
if docker ps -a --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    # Container exists, check if it's running
    if docker ps --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
        echo -e "${YELLOW}Container '${CONTAINER_NAME}' is already running${NC}"
    else
        echo "Container exists but is stopped. Starting it..."
        cd "$PROJECT_ROOT"
        $DOCKER_COMPOSE start surrealdb
    fi
else
    # Container doesn't exist, create and start it
    echo "Creating and starting container..."
    cd "$PROJECT_ROOT"
    $DOCKER_COMPOSE up -d surrealdb
fi

echo -e "${GREEN}✓${NC} Container started"

# Wait for SurrealDB to be ready
echo "Waiting for SurrealDB to be ready..."
ELAPSED=0
READY=false

while [ $ELAPSED -lt $MAX_WAIT_TIME ]; do
    if curl -sf "$HEALTH_CHECK_URL" > /dev/null 2>&1; then
        READY=true
        break
    fi

    sleep $CHECK_INTERVAL
    ELAPSED=$((ELAPSED + CHECK_INTERVAL))
    echo -n "."
done

echo "" # New line after dots

if [ "$READY" = true ]; then
    echo -e "${GREEN}✓${NC} SurrealDB is ready and accepting connections"
    echo -e "${GREEN}✓${NC} Database available at ${DB_URL}"
    echo ""
    echo "Credentials:"
    echo "  Username: ${DB_USERNAME}"
    echo "  Password: (from \$SURREALDB_PASSWORD or default)"
    exit 0
else
    echo -e "${RED}Error: SurrealDB failed to become ready within ${MAX_WAIT_TIME} seconds${NC}"
    echo "Check container logs with: docker logs ${CONTAINER_NAME}"
    exit 1
fi
