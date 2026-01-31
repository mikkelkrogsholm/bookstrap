---
description: Initialize a new long-running project for incremental development
argument-hint: <project description>
allowed-tools:
  - Bash(*)
  - Read
  - AskUserQuestion
  - TaskCreate
---

# Initialize Long-Running Project

Set up a new project for incremental multi-session development.

## Project Description

The user wants to build: **$ARGUMENTS**

## Pre-flight: Check for Existing Project

First, check if this project needs migration from the old format:

```bash
if [ -f feature_list.json ]; then
  echo "MIGRATION_NEEDED"
else
  echo "NEW_PROJECT"
fi
```

### If MIGRATION_NEEDED

An existing `feature_list.json` file was found. Offer to migrate it to the new task-based format:

1. Ask the user if they want to migrate the existing feature list to the new format
2. If they confirm:
   - Run the migration script: `bash scripts/migrate-features.sh`
   - Check if `.harness-task-list-id` exists, if not create it with a UUID
   - Load tasks into the runtime using TaskCreate for each task file in `.claude/tasks/`
   - Report migration results
3. If they decline:
   - Inform them they can run `/harness:init` again to migrate later
   - Exit without changes

### If NEW_PROJECT

Use the `project-bootstrap` agent to create the project scaffolding:

1. **Tasks** - Comprehensive task breakdown (50-200 tasks) created with TaskCreate
2. **claude-progress.txt** - Session log for tracking progress
3. **init.sh** - Development environment setup script

The agent runs in its own context and will automatically commit the files when complete.

## After Initialization

Return a summary including:
- Total features created (or tasks migrated)
- Breakdown by category
- First 3 features to implement
- How to continue development with `/harness:continue`
