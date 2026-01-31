---
description: Show project status without making changes
allowed-tools:
  - TaskList
  - Bash
---

# Project Status

Show the current status of the long-running project without making any changes.

## Get All Tasks

First, retrieve all tasks from the task system:

Use TaskList to get all tasks. If the task list is empty, inform the user:

```
No long-running project found in this directory.
Run /harness:init to set one up.
```

## Calculate Progress

Once you have the task list, calculate:

1. **Total tasks**: Count all tasks
2. **Completed tasks**: Count tasks where status = "completed"
3. **In progress tasks**: Count tasks where status = "in_progress"
4. **Pending tasks**: Count tasks where status = "pending"
5. **Completion percentage**: (completed / total) * 100

## Group by Category

Organize tasks by their `metadata.category` field:

- Extract unique categories from all tasks
- For each category, count:
  - Total tasks in that category
  - Completed tasks in that category
  - Calculate category completion percentage

Sort categories by name for consistent display.

## Display Status Report

Present a comprehensive status report with the following sections:

### Overall Progress
Show completion percentage and counts:
```
Progress: X / Y tasks completed (Z%)
  - Completed: X
  - In Progress: N
  - Pending: M
```

### Progress by Category
For each category (sorted alphabetically):
```
[Category Name]: X/Y completed (Z%)
```

### Next Tasks by Priority
Show the next 3-5 pending tasks, sorted by metadata.priority (ascending):
```
Next Tasks:
1. [Priority P] [Category] Task Subject
   Verification:
   - verification step 1
   - verification step 2
   Documentation:
   - doc URL 1
   - doc URL 2

2. [Priority P] [Category] Task Subject
   ...
```

Display verification steps from `metadata.verification` array and documentation URLs from `metadata.documentation` array.

### Git State
Show recent commits and working tree status:
```bash
echo "Recent commits:"
git log --oneline -5 2>/dev/null || echo "Not a git repository"
echo ""
echo "Working tree:"
git status --short 2>/dev/null || echo "Not a git repository"
```

## Format Guidelines

- Use clear section headers with markdown formatting
- Show percentages rounded to nearest integer
- Display verification steps and documentation as bulleted lists
- Keep the display concise but informative
- Handle edge cases gracefully:
  - No tasks: prompt to run /harness:init
  - No pending tasks: congratulate on completion
  - No git repository: skip git section with friendly message

This is a **read-only** command - do not modify any tasks or files.
