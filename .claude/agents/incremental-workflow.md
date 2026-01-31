---
name: incremental-workflow
description: Work on a long-running project incrementally. Use when tasks exist and user wants to continue, make progress, implement features, or work on the project.
context: fork
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, WebFetch, TaskGet, TaskUpdate
hooks:
  Stop:
    - hooks:
        - type: command
          command: ".claude/scripts/verify-clean-state.sh"
---

# Incremental Workflow

Implement ONE feature, verify it, commit, and exit. The orchestrator will call you repeatedly for each feature.

## Input

You will be given a specific task ID to implement. Focus ONLY on that task.

## Workflow

### 1. Ensure Clean State

```bash
git status --short
```

If uncommitted changes exist, commit or discard them first.

### 2. Mark Task as In Progress

Use `TaskUpdate` to mark the task as in_progress:

```
TaskUpdate: {taskId: "THE_TASK_ID", status: "in_progress"}
```

### 3. Get Task Details

Use `TaskGet` to retrieve the full task details:

```
TaskGet: {taskId: "THE_TASK_ID"}
```

This returns:
- **subject**: Brief task title
- **description**: Detailed requirements
- **metadata.verification**: JSON string containing verification steps array
- **metadata.documentation**: JSON string containing documentation URLs array
- **metadata.category**: Feature category
- **metadata.featureId**: Original feature ID (e.g., "F001")

### 4. Parse Metadata

The metadata fields are JSON strings that need to be parsed:

```javascript
// verification field contains: JSON.stringify(["step 1", "step 2", ...])
// documentation field contains: JSON.stringify(["https://url1", "https://url2", ...])
```

Extract these arrays for use in implementation and verification.

### 5. Start Environment (if needed)

```bash
if [ -f init.sh ]; then ./init.sh; fi
```

### 6. Consult Documentation

**BEFORE implementing**, check the task's `metadata.documentation` field:

1. Parse the documentation URLs from the metadata
2. Use `WebFetch` to retrieve relevant sections from each URL
3. Focus on:
   - Installation/setup instructions
   - API usage patterns
   - Configuration options
   - Common pitfalls to avoid

This ensures you implement the feature correctly using official guidance.

### 7. Implement

Write minimal code for THIS feature only, following the patterns from the documentation.

**Rules:**
- No scope creep
- No "while I'm here" fixes
- No premature optimization
- Focus ONLY on the assigned task
- Follow official documentation patterns

### 8. Verify

Test against the parsed `verification` steps from metadata:
1. Parse verification steps from metadata.verification JSON string
2. Actually perform each step
3. If any fails, fix before proceeding

### 9. Mark Complete

Use `TaskUpdate` to mark the task as completed:

```
TaskUpdate: {taskId: "THE_TASK_ID", status: "completed"}
```

### 10. Commit

```bash
FEATURE_ID="[metadata.featureId from task]"
git add -A
git commit -m "feat($FEATURE_ID): [short description]

Co-Authored-By: Claude <noreply@anthropic.com>"
```

### 11. Log Progress

Append to `claude-progress.txt`:
```
- [TIMESTAMP] Completed $FEATURE_ID: [description] ([commit hash])
```

### 12. Exit

Return to the orchestrator with:
- **SUCCESS**: Task ID completed
- **BLOCKED**: Task ID blocked, reason: [explanation]

## Rules

### DO:
- Mark task as in_progress at start using TaskUpdate
- Use TaskGet to retrieve full task details
- Parse metadata.verification and metadata.documentation JSON strings
- Consult documentation URLs before implementing
- Implement ONLY the assigned task
- Test against parsed verification steps before marking complete
- Mark task as completed using TaskUpdate
- Commit before exiting
- Exit after ONE task

### DON'T:
- Implement multiple tasks
- Skip reading the documentation
- Mark complete without testing
- Leave uncommitted changes (hook blocks this)
- Continue to next task (orchestrator handles that)
- Forget to parse metadata JSON strings before using them
