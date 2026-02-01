#!/bin/bash
#
# backup.sh - Database backup script for Bookstrap
#
# Creates backups of SurrealDB data directory with:
# - Timestamped backup files
# - Compression (gzip)
# - Retention policy (keeps last N backups)
# - Verification of backup integrity
#
# Usage:
#   ./backup.sh                           # Create backup with default settings
#   ./backup.sh --output /path/to/backup  # Specify backup directory
#   ./backup.sh --keep 10                 # Keep last 10 backups
#   ./backup.sh --verify                  # Verify backup after creation

set -euo pipefail

# Default configuration
BACKUP_DIR="${BACKUP_DIR:-./backups}"
DATA_DIR="${DATA_DIR:-./data/bookstrap.db}"
KEEP_BACKUPS="${KEEP_BACKUPS:-7}"  # Keep last 7 backups by default
VERIFY_BACKUP=false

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

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --output)
            BACKUP_DIR="$2"
            shift 2
            ;;
        --data-dir)
            DATA_DIR="$2"
            shift 2
            ;;
        --keep)
            KEEP_BACKUPS="$2"
            shift 2
            ;;
        --verify)
            VERIFY_BACKUP=true
            shift
            ;;
        -h|--help)
            cat <<EOF
Usage: $0 [OPTIONS]

Create backup of SurrealDB data directory.

Options:
    --output DIR       Backup directory (default: ./backups)
    --data-dir DIR     Data directory to backup (default: ./data/bookstrap.db)
    --keep N           Keep last N backups (default: 7)
    --verify           Verify backup integrity after creation
    -h, --help         Show this help message

Examples:
    # Create backup with defaults
    $0

    # Create backup in specific directory
    $0 --output /mnt/backups

    # Keep only last 3 backups
    $0 --keep 3

    # Create and verify backup
    $0 --verify
EOF
            exit 0
            ;;
        *)
            print_error "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Validate inputs
if [[ ! -d "$DATA_DIR" ]]; then
    print_error "Data directory not found: $DATA_DIR"
    print_info "Make sure SurrealDB is initialized and data directory exists"
    exit 1
fi

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

# Generate timestamp
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="bookstrap_backup_${TIMESTAMP}.tar.gz"
BACKUP_PATH="${BACKUP_DIR}/${BACKUP_NAME}"

print_info "Creating backup of $DATA_DIR"
print_info "Backup file: $BACKUP_PATH"

# Create tar.gz backup
if tar -czf "$BACKUP_PATH" -C "$(dirname "$DATA_DIR")" "$(basename "$DATA_DIR")"; then
    BACKUP_SIZE=$(du -h "$BACKUP_PATH" | cut -f1)
    print_success "Backup created successfully ($BACKUP_SIZE)"
else
    print_error "Failed to create backup"
    exit 1
fi

# Verify backup if requested
if $VERIFY_BACKUP; then
    print_info "Verifying backup integrity..."
    if tar -tzf "$BACKUP_PATH" > /dev/null 2>&1; then
        print_success "Backup verification passed"
    else
        print_error "Backup verification failed - archive may be corrupted"
        exit 1
    fi
fi

# Clean up old backups
print_info "Cleaning up old backups (keeping last $KEEP_BACKUPS)..."

# List backups sorted by modification time (newest first)
BACKUP_COUNT=$(find "$BACKUP_DIR" -name "bookstrap_backup_*.tar.gz" | wc -l | tr -d ' ')

if [[ $BACKUP_COUNT -gt $KEEP_BACKUPS ]]; then
    REMOVE_COUNT=$((BACKUP_COUNT - KEEP_BACKUPS))
    print_info "Removing $REMOVE_COUNT old backup(s)..."

    # Remove oldest backups
    find "$BACKUP_DIR" -name "bookstrap_backup_*.tar.gz" -type f -printf '%T+ %p\n' | \
        sort | \
        head -n "$REMOVE_COUNT" | \
        cut -d' ' -f2- | \
        while read -r backup_file; do
            rm -f "$backup_file"
            print_info "Removed: $(basename "$backup_file")"
        done

    print_success "Old backups cleaned up"
else
    print_info "No old backups to remove ($BACKUP_COUNT backups total)"
fi

# Show summary
echo ""
print_success "Backup complete!"
echo "Backup file: $BACKUP_PATH"
echo "Backup size: $BACKUP_SIZE"
echo "Total backups: $(find "$BACKUP_DIR" -name "bookstrap_backup_*.tar.gz" | wc -l | tr -d ' ')"

# Show recent backups
echo ""
print_info "Recent backups:"
find "$BACKUP_DIR" -name "bookstrap_backup_*.tar.gz" -type f -printf '%T+ %p\n' | \
    sort -r | \
    head -n 5 | \
    while read -r backup_info; do
        backup_file=$(echo "$backup_info" | cut -d' ' -f2-)
        backup_size=$(du -h "$backup_file" | cut -f1)
        backup_date=$(echo "$backup_info" | cut -d'T' -f1)
        echo "  - $(basename "$backup_file") ($backup_size) - $backup_date"
    done

exit 0
