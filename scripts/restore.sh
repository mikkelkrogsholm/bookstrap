#!/bin/bash
#
# restore.sh - Database restore script for Bookstrap
#
# Restores SurrealDB data directory from backup with:
# - Safety checks and confirmations
# - Backup of current data before restore
# - Verification of backup file
# - Automatic SurrealDB restart
#
# Usage:
#   ./restore.sh backup_file.tar.gz
#   ./restore.sh --latest                 # Restore from latest backup
#   ./restore.sh --list                   # List available backups
#   ./restore.sh backup_file.tar.gz --no-backup  # Skip current data backup

set -euo pipefail

# Default configuration
BACKUP_DIR="${BACKUP_DIR:-./backups}"
DATA_DIR="${DATA_DIR:-./data/bookstrap.db}"
CREATE_BACKUP=true
FORCE=false

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Helper functions
print_info() {
    echo -e "${BLUE}→${NC} $1"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}Warning:${NC} $1"
}

print_error() {
    echo -e "${RED}Error:${NC} $1" >&2
}

ask_confirmation() {
    local prompt="$1"
    local response

    echo -e "${YELLOW}?${NC} $prompt (yes/no): "
    read -r response

    if [[ "$response" != "yes" ]]; then
        print_info "Restore cancelled"
        exit 0
    fi
}

list_backups() {
    if [[ ! -d "$BACKUP_DIR" ]]; then
        print_error "Backup directory not found: $BACKUP_DIR"
        exit 1
    fi

    print_info "Available backups in $BACKUP_DIR:"
    echo ""

    find "$BACKUP_DIR" -name "bookstrap_backup_*.tar.gz" -type f -printf '%T+ %p\n' | \
        sort -r | \
        nl -w2 -s'. ' | \
        while read -r line; do
            backup_info=$(echo "$line" | cut -d' ' -f2-)
            backup_file=$(echo "$backup_info" | cut -d' ' -f2-)
            backup_size=$(du -h "$backup_file" | cut -f1)
            backup_date=$(echo "$backup_info" | cut -d'T' -f1)
            echo "  $(echo "$line" | cut -d' ' -f1) $(basename "$backup_file") ($backup_size) - $backup_date"
        done
}

get_latest_backup() {
    find "$BACKUP_DIR" -name "bookstrap_backup_*.tar.gz" -type f -printf '%T+ %p\n' | \
        sort -r | \
        head -n 1 | \
        cut -d' ' -f2-
}

# Parse arguments
BACKUP_FILE=""
LIST_ONLY=false
USE_LATEST=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --list)
            LIST_ONLY=true
            shift
            ;;
        --latest)
            USE_LATEST=true
            shift
            ;;
        --no-backup)
            CREATE_BACKUP=false
            shift
            ;;
        --force)
            FORCE=true
            shift
            ;;
        --data-dir)
            DATA_DIR="$2"
            shift 2
            ;;
        --backup-dir)
            BACKUP_DIR="$2"
            shift 2
            ;;
        -h|--help)
            cat <<EOF
Usage: $0 [BACKUP_FILE] [OPTIONS]

Restore SurrealDB data directory from backup.

Options:
    --latest           Restore from latest backup
    --list             List available backups and exit
    --no-backup        Don't create backup of current data before restore
    --force            Skip confirmation prompts
    --data-dir DIR     Data directory to restore to (default: ./data/bookstrap.db)
    --backup-dir DIR   Backup directory (default: ./backups)
    -h, --help         Show this help message

Examples:
    # List available backups
    $0 --list

    # Restore from latest backup
    $0 --latest

    # Restore from specific backup
    $0 backups/bookstrap_backup_20240115_143022.tar.gz

    # Restore without backing up current data
    $0 --latest --no-backup
EOF
            exit 0
            ;;
        *)
            if [[ -z "$BACKUP_FILE" ]]; then
                BACKUP_FILE="$1"
            else
                print_error "Unknown option: $1"
                echo "Use --help for usage information"
                exit 1
            fi
            shift
            ;;
    esac
done

# List backups if requested
if $LIST_ONLY; then
    list_backups
    exit 0
fi

# Get latest backup if requested
if $USE_LATEST; then
    BACKUP_FILE=$(get_latest_backup)
    if [[ -z "$BACKUP_FILE" ]]; then
        print_error "No backups found in $BACKUP_DIR"
        exit 1
    fi
    print_info "Using latest backup: $(basename "$BACKUP_FILE")"
fi

# Validate backup file
if [[ -z "$BACKUP_FILE" ]]; then
    print_error "No backup file specified"
    echo "Use --help for usage information"
    exit 1
fi

if [[ ! -f "$BACKUP_FILE" ]]; then
    print_error "Backup file not found: $BACKUP_FILE"
    exit 1
fi

# Verify backup file
print_info "Verifying backup file..."
if ! tar -tzf "$BACKUP_FILE" > /dev/null 2>&1; then
    print_error "Backup file is corrupted or invalid"
    exit 1
fi
print_success "Backup file is valid"

# Show warning and ask for confirmation
echo ""
print_warning "This will replace the current database with data from the backup"
print_warning "Current data directory: $DATA_DIR"
print_warning "Backup file: $BACKUP_FILE"
echo ""

if ! $FORCE; then
    ask_confirmation "Are you sure you want to continue?"
fi

# Stop SurrealDB if running
print_info "Checking if SurrealDB is running..."
if pgrep -f "surreal start" > /dev/null; then
    print_warning "SurrealDB is running - it needs to be stopped for restore"

    if ! $FORCE; then
        ask_confirmation "Stop SurrealDB now?"
    fi

    if [[ -f "./scripts/stop-surreal.sh" ]]; then
        print_info "Stopping SurrealDB..."
        ./scripts/stop-surreal.sh
        sleep 2
    else
        print_error "stop-surreal.sh script not found"
        print_info "Please stop SurrealDB manually and try again"
        exit 1
    fi
fi

# Backup current data if requested
if $CREATE_BACKUP && [[ -d "$DATA_DIR" ]]; then
    print_info "Creating backup of current data..."
    SAFETY_BACKUP="$BACKUP_DIR/pre-restore_$(date +%Y%m%d_%H%M%S).tar.gz"

    if tar -czf "$SAFETY_BACKUP" -C "$(dirname "$DATA_DIR")" "$(basename "$DATA_DIR")"; then
        print_success "Current data backed up to: $(basename "$SAFETY_BACKUP")"
    else
        print_error "Failed to backup current data"
        exit 1
    fi
fi

# Remove current data directory
if [[ -d "$DATA_DIR" ]]; then
    print_info "Removing current data directory..."
    rm -rf "$DATA_DIR"
fi

# Extract backup
print_info "Restoring from backup..."
if tar -xzf "$BACKUP_FILE" -C "$(dirname "$DATA_DIR")"; then
    print_success "Data restored successfully"
else
    print_error "Failed to restore from backup"

    # Try to restore safety backup if available
    if [[ -n "${SAFETY_BACKUP:-}" ]] && [[ -f "$SAFETY_BACKUP" ]]; then
        print_warning "Attempting to restore from safety backup..."
        tar -xzf "$SAFETY_BACKUP" -C "$(dirname "$DATA_DIR")" || true
    fi

    exit 1
fi

# Restart SurrealDB
if [[ -f "./scripts/start-surreal.sh" ]]; then
    print_info "Starting SurrealDB..."

    if ./scripts/start-surreal.sh; then
        sleep 2
        print_success "SurrealDB started successfully"
    else
        print_warning "Failed to start SurrealDB automatically"
        print_info "Please start SurrealDB manually: ./scripts/start-surreal.sh"
    fi
fi

# Show summary
echo ""
print_success "Restore complete!"
echo "Restored from: $(basename "$BACKUP_FILE")"
echo "Data directory: $DATA_DIR"

if [[ -n "${SAFETY_BACKUP:-}" ]]; then
    echo "Pre-restore backup: $(basename "$SAFETY_BACKUP")"
fi

exit 0
