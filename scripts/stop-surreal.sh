#!/bin/bash
# stop-surreal.sh - Stop SurrealDB using docker-compose
# This script checks if the container is running, stops it gracefully,
# and optionally removes volumes when the --clean flag is provided.

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"

# Container name from docker-compose.yml
CONTAINER_NAME="bookstrap-db"

# Parse command line arguments
CLEAN_VOLUMES=false
while [[ $# -gt 0 ]]; do
    case $1 in
        --clean)
            CLEAN_VOLUMES=true
            shift
            ;;
        *)
            echo -e "${RED}Error: Unknown option '$1'${NC}"
            echo "Usage: $0 [--clean]"
            echo "  --clean  Remove data volumes (WARNING: This will delete all data)"
            exit 1
            ;;
    esac
done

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

echo "Stopping SurrealDB..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}Error: Docker is not running.${NC}"
    echo "Please start Docker and try again."
    exit 1
fi

echo -e "${GREEN}✓${NC} Docker is running"

# Check if container exists
if ! docker ps -a --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    echo -e "${YELLOW}Container '${CONTAINER_NAME}' does not exist${NC}"
    echo "Nothing to stop."
    exit 0
fi

# Check if container is running
if docker ps --format '{{.Names}}' | grep -q "^${CONTAINER_NAME}$"; then
    echo "Container is running. Stopping..."
    cd "$PROJECT_ROOT"

    if [ "$CLEAN_VOLUMES" = true ]; then
        echo -e "${YELLOW}WARNING: --clean flag detected. This will remove all data!${NC}"
        $DOCKER_COMPOSE down -v
        echo -e "${GREEN}✓${NC} Container stopped and volumes removed"
        echo -e "${YELLOW}All database data has been deleted${NC}"
    else
        $DOCKER_COMPOSE down
        echo -e "${GREEN}✓${NC} Container stopped (data preserved)"
    fi
else
    echo -e "${YELLOW}Container '${CONTAINER_NAME}' is already stopped${NC}"

    if [ "$CLEAN_VOLUMES" = true ]; then
        echo -e "${YELLOW}WARNING: --clean flag detected. Removing volumes...${NC}"
        cd "$PROJECT_ROOT"
        $DOCKER_COMPOSE down -v
        echo -e "${GREEN}✓${NC} Volumes removed"
        echo -e "${YELLOW}All database data has been deleted${NC}"
    fi
fi

echo -e "${GREEN}✓${NC} SurrealDB stopped successfully"
