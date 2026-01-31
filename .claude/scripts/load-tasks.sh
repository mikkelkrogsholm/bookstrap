#!/bin/bash
# Hook: Loads persisted tasks into Claude Code runtime at session start
# Triggered by: SessionStart hook in incremental-workflow agent

set -e

# Read JSON input from stdin (required for hooks)
input=$(cat)

# Check dependencies
for cmd in jq; do
  if ! command -v "$cmd" &> /dev/null; then
    echo "Error: $cmd is required but not installed" >&2
    exit 0  # Don't block session, just warn
  fi
done

# Check if .harness-task-list-id exists
if [ ! -f .harness-task-list-id ]; then
  # No task list ID means this is first run or no tasks to load
  exit 0
fi

# Read the task list ID
task_list_id=$(cat .harness-task-list-id)

if [ -z "$task_list_id" ]; then
  echo "Warning: .harness-task-list-id is empty" >&2
  exit 0
fi

# Check if .claude/tasks directory exists
if [ ! -d .claude/tasks ]; then
  # No persisted tasks to load
  exit 0
fi

# Create runtime tasks directory if it doesn't exist
runtime_tasks_dir="$HOME/.claude/tasks/$task_list_id"
mkdir -p "$runtime_tasks_dir"

# Copy all task JSON files to runtime directory
task_count=0
for task_file in .claude/tasks/*.json; do
  # Check if glob matched any files
  if [ ! -f "$task_file" ]; then
    break
  fi

  # Copy task file to runtime directory
  cp "$task_file" "$runtime_tasks_dir/" 2>/dev/null || {
    echo "Warning: Failed to copy $task_file" >&2
    continue
  }

  task_count=$((task_count + 1))
done

if [ $task_count -gt 0 ]; then
  echo "Loaded $task_count task(s) from .claude/tasks/" >&2
fi

exit 0
