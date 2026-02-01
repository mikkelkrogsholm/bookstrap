#!/bin/bash
set -e

echo "=== Bookstrap Development Environment Setup ==="

# Check for required tools
check_command() {
    if ! command -v "$1" &> /dev/null; then
        echo "Error: $1 is required but not installed."
        exit 1
    fi
}

echo "Checking required tools..."
check_command docker
check_command python3

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
REQUIRED_VERSION="3.10"
if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "Error: Python 3.10+ is required (found $PYTHON_VERSION)"
    exit 1
fi
echo "  Python $PYTHON_VERSION - OK"

# Check Docker is running
if ! docker info &> /dev/null; then
    echo "Error: Docker is not running. Please start Docker first."
    exit 1
fi
echo "  Docker - OK"

# Install Python dependencies if requirements.txt exists
if [ -f requirements.txt ]; then
    echo ""
    echo "Installing Python dependencies..."
    pip install -r requirements.txt --quiet 2>/dev/null || pip3 install -r requirements.txt --quiet
    echo "  Dependencies installed"
fi

# Start SurrealDB if not running
if [ -f docker-compose.yml ]; then
    echo ""
    echo "Checking SurrealDB..."
    if docker ps --format '{{.Names}}' | grep -q 'bookstrap-db'; then
        echo "  SurrealDB already running"
    else
        echo "  Starting SurrealDB..."
        docker-compose up -d
        # Wait for SurrealDB to be ready
        echo "  Waiting for SurrealDB to be ready..."
        for i in {1..30}; do
            if curl -s http://localhost:8000/health > /dev/null 2>&1; then
                echo "  SurrealDB ready"
                break
            fi
            sleep 1
        done
    fi
fi

# Initialize schema if schema file exists and not already initialized
if [ -f schema/bookstrap.surql ]; then
    echo ""
    echo "Schema file found at schema/bookstrap.surql"
    echo "  Run ./scripts/init-schema.sh to initialize the database schema"
fi

# Check for .env file
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        echo ""
        echo "Note: .env file not found. Copy .env.example to .env and add your API keys:"
        echo "  cp .env.example .env"
    fi
fi

echo ""
echo "=== Development environment ready ==="
echo ""
echo "Quick start:"
echo "  1. Copy .env.example to .env and add API keys"
echo "  2. Run ./scripts/init-schema.sh to initialize the database"
echo "  3. Use /bookstrap-init to create a new book project"
echo ""
