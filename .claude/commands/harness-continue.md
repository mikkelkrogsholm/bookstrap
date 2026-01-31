---
description: Autonomously implement ALL remaining features until complete
allowed-tools:
  - Bash(*)
  - Read
  - TaskList
  - TaskGet
  - TaskUpdate
  - Skill
---

# Continue Development (Autonomous)

You will work through ALL remaining features until the project is complete. Do NOT stop after one feature.

## Pre-flight

Check if tasks exist using TaskList. If no tasks are found, prompt the user to run `/harness:init` first.

## The Loop

Execute this loop until no pending tasks remain:

```
WHILE pending tasks exist:
    1. Get all tasks using TaskList
    2. Filter for pending tasks with no blockers
    3. Sort by priority (metadata.priority field, lower number = higher priority)
    4. Select the highest priority task
    5. Use the incremental-workflow agent to implement it
    6. Check result
    7. CONTINUE to next task (do NOT stop)
END WHILE
```

### Get Next Task

1. Call `TaskList` to get all tasks
2. Filter for tasks where:
   - `status == "pending"`
   - `blockedBy` is empty (no blockers)
   - `owner` is empty or unassigned
3. Sort by `metadata.priority` (ascending - lower numbers first)
4. Select the first task from the sorted list

If no eligible tasks exist → ALL DONE or ALL BLOCKED. Report completion and stop.

### Implement Task

Use the `incremental-workflow` agent with the Skill tool:

> Implement task [TASK_ID]: [SUBJECT]

Pass the task ID to the agent. The agent runs in its own context. It will implement, verify, commit, and return.

### After Each Task

- Call `TaskList` again to get the next pending task
- If task was blocked, log it and continue to next
- **DO NOT STOP** - immediately proceed to the next task

## Critical Rules

1. **KEEP GOING** - Do not stop after one task
2. **ONE AT A TIME** - Use the agent once per task (fresh context each time)
3. **NO DIRECT IMPLEMENTATION** - Always delegate to the agent, never implement tasks yourself
4. **LOOP UNTIL DONE** - Only stop when ALL tasks are complete or all remaining are blocked
5. **NO TASKS FOUND** - If TaskList returns no tasks, prompt user to run `/harness:init`

## Completion

When no pending tasks remain, call `TaskList` to get final statistics:
- Count total tasks
- Count completed tasks
- Count blocked tasks (pending but have blockedBy dependencies)

Report:
- Tasks completed this session
- Any blocked tasks with reasons
- Final status: COMPLETE or BLOCKED
