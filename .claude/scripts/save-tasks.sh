#!/bin/bash
# Hook: Saves runtime tasks to git-tracked directory at session end
# Triggered by: SessionEnd hook in harness workflow
#
# Persists task list from Claude's runtime directory (~/.claude/tasks/)
# to project's .claude/tasks/ for version control

set -e

# Read JSON input from stdin (required for hooks)
input=$(cat)

# Check for recursive invocation to prevent infinite loops
session_end_hook_active=$(echo "$input" | jq -r '.session_end_hook_active // false' 2>/dev/null)
if [ "$session_end_hook_active" = "true" ]; then
  exit 0
fi

# Check dependencies
for cmd in jq; do
  if ! command -v "$cmd" &> /dev/null; then
    echo "Error: $cmd is required but not installed" >&2
    exit 0  # Don't block, just warn
  fi
done

# Check if we're using harness task management
if [ ! -f .harness-task-list-id ]; then
  # Not a harness project with tasks, skip silently
  exit 0
fi

# Read the task list ID
TASK_LIST_ID=$(cat .harness-task-list-id)

if [ -z "$TASK_LIST_ID" ]; then
  echo "Warning: .harness-task-list-id is empty, skipping task save" >&2
  exit 0
fi

# Define source and destination directories
RUNTIME_DIR="$HOME/.claude/tasks/$TASK_LIST_ID"
PROJECT_DIR=".claude/tasks"

# Check if runtime tasks exist
if [ ! -d "$RUNTIME_DIR" ]; then
  echo "Note: No runtime tasks found at $RUNTIME_DIR, skipping task save" >&2
  exit 0
fi

# Ensure project task directory exists
mkdir -p "$PROJECT_DIR"

# Copy all JSON task files from runtime to project
COPIED=0
if ls "$RUNTIME_DIR"/*.json >/dev/null 2>&1; then
  for task_file in "$RUNTIME_DIR"/*.json; do
    if [ -f "$task_file" ]; then
      cp "$task_file" "$PROJECT_DIR/"
      COPIED=$((COPIED + 1))
    fi
  done
  echo "Saved $COPIED task file(s) to $PROJECT_DIR"
else
  echo "Note: No task files to save in $RUNTIME_DIR" >&2
fi

exit 0
