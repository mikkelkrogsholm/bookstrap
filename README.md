# Bookstrap

**Research-grounded autonomous book writing with Claude Code**

Bookstrap is a Claude Code project template that orchestrates long-form writing projects through discrete, database-backed tasks. Every claim is traceable to sources, every entity tracked, and every timeline verified.

## Core Principles

1. **Research-first writing** — Every claim traceable to sources
2. **Separation of concerns** — Research mode fills the database, write mode drains it
3. **Atomic tasks** — Each task reads from and writes to the database
4. **Consistency enforcement** — Graph and timeline prevent contradictions
5. **Autonomous execution** — Runs through tasks without human intervention

## Installation

### Prerequisites

- [Claude Code](https://claude.com/claude-code)
- Docker (for SurrealDB)
- Python 3.8+ (for utility scripts)

### Clone and Use

```bash
# Clone repository as your book project
git clone https://github.com/mikkelkrogsholm/bookstrap.git my-book-project
cd my-book-project

# Remove git history and start fresh
rm -rf .git
git init

# Configure environment
cp .env.example .env
# Edit .env with your API keys:
# GEMINI_API_KEY=your-key-here
# TAVILY_API_KEY=your-key-here (or BRAVE_API_KEY, SERPER_API_KEY)
# SURREALDB_PASSWORD=root

# Start SurrealDB
docker-compose up -d

# Open in Claude Code
claude .
```

Claude Code will automatically discover the skills in `.claude/skills/` and agents in `.claude/agents/`.

## Quick Start

### 1. Initialize Project

```bash
# In your book project directory
/bookstrap-init

# This creates:
# - bookstrap.config.json (project configuration)
# - BRD.md (Book Requirements Document template)
```

### 2. Ingest Sources

```bash
# Ingest research materials
/bookstrap-ingest path/to/source.pdf
/bookstrap-ingest https://example.com/article
/bookstrap-ingest notes.md
```

### 3. Plan Research

```bash
# Analyze BRD and generate research tasks
/bookstrap-plan-research
```

### 4. Execute Research

```bash
# Research identified gaps
/bookstrap-research
```

### 5. Plan Writing

```bash
# Generate chapter outline from research
/bookstrap-plan-write
```

### 6. Write Chapters

```bash
# Write based on outline and research
/bookstrap-write
```

### 7. Edit Content

```bash
# Check consistency and improve quality
/bookstrap-edit
```

### 8. Check Status

```bash
# View project progress
/bookstrap-status
```

## Configuration

Edit `bookstrap.config.json` to customize:

```json
{
  "embeddings": {
    "provider": "gemini",
    "model": "text-embedding-004",
    "dimensions": 768
  },
  "extraction": {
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
    "database": "my_book"
  },
  "research": {
    "provider": "tavily",
    "max_sources_per_task": 5
  },
  "output": {
    "manuscript_dir": "./manuscript",
    "file_format": "markdown"
  }
}
```

See `bookstrap.schema.json` for all configuration options.

## Commands Reference

| Command | Description |
|---------|-------------|
| `/bookstrap-init` | Initialize new book project with config and BRD template |
| `/bookstrap-ingest` | Ingest sources (files, URLs, PDFs) into database |
| `/bookstrap-plan-research` | Analyze BRD and generate research task list |
| `/bookstrap-research` | Execute a single research task |
| `/bookstrap-research-path` | Execute all research tasks sequentially |
| `/bookstrap-plan-write` | Generate chapter outline from research database |
| `/bookstrap-write` | Write a single section using research |
| `/bookstrap-write-path` | Write all sections sequentially |
| `/bookstrap-edit` | Edit a single section for consistency |
| `/bookstrap-edit-path` | Edit all sections sequentially |
| `/bookstrap-status` | View progress, statistics, and knowledge graph |
| `/bookstrap-query` | Query database with natural language or SurrealQL |
| `/bookstrap-export-project` | Export project to portable formats |
| `/bookstrap-archive-project` | Create backup archive of entire project |

## Architecture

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

### Database Schema

- **content**: Chapters, sections, paragraphs with embeddings
- **source**: Research materials with vector search
- **entity**: Characters, locations, concepts with properties
- **timeline_event**: Chronological events with dates
- **research_task**: Knowledge gaps and research assignments
- **edges**: Relationships between entities (APPEARS_IN, MENTIONS, CITES, etc.)

## Success Metrics

A successful Bookstrap project produces:

- **Consistency**: Zero timeline contradictions, verified entity properties
- **Grounding**: Every factual claim linked to source
- **Completeness**: All research tasks resolved before writing
- **Quality**: Voice-consistent prose, proper citations
- **Traceability**: Full audit trail from research to final manuscript

## Python Utilities

Bookstrap includes Python scripts for advanced operations:

```bash
# Ingest documents with embeddings
python scripts/ingest-file.py source.pdf

# Generate embeddings (Gemini/OpenAI/Ollama/LM Studio)
python scripts/generate-embedding.py "text to embed"

# Extract entities with LLM
python scripts/extract-entities.py chapter.md

# SurrealDB operations
python scripts/surreal_client.py

# Load and validate config
python scripts/config_loader.py
```

See `requirements.txt` for Python dependencies.

## Project Structure

```
my-book-project/
├── .claude/
│   ├── agents/           # Agent definitions (researcher, writer, editor, etc.)
│   ├── skills/           # Bookstrap skills and commands
│   │   ├── bookstrap-*/  # User-invocable commands (/bookstrap-init, etc.)
│   │   ├── genres/       # Genre-specific writing skills
│   │   └── .../          # Supporting skills (research, writing, editing, etc.)
│   └── settings.json     # Claude Code project settings
├── scripts/              # Python utilities and tools
├── schema/               # SurrealDB schema definitions
├── migrations/           # Database migration files
├── templates/            # BRD and outline templates
├── manuscript/           # Written sections (output)
├── data/                 # SurrealDB data directory
├── logs/                 # Edit reports and progress tracking
├── CLAUDE.md             # Project context for Claude Code
├── BRD.md                # Book Requirements Document (created on init)
├── bookstrap.config.json # Project configuration
└── docker-compose.yml    # SurrealDB container config
```

## Contributing

See [PRD.md](PRD.md) for architecture details and [docs/](docs/) for developer guides:

- [docs/subagents.md](docs/subagents.md) — Agent configuration
- [docs/skills.md](docs/skills.md) — Skill development

## License

MIT License - See [LICENSE](LICENSE) file
