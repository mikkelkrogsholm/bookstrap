#!/bin/bash
# One-time migration script: Converts feature_list.json to task-based format
# Usage: ./scripts/migrate-features.sh

set -e

# Color output for better readability
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check dependencies
for cmd in jq; do
  if ! command -v "$cmd" &> /dev/null; then
    echo -e "${RED}Error: $cmd is required but not installed${NC}" >&2
    exit 1
  fi
done

# Check if feature_list.json exists
if [ ! -f "feature_list.json" ]; then
  echo -e "${RED}Error: feature_list.json not found in current directory${NC}" >&2
  echo "Please run this script from the project root where feature_list.json exists" >&2
  exit 1
fi

echo -e "${GREEN}Starting migration from feature_list.json to task format...${NC}"

# Create backup directory
BACKUP_DIR=".backup/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"
echo -e "${YELLOW}Created backup directory: $BACKUP_DIR${NC}"

# Backup old files
if [ -f "feature_list.json" ]; then
  cp feature_list.json "$BACKUP_DIR/"
  echo "Backed up: feature_list.json"
fi

if [ -f "claude-progress.txt" ]; then
  cp claude-progress.txt "$BACKUP_DIR/"
  echo "Backed up: claude-progress.txt"
fi

if [ -f "init.sh" ]; then
  cp init.sh "$BACKUP_DIR/"
  echo "Backed up: init.sh"
fi

# Create .claude/tasks directory
mkdir -p .claude/tasks
echo -e "${GREEN}Created directory: .claude/tasks${NC}"

# Read project metadata
project_name=$(jq -r '.project // "Unknown Project"' feature_list.json)
tech_stack=$(jq -c '.tech_stack // {}' feature_list.json)
assumptions=$(jq -c '.assumptions // []' feature_list.json)

echo -e "${GREEN}Project: $project_name${NC}"
echo "Tech Stack: $tech_stack"
echo "Assumptions: $assumptions"
echo ""

# Count features
total_features=$(jq '.features | length' feature_list.json)
echo -e "${GREEN}Found $total_features features to migrate${NC}"
echo ""

# Migrate each feature to a task file
migrated=0
skipped=0

jq -c '.features[]' feature_list.json | while read -r feature; do
  feature_id=$(echo "$feature" | jq -r '.id')
  description=$(echo "$feature" | jq -r '.description')
  priority=$(echo "$feature" | jq -r '.priority // 999')
  category=$(echo "$feature" | jq -r '.category // "unknown"')
  completed=$(echo "$feature" | jq -r '.passes // false')
  completed_at=$(echo "$feature" | jq -r '.completed_at // null')

  # Extract arrays as JSON strings for metadata
  verification=$(echo "$feature" | jq -c '.verification // []')
  documentation=$(echo "$feature" | jq -c '.documentation // []')

  # Determine task status
  if [ "$completed" = "true" ]; then
    status="completed"
  else
    status="pending"
  fi

  # Create task file
  task_file=".claude/tasks/${feature_id}.json"

  # Build verification steps as formatted string
  verification_text=$(echo "$verification" | jq -r '.[]' | sed 's/^/- /')

  # Build documentation as formatted string
  documentation_text=$(echo "$documentation" | jq -r '.[]' | sed 's/^/- /')

  # Build description with proper escaping
  full_description="Feature ID: $feature_id
Category: $category
Priority: $priority

Verification Steps:
$verification_text

Documentation:
$documentation_text"

  # Build the task JSON using jq to ensure proper escaping
  jq -n \
    --arg subject "$description" \
    --arg description "$full_description" \
    --arg status "$status" \
    --arg feature_id "$feature_id" \
    --argjson priority "$priority" \
    --arg category "$category" \
    --argjson verification "$verification" \
    --argjson documentation "$documentation" \
    '{
      subject: $subject,
      description: $description,
      status: $status,
      metadata: {
        featureId: $feature_id,
        priority: $priority,
        category: $category,
        verification: $verification,
        documentation: $documentation,
        migratedFrom: "feature_list.json"
      }
    }' > "$task_file"

  # Add completed_at if the task was completed
  if [ "$completed_at" != "null" ] && [ "$completed_at" != "" ]; then
    # Update the JSON to add completedAt
    jq --arg completed_at "$completed_at" '.metadata.completedAt = $completed_at' "$task_file" > "${task_file}.tmp"
    mv "${task_file}.tmp" "$task_file"
  fi

  echo -e "${GREEN}✓${NC} Migrated: $feature_id - $description"
  migrated=$((migrated + 1))
done

echo ""
echo -e "${GREEN}════════════════════════════════════════${NC}"
echo -e "${GREEN}Migration Complete!${NC}"
echo -e "${GREEN}════════════════════════════════════════${NC}"
echo "Migrated: $migrated features"
echo "Task files created in: .claude/tasks/"
echo "Backup created in: $BACKUP_DIR"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "1. Review the migrated tasks in .claude/tasks/"
echo "2. Run '/harness:status' to verify the migration"
echo "3. Run '/harness:continue' to resume development with the new format"
echo ""
echo -e "${YELLOW}Note:${NC} The old feature_list.json is still in place but backed up."
echo "You may want to remove it after verifying the migration is successful."
