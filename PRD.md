# Bookstrap: Product Requirements Document

## Overview

**Bookstrap** is a **framework-agnostic** plugin for autonomous, research-grounded book writing. It extends the [Harness](https://github.com/mikkelkrogsholm/harness) orchestrator pattern to handle long-form writing projects by breaking them into discrete, testable tasks with full database backing.

Bookstrap works with any LLM agent framework — Claude Code, Gemini, OpenAI Codex, or others. The LLM is provided by the framework; Bookstrap handles orchestration, database, embeddings, and entity extraction.

### Core Principles

1. **Research-first writing** — Every claim traceable to sources
2. **Separation of concerns** — Research mode fills the database, write mode drains it
3. **Atomic tasks** — Each task reads from and writes to the database
4. **Consistency enforcement** — Graph and timeline prevent contradictions
5. **Autonomous execution** — Runs through tasks without human intervention

---

## Required Documentation

Before implementing any component of Bookstrap, developers **must read** the relevant documentation:

| Task | Required Reading |
|------|------------------|
| Building or modifying **agents** | [`docs/subagents.md`](docs/subagents.md) — Subagent configuration, frontmatter, tools, permissions, hooks |
| Building or modifying **skills** | [`docs/skills.md`](docs/skills.md) — SKILL.md format, frontmatter, arguments, invocation control |
| Understanding **orchestration** | [Harness Plugin](https://github.com/mikkelkrogsholm/harness) — Original task orchestration pattern |
| Working with **SurrealDB** | [SurrealDB Docs](https://surrealdb.com/docs) — Queries, vectors, graph relationships |

These docs define the patterns and APIs that Bookstrap builds upon. Implementations that deviate from these specifications may not work correctly with Claude Code or other compatible agent frameworks.

---

## Problem Statement

Writing a book with AI assistance faces several challenges:

| Challenge | Traditional Approach | Bookstrap Solution |
|-----------|---------------------|-------------------|
| Context limits | Lose track of earlier chapters | Persistent database with hybrid RAG |
| Consistency | Characters/facts contradict | Graph relationships + timeline checks |
| Research grounding | Hallucinated facts | Source-linked writing, citation tracking |
| Long-running sessions | Manual session management | Orchestrated atomic tasks |
| Knowledge gaps | Unknown unknowns | Explicit gap detection and research cycles |

---

## Architecture

### System Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         BOOKSTRAP                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐          │
│  │    init     │───▶│   ingest    │───▶│plan-research│          │
│  └─────────────┘    └─────────────┘    └──────┬──────┘          │
│                                               │                  │
│                                               ▼                  │
│                                        ┌─────────────┐          │
│                                        │  research   │          │
│                                        └──────┬──────┘          │
│                                               │                  │
│                     ┌─────────────────────────┼───────┐         │
│                     │                         ▼       │         │
│                     │                  ┌─────────────┐│         │
│                     │                  │ plan-write  ││         │
│                     │                  └──────┬──────┘│         │
│                     │                         │       │         │
│                     │                         ▼       │         │
│                     │                  ┌─────────────┐│         │
│                     │    gaps found    │   write     ││         │
│                     └──────────────────┴──────┬──────┘│         │
│                                               │       │         │
│                                               ▼       │         │
│                                        ┌─────────────┐│         │
│                                        │    edit     ││         │
│                                        └─────────────┘│         │
│                                                       │         │
└───────────────────────────────────────────────────────┼─────────┘
                                                        │
                              ┌─────────────────────────┼─────────┐
                              │                         ▼         │
                              │              ┌─────────────────┐  │
                              │              │    SurrealDB    │  │
                              │              ├─────────────────┤  │
                              │              │ • Documents     │  │
                              │              │ • Embeddings    │  │
                              │              │ • Graph         │  │
                              │              │ • Timeline      │  │
                              │              └─────────────────┘  │
                              │                                   │
                              └───────────────────────────────────┘
```

### Database Architecture

SurrealDB serves as the single source of truth, handling:

| Capability | Implementation | Use Case |
|------------|---------------|----------|
| **Document storage** | Native records | Chapters, sections, research, notes |
| **Vector embeddings** | Native vector type | Semantic search for similar content |
| **Graph relationships** | `RELATE` statements | Character→event, source→claim, idea→idea |
| **Timeline** | Sequence fields + datetime | Chronological consistency |

#### Schema Overview

```surql
-- Core content
DEFINE TABLE chapter SCHEMAFULL;
DEFINE FIELD content ON chapter TYPE string;
DEFINE FIELD embedding ON chapter TYPE array<float>;
DEFINE FIELD sequence ON chapter TYPE int;
DEFINE FIELD word_count ON chapter TYPE int;
DEFINE FIELD status ON chapter TYPE string DEFAULT 'draft';
DEFINE FIELD created_at ON chapter TYPE datetime DEFAULT time::now();

DEFINE TABLE section SCHEMAFULL;
DEFINE FIELD content ON section TYPE string;
DEFINE FIELD embedding ON section TYPE array<float>;
DEFINE FIELD chapter ON section TYPE record<chapter>;
DEFINE FIELD sequence ON section TYPE int;
DEFINE FIELD created_at ON section TYPE datetime DEFAULT time::now();

-- Research & sources
DEFINE TABLE source SCHEMAFULL;
DEFINE FIELD title ON source TYPE string;
DEFINE FIELD content ON source TYPE string;
DEFINE FIELD embedding ON source TYPE array<float>;
DEFINE FIELD url ON source TYPE option<string>;
DEFINE FIELD source_type ON source TYPE string; -- 'primary', 'secondary', 'web'
DEFINE FIELD reliability ON source TYPE string; -- 'high', 'medium', 'low'
DEFINE FIELD ingested_at ON source TYPE datetime DEFAULT time::now();
DEFINE FIELD ingested_during ON source TYPE string; -- 'bootstrap', 'research', 'writing'

-- Entities
DEFINE TABLE character SCHEMAFULL;
DEFINE FIELD name ON character TYPE string;
DEFINE FIELD description ON character TYPE string;
DEFINE FIELD embedding ON character TYPE array<float>;
DEFINE FIELD introduced_in ON character TYPE record<section>;
DEFINE FIELD status ON character TYPE string DEFAULT 'alive';

DEFINE TABLE location SCHEMAFULL;
DEFINE FIELD name ON location TYPE string;
DEFINE FIELD description ON location TYPE string;
DEFINE FIELD embedding ON location TYPE array<float>;
DEFINE FIELD introduced ON location TYPE bool DEFAULT false;

DEFINE TABLE event SCHEMAFULL;
DEFINE FIELD name ON event TYPE string;
DEFINE FIELD description ON event TYPE string;
DEFINE FIELD embedding ON event TYPE array<float>;
DEFINE FIELD sequence ON event TYPE int;
DEFINE FIELD date ON event TYPE option<datetime>;

DEFINE TABLE concept SCHEMAFULL;
DEFINE FIELD name ON concept TYPE string;
DEFINE FIELD description ON concept TYPE string;
DEFINE FIELD embedding ON concept TYPE array<float>;

-- Knowledge gaps
DEFINE TABLE knowledge_gap SCHEMAFULL;
DEFINE FIELD question ON knowledge_gap TYPE string;
DEFINE FIELD context ON knowledge_gap TYPE string;
DEFINE FIELD resolved ON knowledge_gap TYPE bool DEFAULT false;
DEFINE FIELD resolved_by ON knowledge_gap TYPE option<record<source>>;
DEFINE FIELD created_at ON knowledge_gap TYPE datetime DEFAULT time::now();

-- BRD storage
DEFINE TABLE brd SCHEMAFULL;
DEFINE FIELD content ON brd TYPE string;
DEFINE FIELD version ON brd TYPE int DEFAULT 1;
DEFINE FIELD created_at ON brd TYPE datetime DEFAULT time::now();

-- Relationships (edges)
DEFINE TABLE appears_in SCHEMAFULL; -- character -> section
DEFINE TABLE located_in SCHEMAFULL; -- section -> location
DEFINE TABLE cites SCHEMAFULL; -- section -> source
DEFINE TABLE supports SCHEMAFULL; -- source -> concept
DEFINE TABLE precedes SCHEMAFULL; -- event -> event
DEFINE TABLE follows SCHEMAFULL; -- event -> event
DEFINE TABLE knows SCHEMAFULL; -- character -> character
DEFINE TABLE related_to SCHEMAFULL; -- concept -> concept
```

---

## Configuration

Bookstrap uses a `bookstrap.config.json` file for all settings. This file is created during `/bookstrap-init` with sensible defaults.

### Design Principles

- **Framework-agnostic**: LLM models are provided by the host framework (Claude Code, Gemini, etc.), not configured here
- **One database per book**: Clean isolation, easy archiving
- **Dual output**: Content stored in both database and `manuscript/` folder
- **Fully autonomous**: No human checkpoints during execution
- **Atomic commits**: Git commit after each completed task

### Configuration Schema

```json
{
  "$schema": "./bookstrap.schema.json",
  "version": "1.0.0",

  "embeddings": {
    "provider": "gemini",
    "model": "text-embedding-004",
    "dimensions": 768,
    "api_key_env": "GEMINI_API_KEY"
  },

  "extraction": {
    "provider": "llm",
    "chunking": {
      "strategy": "semantic",
      "max_tokens": 1024,
      "overlap": 128
    }
  },

  "surrealdb": {
    "host": "localhost",
    "port": 8000,
    "namespace": "bookstrap",
    "database": "my_book",
    "username": "root",
    "password_env": "SURREAL_PASSWORD"
  },

  "git": {
    "auto_commit": true,
    "commit_after": "task",
    "message_format": "[bookstrap] {{task_type}}: {{task_subject}}",
    "author": {
      "name": "Bookstrap",
      "email": "bookstrap@local"
    }
  },

  "research": {
    "provider": "tavily",
    "api_key_env": "TAVILY_API_KEY",
    "rate_limit": {
      "requests_per_minute": 10
    },
    "blocked_domains": [],
    "allowed_domains": [],
    "max_sources_per_task": 5
  },

  "output": {
    "manuscript_dir": "./manuscript",
    "file_format": "markdown",
    "naming": {
      "chapter": "chapter-{{sequence}}-{{slug}}.md",
      "section": "{{chapter}}/section-{{sequence}}-{{slug}}.md"
    },
    "export_formats": ["markdown", "epub", "pdf"]
  },

  "logging": {
    "level": "info",
    "output": "./logs/bookstrap.log",
    "console": true,
    "include_timestamps": true
  },

  "hooks": {
    "pre_task": null,
    "post_task": null,
    "on_chapter_complete": null,
    "on_gap_found": null,
    "on_error": null
  }
}
```

### Configuration Sections

#### `embeddings`

Configure the embedding provider for semantic search.

| Field | Type | Description |
|-------|------|-------------|
| `provider` | string | `"gemini"`, `"openai"`, `"ollama"`, `"lmstudio"` |
| `model` | string | Model name (provider-specific) |
| `dimensions` | number | Vector dimensions (must match model output) |
| `api_key_env` | string | Environment variable containing API key |
| `base_url` | string | (Optional) Custom endpoint for local models |

**Provider Examples**:

```json
// Gemini
{
  "provider": "gemini",
  "model": "text-embedding-004",
  "dimensions": 768,
  "api_key_env": "GEMINI_API_KEY"
}

// OpenAI
{
  "provider": "openai",
  "model": "text-embedding-3-small",
  "dimensions": 1536,
  "api_key_env": "OPENAI_API_KEY"
}

// Ollama (local)
{
  "provider": "ollama",
  "model": "nomic-embed-text",
  "dimensions": 768,
  "base_url": "http://localhost:11434"
}

// LM Studio (local)
{
  "provider": "lmstudio",
  "model": "nomic-ai/nomic-embed-text-v1.5-GGUF",
  "dimensions": 768,
  "base_url": "http://localhost:1234"
}
```

#### `extraction`

Configure entity extraction and document chunking.

| Field | Type | Description |
|-------|------|-------------|
| `provider` | string | `"llm"` (uses host framework's LLM) |
| `chunking.strategy` | string | `"semantic"` (LLM-based boundaries) |
| `chunking.max_tokens` | number | Maximum tokens per chunk |
| `chunking.overlap` | number | Token overlap between chunks |

Semantic chunking uses the host LLM to identify natural breakpoints (paragraph boundaries, topic shifts, scene changes) rather than fixed token windows.

#### `surrealdb`

Configure the SurrealDB connection.

| Field | Type | Description |
|-------|------|-------------|
| `host` | string | Database host |
| `port` | number | Database port |
| `namespace` | string | SurrealDB namespace |
| `database` | string | Database name (one per book) |
| `username` | string | Auth username |
| `password_env` | string | Environment variable for password |

**Docker Deployment** (default):

```bash
# Start SurrealDB via Docker
docker run -d --name surrealdb \
  -p 8000:8000 \
  -v ./data:/data \
  surrealdb/surrealdb:latest \
  start --user root --pass root file:/data/bookstrap.db
```

#### `git`

Configure automatic git commits.

| Field | Type | Description |
|-------|------|-------------|
| `auto_commit` | boolean | Enable/disable auto-commits |
| `commit_after` | string | `"task"` or `"chapter"` |
| `message_format` | string | Commit message template |
| `author.name` | string | Git author name |
| `author.email` | string | Git author email |

**Template Variables**:
- `{{task_type}}` — research, write, edit
- `{{task_subject}}` — task description
- `{{chapter}}` — chapter number
- `{{section}}` — section number

#### `research`

Configure web research capabilities.

| Field | Type | Description |
|-------|------|-------------|
| `provider` | string | `"tavily"`, `"brave"`, `"serper"`, `"google"` |
| `api_key_env` | string | Environment variable for API key |
| `rate_limit.requests_per_minute` | number | Rate limiting |
| `blocked_domains` | array | Domains to never fetch |
| `allowed_domains` | array | If set, only fetch from these |
| `max_sources_per_task` | number | Limit sources per research task |

#### `output`

Configure manuscript file output.

| Field | Type | Description |
|-------|------|-------------|
| `manuscript_dir` | string | Output directory path |
| `file_format` | string | `"markdown"` |
| `naming.chapter` | string | Chapter filename template |
| `naming.section` | string | Section filename template |
| `export_formats` | array | Final export formats |

**Naming Variables**:
- `{{sequence}}` — numeric order
- `{{slug}}` — URL-safe title

#### `logging`

Configure logging output.

| Field | Type | Description |
|-------|------|-------------|
| `level` | string | `"debug"`, `"info"`, `"warn"`, `"error"` |
| `output` | string | Log file path |
| `console` | boolean | Also log to console |
| `include_timestamps` | boolean | Add timestamps to log entries |

#### `hooks`

Configure custom automation scripts that run at key points.

| Hook | Trigger |
|------|---------|
| `pre_task` | Before each task starts |
| `post_task` | After each task completes |
| `on_chapter_complete` | When a chapter finishes |
| `on_gap_found` | When writing discovers a knowledge gap |
| `on_error` | When a task fails |

**Hook Format**:

```json
{
  "hooks": {
    "post_task": {
      "command": "./scripts/notify.sh",
      "args": ["{{task_type}}", "{{task_subject}}", "{{status}}"],
      "timeout": 30
    },
    "on_chapter_complete": {
      "command": "python",
      "args": ["./scripts/export_chapter.py", "{{chapter}}"],
      "timeout": 120
    }
  }
}
```

### Environment Variables

Sensitive values are stored in environment variables, not the config file:

```bash
# .env (add to .gitignore)
GEMINI_API_KEY=your_gemini_key
OPENAI_API_KEY=your_openai_key
TAVILY_API_KEY=your_tavily_key
SURREAL_PASSWORD=your_db_password
```

### Config File Location

Bookstrap looks for configuration in this order:

1. `./bookstrap.config.json` (project root)
2. `~/.config/bookstrap/config.json` (user default)
3. Built-in defaults

---

## Commands

### `/bookstrap-init`

**Purpose**: Create the Book Requirements Document (BRD) through guided questions.

**Flow**:
1. User provides initial book concept
2. Agent asks clarifying questions about genre, audience, structure, voice
3. Generates `BRD.md` and stores in database
4. Spins up SurrealDB if not running

**Input**: Natural language book concept
**Output**: `BRD.md` file, database initialized

**Example**:
```
/bookstrap-init Write a historical thriller about a female SOE agent in occupied France during WWII
```

---

### `/bookstrap-ingest`

**Purpose**: Load initial research corpus into the database.

**Flow**:
1. Accept file paths, URLs, or directories
2. For each source:
   - **Semantic chunking**: LLM identifies natural breakpoints (topics, scenes, paragraphs)
   - **Generate embeddings**: Via configured provider (Gemini, OpenAI, Ollama, etc.)
   - **LLM entity extraction**: Extract people, places, events, dates with context
   - **Auto-relationship creation**: Build graph edges from extracted entities
   - **Timeline construction**: Order events by extracted dates/sequences
3. Report ingestion statistics

**Input**: Paths to PDFs, markdown files, URLs, or directories
**Output**: Populated database with sources, entities, relationships

**Example**:
```
/bookstrap-ingest ./research/ https://example.com/article.html
```

---

### `/bookstrap-plan-research`

**Purpose**: Analyze BRD and corpus to identify knowledge gaps.

**Flow**:
1. Load BRD requirements
2. Query existing corpus coverage
3. Identify what's missing for each planned chapter/section
4. Generate prioritized research tasks
5. Store tasks in database

**Input**: None (reads from database)
**Output**: Research task list with priorities

**Example Output**:
```
Research Tasks Generated: 12

High Priority:
  1. SOE training protocols at Beaulieu 1942-1943
  2. Wireless operator procedures in occupied territory
  3. Lyon Resistance network structure

Medium Priority:
  4. Daily life details in Lyon 1943
  5. German counter-intelligence methods
  ...
```

---

### `/bookstrap-research`

**Purpose**: Execute research tasks autonomously.

**Flow**:
1. Load pending research tasks
2. For each task:
   - Web search for sources
   - Evaluate source reliability
   - Ingest relevant content
   - Extract entities and relationships
   - Mark knowledge gap as resolved
   - Commit progress
3. Continue until all tasks complete or blocked

**Input**: None (reads tasks from database)
**Output**: Ingested sources, resolved knowledge gaps

**Behavior**:
- Can access web
- Fills gaps in corpus
- Exploratory, messy
- Commits after each successful ingestion

---

### `/bookstrap-plan-write`

**Purpose**: Generate writing tasks from BRD and corpus.

**Flow**:
1. Load BRD structure
2. Analyze corpus for coverage
3. Generate chapter/section writing tasks
4. Each task specifies:
   - Required knowledge (must exist in DB)
   - Pre-write queries
   - Post-write storage operations
   - Consistency checks
5. Store tasks with dependencies

**Input**: None (reads from database)
**Output**: Writing task list with dependencies

**Task Structure**:
```json
{
  "taskId": "chapter-3-scene-2",
  "subject": "Write the confrontation scene",
  "blockedBy": ["chapter-3-scene-1"],
  "metadata": {
    "required_knowledge": [
      "character:anna.background",
      "location:safehouse.description",
      "event:discovery.details"
    ],
    "pre_queries": [
      "SELECT * FROM section WHERE embedding <|5|> $theme_vector",
      "SELECT * FROM character:anna->knows->character",
      "SELECT * FROM event WHERE sequence < 12 ORDER BY sequence DESC LIMIT 5"
    ],
    "post_writes": [
      "CREATE section SET content=$content, embedding=$vec, chapter=3, sequence=12",
      "RELATE character:anna->confronts->character:erik",
      "RELATE event:confrontation->follows->event:discovery"
    ],
    "consistency_checks": [
      "character:anna.status != 'dead'",
      "location:safehouse.introduced = true"
    ]
  }
}
```

---

### `/bookstrap-write`

**Purpose**: Execute writing tasks autonomously.

**Flow**:
1. Load pending writing tasks (respecting dependencies)
2. For each task:
   - Run pre-write queries (semantic search, graph, timeline)
   - Check consistency constraints
   - If knowledge gap found → flag and skip (do NOT web search)
   - Write section grounded in retrieved context
   - Run post-write storage (content, embeddings, relationships)
   - Commit changes
3. Continue until complete or blocked by gaps

**Input**: None (reads tasks from database)
**Output**: Written sections stored in database and as files

**Behavior**:
- Database only (no web access)
- Flags gaps instead of filling them
- Clean, grounded
- Commits after each section

---

### `/bookstrap-edit`

**Purpose**: Run editing passes over completed sections.

**Flow**:
1. Load completed sections
2. For each section:
   - Check voice consistency against BRD
   - Verify timeline consistency via graph queries
   - Flag factual contradictions
   - Check citation coverage
   - Suggest line-level improvements
3. Generate edit report or apply fixes

**Input**: None (reads from database)
**Output**: Edit suggestions, consistency report, optional fixes

---

### `/bookstrap-status`

**Purpose**: Show progress without making changes.

**Output**:
```
BOOKSTRAP STATUS
================

BRD: ✓ Complete (v2)
Database: Running (SurrealDB 2.0)

CORPUS
------
Sources: 47 ingested
  - Primary: 12
  - Secondary: 28
  - Web: 7
Entities: 156 extracted
  - Characters: 23
  - Locations: 45
  - Events: 88

RESEARCH
--------
Tasks: 3/15 complete
Gaps: 12 open, 8 resolved

WRITING
-------
Tasks: 7/32 complete
Chapters: 2/10 drafted
Word count: 12,450 / 80,000 target

NEXT ACTION
-----------
Recommended: /bookstrap-research (12 gaps blocking writing)
```

---

### `/bookstrap-query`

**Purpose**: Ad-hoc database queries for exploration.

**Examples**:
```
/bookstrap-query What do we know about Anna's time in Lyon?
/bookstrap-query Show me all scenes with character:erik
/bookstrap-query What sources support the claim about wireless protocols?
/bookstrap-query Timeline of events in chapter 3
```

---

## Agents

> **Required Reading**: Before building or modifying any agent, read [`docs/subagents.md`](docs/subagents.md) for the full specification on subagent configuration, frontmatter fields, tool restrictions, permission modes, hooks, and best practices.

### Agent Overview

| Agent | Purpose | DB Access | Web Access |
|-------|---------|-----------|------------|
| `brd-creator` | Creates Book Requirements Document | Write | No |
| `corpus-analyst` | Analyzes corpus, finds gaps | Read | No |
| `researcher` | Fetches and ingests sources | Read + Write | Yes |
| `outline-planner` | Structures chapters from corpus | Read | No |
| `writer` | Writes one section per invocation | Read + Write | No |
| `editor` | Consistency, voice, fact-check | Read | No |

### Agent Specifications

Each agent is defined as a Markdown file with YAML frontmatter. See [`docs/subagents.md`](docs/subagents.md) for:
- Supported frontmatter fields (`name`, `description`, `tools`, `disallowedTools`, `model`, `permissionMode`, `skills`, `hooks`)
- Tool restriction patterns
- Permission modes (`default`, `acceptEdits`, `dontAsk`, `bypassPermissions`, `plan`)
- Hook configuration for `PreToolUse`, `PostToolUse`, `Stop`
- Best practices for focused, single-purpose agents

#### `brd-creator`

**Location**: `agents/brd-creator.md`

**Responsibilities**:
- Ask structured questions about the book concept
- Generate comprehensive BRD
- Store BRD in database for reference

**Questions Framework**:
1. **Core**: Title, genre, word count target, audience
2. **Thesis/Premise**: One-sentence summary, core argument, takeaway
3. **Structure**: Format, POV, tense, timeline approach
4. **Voice**: Tone, comparable titles, sample passage
5. **Characters/Concepts**: Key figures with descriptions
6. **Research**: Known sources, areas needing research
7. **Constraints**: Must include, must avoid, sensitivity

**Output**: `BRD.md` file with all sections populated

---

#### `corpus-analyst`

**Location**: `agents/corpus-analyst.md`

**Responsibilities**:
- Analyze BRD requirements against corpus
- Identify knowledge gaps
- Generate research tasks with priorities
- Map coverage by chapter/topic

**Queries Used**:
```surql
-- Coverage analysis
SELECT chapter, count() as sources FROM section->cites->source GROUP BY chapter;

-- Gap detection
SELECT * FROM knowledge_gap WHERE resolved = false ORDER BY created_at;

-- Topic coverage
SELECT name, count() as mentions FROM concept<-related_to<-source GROUP BY name;
```

**Output**: Prioritized research task list

---

#### `researcher`

**Location**: `agents/researcher.md`

**Responsibilities**:
- Execute one research task per invocation
- Search web for relevant sources
- Evaluate source reliability
- Chunk and embed content
- Extract entities and relationships
- Update timeline with dates found
- Mark knowledge gaps resolved

**Source Evaluation Criteria**:
| Factor | Weight |
|--------|--------|
| Academic/peer-reviewed | High |
| Primary source | High |
| Reputable journalism | Medium |
| Wikipedia (for leads) | Low |
| Random blog | Very Low |

**Output**: Ingested source with entities and relationships

---

#### `outline-planner`

**Location**: `agents/outline-planner.md`

**Responsibilities**:
- Analyze BRD structure requirements
- Query corpus for available material
- Generate chapter and section outline
- Create writing tasks with dependencies
- Specify required knowledge per task

**Output**: Writing task list with full metadata

---

#### `writer`

**Location**: `agents/writer.md`

**Responsibilities**:
- Execute one writing task per invocation
- Run pre-write queries for context
- Check consistency constraints
- Write section grounded in sources
- Generate embeddings for new content
- Create relationships (cites, appears_in, etc.)
- Flag any gaps found (do not fill)

**Pre-Write Query Flow**:
```
1. Semantic search: "Find similar passages/themes"
2. Graph query: "Get relevant characters, their relationships"
3. Timeline check: "What's established before this point?"
4. Contradiction scan: "Any conflicting facts?"
```

**Post-Write Storage**:
```
1. Store content + embedding
2. Extract new entities mentioned
3. Create relationships
4. Update timeline sequence
5. Link to cited sources
```

**Output**: Section content, database updates, optional gap flags

---

#### `editor`

**Location**: `agents/editor.md`

**Responsibilities**:
- Review completed sections
- Check voice consistency against BRD
- Verify timeline via graph traversal
- Flag factual contradictions
- Check source coverage (uncited claims)
- Suggest line-level improvements

**Consistency Checks**:
```surql
-- Character state violations
SELECT * FROM section
WHERE ->appears_in->character.status = 'dead'
AND sequence > character.death_sequence;

-- Location not introduced
SELECT * FROM section
WHERE ->located_in->location.introduced = false;

-- Uncited factual claims
SELECT * FROM section
WHERE type = 'factual'
AND count(->cites->source) = 0;
```

**Output**: Edit report, consistency flags, suggestions

---

## Skills

> **Required Reading**: Before building or modifying any skill, read [`docs/skills.md`](docs/skills.md) for the full specification on SKILL.md format, frontmatter fields, argument substitution, supporting files, invocation control, and advanced patterns.

Skills provide specialized knowledge that agents load on-demand.

### Skill Structure

Each skill is a directory with a `SKILL.md` entrypoint. See [`docs/skills.md`](docs/skills.md) for:
- Frontmatter fields (`name`, `description`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `model`, `context`, `agent`, `hooks`)
- String substitutions (`$ARGUMENTS`, `$ARGUMENTS[N]`, `$N`, `${CLAUDE_SESSION_ID}`)
- Dynamic context injection with `!`command\`\` syntax
- Supporting files organization
- Invocation control (user-only vs model-only vs both)

```
skills/
├── brd/
│   └── SKILL.md              # BRD structure, question frameworks
│
├── corpus-analysis/
│   └── SKILL.md              # Gap detection, knowledge mapping
│
├── research/
│   ├── SKILL.md              # Source evaluation, ingestion
│   ├── web-search.md         # Search strategies
│   ├── extraction.md         # Entity extraction patterns
│   └── scripts/
│       ├── chunk.py          # Chunking strategies
│       └── embed.py          # Embedding generation
│
├── outlining/
│   ├── SKILL.md              # Story structure, planning
│   ├── fiction.md            # Plot arcs, pacing
│   ├── nonfiction.md         # Argument flow
│   └── templates/
│       └── outline.md
│
├── writing/
│   ├── SKILL.md              # Core writing workflow
│   ├── voice.md              # Voice consistency
│   ├── dialogue.md           # Dialogue craft
│   ├── citation.md           # Source integration
│   └── scripts/
│       └── pre-write-query.surql
│
├── editing/
│   ├── SKILL.md              # Editing passes
│   ├── continuity.md         # Consistency checking
│   ├── style.md              # Line-level editing
│   └── scripts/
│       └── consistency-check.surql
│
├── surrealdb/
│   ├── SKILL.md              # SurrealDB patterns
│   ├── schema.surql          # Database schema
│   └── queries/
│       ├── semantic.surql    # Vector search
│       ├── graph.surql       # Relationships
│       └── timeline.surql    # Temporal queries
│
└── genres/
    ├── thriller/
    │   └── SKILL.md          # Pacing, tension
    ├── historical/
    │   └── SKILL.md          # Period accuracy
    ├── memoir/
    │   └── SKILL.md          # Truth/narrative balance
    └── technical/
        └── SKILL.md          # Clarity, examples
```

### Agent → Skill Mapping

| Agent | Primary Skill | Secondary Skills |
|-------|--------------|------------------|
| `brd-creator` | `brd/` | — |
| `corpus-analyst` | `corpus-analysis/` | `surrealdb/` |
| `researcher` | `research/` | `surrealdb/` |
| `outline-planner` | `outlining/` | `surrealdb/` |
| `writer` | `writing/` | `surrealdb/`, `outlining/`, `genres/*` |
| `editor` | `editing/` | `surrealdb/`, `writing/` |

### Skill Loading

Skills are loaded progressively based on task needs:

```
Writer starts task: "Write Chapter 3, Scene 2"
        │
        ▼
   Load writing/SKILL.md (~2k tokens)
   Task has dialogue
        │
        ▼
   Load writing/dialogue.md (~1k tokens)
   BRD specifies "thriller" genre
        │
        ▼
   Load genres/thriller/SKILL.md (~1k tokens)
   Need DB queries
        │
        ▼
   Run surrealdb/queries/graph.surql (output only)
        │
        ▼
   Write scene with full context, minimal tokens
```

---

## Task Flow

### Atomic Task Structure

Every writing task follows this read-write cycle:

```
┌─────────────────────────────────────────────────────────────────┐
│                        BEFORE WRITING                            │
├─────────────────────────────────────────────────────────────────┤
│  1. Semantic search: similar passages/themes                     │
│  2. Graph query: relevant characters, sources, locations         │
│  3. Timeline check: what's established before this point         │
│  4. Contradiction scan: any conflicting facts                    │
│  5. Consistency check: constraints from task metadata            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                      ┌───────────────┐
                      │     WRITE     │
                      │   (grounded)  │
                      └───────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        AFTER WRITING                             │
├─────────────────────────────────────────────────────────────────┤
│  1. Store content + embedding                                    │
│  2. Extract & create new entities                                │
│  3. Create relationships (RELATE statements)                     │
│  4. Update timeline sequence                                     │
│  5. Link to cited sources                                        │
│  6. Flag any new knowledge gaps                                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                      ┌───────────────┐
                      │    COMMIT     │
                      └───────────────┘
```

### Research ↔ Write Cycle

```
init → ingest → plan-research → research
                     ↑              │
                     │              ▼
                     │         plan-write → write → edit
                     │              │
                     └──── gaps ────┘
```

When writing discovers a gap:
1. Gap is flagged in database
2. Writing task is marked blocked
3. Next `/bookstrap-status` shows gap
4. User runs `/bookstrap-plan-research` to generate research task
5. User runs `/bookstrap-research` to fill gap
6. Writing task unblocks

---

## File Structure

```
bookstrap/
├── .claude/
│   └── settings.json
├── .claude-plugin/
│   └── plugin.json
├── docs/                          # Required reading for developers
│   ├── skills.md                  # Skill specification (read before building skills)
│   └── subagents.md               # Subagent specification (read before building agents)
├── agents/
│   ├── brd-creator.md
│   ├── corpus-analyst.md
│   ├── researcher.md
│   ├── outline-planner.md
│   ├── writer.md
│   └── editor.md
├── commands/
│   ├── init.md
│   ├── ingest.md
│   ├── plan-research.md
│   ├── research.md
│   ├── plan-write.md
│   ├── write.md
│   ├── edit.md
│   ├── status.md
│   └── query.md
├── skills/
│   ├── brd/
│   ├── corpus-analysis/
│   ├── research/
│   ├── outlining/
│   ├── writing/
│   ├── editing/
│   ├── surrealdb/
│   └── genres/
├── scripts/
│   ├── start-surreal.sh
│   ├── stop-surreal.sh
│   ├── init-schema.sh
│   ├── ingest-file.py
│   ├── generate-embedding.py
│   └── extract-entities.py
├── schema/
│   └── bookstrap.surql
├── templates/
│   ├── BRD.md
│   └── bookstrap.config.json
├── bookstrap.schema.json          # JSON Schema for config validation
├── docker-compose.yml             # SurrealDB container setup
├── PRD.md
└── README.md

# Per-book project structure (created by /bookstrap-init)
my-book/
├── bookstrap.config.json          # Book-specific configuration
├── BRD.md                         # Book Requirements Document
├── manuscript/                    # Written content (markdown files)
│   ├── chapter-01-the-beginning/
│   │   ├── section-01-opening.md
│   │   └── section-02-setup.md
│   └── chapter-02-rising-action/
├── research/                      # User-provided research materials
├── logs/                          # Execution logs
│   └── bookstrap.log
├── data/                          # SurrealDB data files
│   └── bookstrap.db
└── .env                           # API keys (gitignored)
```

---

## BRD Template

The Book Requirements Document captures everything needed before task generation:

```markdown
# Book Requirements Document

## Core
- **Working Title**:
- **Genre/Category**:
- **Target Word Count**:
- **Target Audience**:

## Thesis/Premise
- **One-Sentence Summary**:
- **Core Argument/Narrative Question**:
- **Reader Takeaway**:

## Structure
- **Format**: (chapters, parts, sections)
- **POV**: (first, third, omniscient)
- **Tense**: (past, present)
- **Timeline**: (linear, non-linear, multiple)

## Voice
- **Tone**: (academic, conversational, literary, journalistic)
- **Comparable Titles**: ("X meets Y")
- **Sample Passage**: (if available)

## Characters (Fiction) / Key Concepts (Non-Fiction)
| Name | Description | Relationships |
|------|-------------|---------------|
|      |             |               |

## Research Sources
### Primary Sources
-

### Secondary Sources
-

### URLs for Ingestion
-

## Constraints
### Must Include
-

### Must Avoid
-

### Sensitivity Considerations
-

## Milestones
- [ ] BRD Complete
- [ ] Initial Corpus Ingested
- [ ] Research Complete
- [ ] Outline Approved
- [ ] First Draft Complete
- [ ] Edit Pass Complete
- [ ] Final Draft
```

---

## Hybrid RAG Queries

### Semantic Search

```surql
-- Find similar content by theme
SELECT * FROM section
WHERE embedding <|5|> $query_vector
ORDER BY vector::similarity(embedding, $query_vector) DESC;
```

### Graph Traversal

```surql
-- Character's appearances and relationships
SELECT
  ->appears_in->section.content,
  ->knows->character.name
FROM character:anna;

-- Source support chain
SELECT
  <-supports<-source.title,
  <-supports<-source.reliability
FROM concept:wireless_protocols;
```

### Timeline Queries

```surql
-- Events before a point
SELECT * FROM event
WHERE sequence < $current_sequence
ORDER BY sequence DESC
LIMIT 10;

-- Chronological section order
SELECT * FROM section
WHERE chapter = $chapter
ORDER BY sequence;
```

### Combined Hybrid Query

```surql
-- Semantic + graph + timeline
SELECT * FROM section
WHERE embedding <|3|> $query_vector
AND ->appears_in->character:anna
AND sequence < 5
ORDER BY sequence;
```

---

## Installation

### Quick Start (Claude Code)

```bash
# Via Claude Code plugin marketplace
/plugin marketplace add mikkelkrogsholm/bookstrap
/plugin install bookstrap@mikkelkrogsholm-bookstrap
```

### Manual Installation

```bash
# Clone repository
git clone https://github.com/mikkelkrogsholm/bookstrap.git
cd bookstrap

# Start SurrealDB via Docker
docker-compose up -d

# Initialize schema
./scripts/init-schema.sh

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
```

### Docker Compose

```yaml
# docker-compose.yml
version: "3.8"
services:
  surrealdb:
    image: surrealdb/surrealdb:latest
    container_name: bookstrap-db
    ports:
      - "8000:8000"
    volumes:
      - ./data:/data
    command: start --user root --pass root file:/data/bookstrap.db
    restart: unless-stopped
```

### Requirements

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Docker | 20.0+ | SurrealDB container |
| Python | 3.10+ | Ingestion scripts, embeddings |
| Node.js | 18+ | (Optional) Hook scripts |

### API Keys Required

| Service | Purpose | Required |
|---------|---------|----------|
| Embedding provider | Gemini/OpenAI/local | Yes |
| Search provider | Tavily/Brave/Serper | For research |

### Framework Compatibility

Bookstrap works with any LLM agent framework:

| Framework | Status |
|-----------|--------|
| Claude Code | Fully supported |
| Gemini Code | Compatible |
| OpenAI Codex | Compatible |
| Aider | Compatible |
| Custom agents | Via API |

---

## Usage Example

```bash
# 1. Initialize with book concept
/bookstrap-init Write a historical thriller about a female SOE agent
in occupied France during WWII, targeting adult readers interested
in WWII history, aiming for 80,000 words

# 2. Answer BRD questions...

# 3. Ingest existing research
/bookstrap-ingest ./research/soe-documents/ ./research/lyon-archives/

# 4. Identify research gaps
/bookstrap-plan-research

# 5. Fill gaps autonomously
/bookstrap-research

# 6. Generate writing tasks
/bookstrap-plan-write

# 7. Write autonomously
/bookstrap-write

# 8. Edit pass
/bookstrap-edit

# 9. Check progress anytime
/bookstrap-status

# 10. Ask questions about the book
/bookstrap-query "What sources do we have for the wireless training?"
```

---

## Success Metrics

| Metric | Target |
|--------|--------|
| Source coverage | Every factual claim linked to source |
| Consistency | Zero timeline/character contradictions |
| Completion rate | All tasks complete without manual intervention |
| Gap resolution | All identified gaps researched before writing |
| Voice consistency | BRD voice maintained across all sections |

---

## Key Design Decisions

Documented decisions made during planning:

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **LLM provider** | Framework-provided | Bookstrap is framework-agnostic; user chooses Claude Code, Gemini, etc. |
| **Embedding provider** | Configurable | Support Gemini, OpenAI, Ollama, LM Studio via config |
| **Database** | SurrealDB (Docker) | Native vectors, graph, timeline in one DB |
| **DB per book** | One database per book | Clean isolation, easy to archive/delete |
| **Output storage** | DB + manuscript folder | DB for queries, files for reading/editing |
| **Chunking** | Semantic (LLM-based) | Better boundaries than fixed token windows |
| **Entity extraction** | LLM-based | Higher quality with context understanding |
| **Git commits** | After each task | Atomic, recoverable progress |
| **Autonomy** | Fully autonomous | No human checkpoints during execution |
| **Hooks** | Supported | Custom scripts at key lifecycle points |

---

## Future Enhancements

1. **Multi-author support** — Different voices for different sections
2. **Version control** — Track section revisions with diffs
3. **Export formats** — Generate EPUB, PDF, manuscript format
4. **Collaboration** — Multiple humans reviewing/approving tasks
5. **Fine-tuned models** — Author-specific voice models
6. **Fact-checking service** — External API for claim verification

---

## References

- [Harness Plugin](https://github.com/mikkelkrogsholm/harness) — Original orchestrator pattern
- [SurrealDB Documentation](https://surrealdb.com/docs) — Database with native vectors
- [Claude Code Plugins](https://docs.anthropic.com/claude-code/plugins) — Plugin architecture
