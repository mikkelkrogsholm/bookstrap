#!/bin/bash
# Hook: Setup hook for harness plugin
# Triggered by: Plugin load (runs once when plugin is first loaded)
#
# Creates:
# - .harness-task-list-id with unique ID (if missing)
# - .claude/tasks/ directory structure (if missing)

set -e

# Read JSON input from stdin (required for hooks)
input=$(cat)

# Generate unique ID for task list if .harness-task-list-id doesn't exist
if [ ! -f .harness-task-list-id ]; then
  # Generate a unique ID using timestamp and random hex
  TASK_LIST_ID="harness-$(date +%s)-$(openssl rand -hex 4 2>/dev/null || echo $RANDOM)"
  echo "$TASK_LIST_ID" > .harness-task-list-id
  echo "Created .harness-task-list-id with ID: $TASK_LIST_ID"
fi

# Create .claude/tasks/ directory if it doesn't exist
if [ ! -d .claude/tasks ]; then
  mkdir -p .claude/tasks
  echo "Created .claude/tasks/ directory"
fi

exit 0
