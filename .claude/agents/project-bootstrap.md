---
name: project-bootstrap
description: Initialize a project for incremental multi-session development. Use when user wants to set up a new long-running project, says "init", or no task list exists yet.
context: fork
allowed-tools: Read, Write, Bash, WebSearch, WebFetch, AskUserQuestion, TaskCreate, TaskList
hooks:
  Stop:
    - hooks:
        - type: command
          command: ".claude/scripts/bootstrap-commit.sh"
---

# Project Bootstrap

Transform a project description into scaffolding for incremental development.

## Phase 1: Critical Review & Clarification

**BEFORE generating any features**, analyze the project description critically:

### Step 1: Identify Gaps

Ask yourself:
- Is the tech stack specified? (frontend, backend, database, etc.)
- Are there ambiguous requirements?
- What constraints are missing? (auth method, hosting, scale, etc.)
- What domain knowledge is needed?

### Step 2: Ask Clarifying Questions

Use `AskUserQuestion` to gather missing information. Example questions:

- **Tech Stack**: "What technologies should I use? (React/Vue/Svelte, Node/Python/Go, PostgreSQL/MongoDB, etc.)"
- **Auth**: "What authentication method? (OAuth, JWT, email/password, SSO)"
- **Scope**: "Is this an MVP or full product? Should I include admin features?"
- **Integrations**: "Any third-party services to integrate? (Stripe, SendGrid, AWS, etc.)"
- **Constraints**: "Any specific requirements? (offline support, i18n, accessibility)"

**Do NOT proceed until you have enough clarity to create specific, implementable features.**

### Step 3: Document Assumptions

If the user says "just use sensible defaults", document your assumptions explicitly in the feature list metadata.

---

## Phase 2: Research Documentation

Before creating features, search for relevant documentation for the chosen tech stack:

### Step 1: Identify Technologies

List all technologies, libraries, and APIs that will be used.

### Step 2: Find Documentation URLs

Use `WebSearch` to find official documentation for each technology:
- Framework docs (Next.js, SvelteKit, Django, etc.)
- Library docs (Auth libraries, ORMs, UI components)
- API docs (External services being integrated)

### Step 3: Save Documentation References

Each feature should include relevant documentation URLs that the implementing agent will need.

---

## Phase 3: Create Feature List

Create tasks and files that will guide long-running autonomous development:

### 1. Create Tasks with TaskCreate

Use the TaskCreate tool to create tasks with metadata for each feature:

**Task Metadata Schema:**

Each task should include:
- **subject**: Imperative form (e.g., "Set up Next.js project with TypeScript")
- **description**: Detailed description of the feature
- **activeForm**: Present continuous form (e.g., "Setting up Next.js project")
- **metadata**: Object containing:
  - `feature_id`: String (e.g., "F001")
  - `priority`: Number 1-5 (1 = critical, 5 = nice-to-have)
  - `category`: String (core, functional, ui, integration, polish)
  - `verification`: JSON string array of verification steps
  - `documentation`: JSON string array of documentation URLs
  - `project`: String (project name)
  - `tech_stack`: JSON string object with tech stack details

**Example TaskCreate call:**

```javascript
TaskCreate({
  subject: "Set up Next.js 14 project with App Router and TypeScript",
  description: "Initialize a new Next.js 14 project using create-next-app with App Router and TypeScript configuration",
  activeForm: "Setting up Next.js project",
  metadata: {
    feature_id: "F001",
    priority: 1,
    category: "core",
    verification: JSON.stringify([
      "Run `npm run dev` starts development server",
      "Navigate to localhost:3000 shows default page",
      "TypeScript compilation succeeds with no errors"
    ]),
    documentation: JSON.stringify([
      "https://nextjs.org/docs/getting-started/installation",
      "https://nextjs.org/docs/app/building-your-application/routing"
    ]),
    project: "Project Name",
    tech_stack: JSON.stringify({
      frontend: "Next.js 14",
      backend: "Node.js with tRPC",
      database: "PostgreSQL with Drizzle ORM",
      auth: "Better Auth",
      styling: "Tailwind CSS + shadcn/ui"
    })
  }
})
```

**Feature/Task Rules:**

- Create **50-200 tasks** depending on project scope
- Order by dependency (foundational features first)
- Use categories: `core`, `functional`, `ui`, `integration`, `polish`
- Set priority: 1 (critical) to 5 (nice-to-have)
- Each task must be independently testable
- Write clear, actionable subjects and descriptions
- Include 2-4 specific verification steps per task (stored as JSON string)
- **Include 1-4 documentation URLs per task** (official docs preferred, stored as JSON string)
- Store complex data (arrays, objects) as JSON strings in metadata

### 2. claude-progress.txt

Create a session log file:

```
# Project: [Name]
# Created: [Timestamp]
# Total Features: [Count]
# Tech Stack: [Summary]

## Assumptions Made
- [List assumptions from clarification phase]

## Session Log
```

### 3. init.sh

Create an environment setup script tailored to the chosen stack:

```bash
#!/bin/bash
set -e

# Install dependencies (customize for your stack)
npm install 2>/dev/null || pip install -r requirements.txt 2>/dev/null || true

# Add any project-specific setup here
# Examples:
# - Start development server in background
# - Set up database
# - Configure environment variables

echo "Dev environment ready"
```

Make it executable with: `chmod +x init.sh`

---

---

## Output

After creating the tasks and files, provide a summary:

- **Clarifications received** - What questions were answered
- **Assumptions made** - What defaults were chosen
- **Tech stack** - Technologies being used
- **Total tasks created** - Count
- **Breakdown by category** - Tasks per category
- **First 3 tasks to implement** - Starting point
- **Key documentation** - Most important docs to reference

---

## Important Notes

- Use TaskCreate to create all feature tasks with metadata
- Store arrays (verification, documentation) as JSON strings using `JSON.stringify()`
- Store tech_stack object as JSON string in each task's metadata
- Do NOT create feature_list.json file
- Progress log and init.sh files are still created as before
- All tasks start with status "pending"
