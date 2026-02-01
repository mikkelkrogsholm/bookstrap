# Bookstrap Project Memory

This file serves as persistent memory for Claude Code when working on this Bookstrap project.

## Project Overview

**Bookstrap** is a research-grounded book writing system that uses SurrealDB as a knowledge graph to ground all writing in verified sources. It provides a complete workflow from research through writing to editing.

## Key Architecture Decisions

### Database-First Approach
- All content grounded in SurrealDB knowledge graph
- Entities (characters, locations, events, concepts) linked through relationships
- Semantic search via embeddings for context retrieval
- Timeline consistency enforced through sequence numbers

### Agent-Based Workflow
- **Researcher Agent**: Searches web, evaluates sources, ingests content, extracts entities
- **Writer Agent**: Writes one section at a time, grounded in database sources, flags knowledge gaps
- **Editor Agent**: Reviews for consistency, voice, citations, generates edit reports
- **Orchestrators**: Coordinate multi-step workflows (research-path, write-path, edit-path)

### No Web Access During Writing
- Writer agent has NO web access (prevented by `disallowedTools`)
- Forces database-grounded writing
- Knowledge gaps flagged for researcher agent to resolve
- Prevents hallucination and unsourced claims

## Project Structure

```
bookstrap/
├── .claude/
│   ├── agents/       # Agent definitions (researcher, writer, editor, etc.)
│   ├── skills/       # Bookstrap commands and supporting skills
│   │   ├── bookstrap-*/  # User-invocable commands (/bookstrap-init, etc.)
│   │   ├── brd/          # BRD creation skill
│   │   ├── character-arc/
│   │   ├── corpus-analysis/
│   │   ├── editing/
│   │   ├── fact-check/
│   │   ├── genres/       # Genre-specific skills
│   │   ├── outlining/
│   │   ├── pacing-analysis/
│   │   ├── research/
│   │   ├── surrealdb/
│   │   └── writing/
│   └── settings.json
├── scripts/          # Python utilities and tools
├── schema/           # SurrealDB schema definitions
├── migrations/       # Database migration files
├── templates/        # BRD and outline templates
├── manuscript/       # Written sections (output)
├── data/             # SurrealDB data directory
└── logs/             # Edit reports and progress tracking
```

## Core Workflows

### 1. Initialization
```
/bookstrap-init → Creates BRD.md → Starts SurrealDB → Initializes schema
```

### 2. Research Workflow
```
/bookstrap-ingest → Ingests sources
/bookstrap-plan-research → Generates research tasks
/bookstrap-research-path → Executes research tasks sequentially
```

### 3. Writing Workflow
```
/bookstrap-plan-write → Creates section structure and generates write tasks
/bookstrap-write-path → Writes sections sequentially (flags gaps)
```

### 4. Editing Workflow
```
/bookstrap-edit-path → Reviews sections for consistency
→ Generates edit report with actionable feedback
```

## Important Constraints

### Writer Agent Constraints
- ONE section per invocation
- NO web access
- MUST flag gaps instead of inventing
- MUST ground all claims in database sources
- MUST run pre-write consistency checks
- MUST commit after each section

### Researcher Agent Constraints
- ONE research task per invocation
- MUST evaluate source reliability before ingesting
- MUST extract entities and create relationships
- MUST resolve knowledge gaps
- MUST commit after each source

### Editor Agent Constraints
- Provides feedback, doesn't auto-rewrite
- Runs comprehensive consistency checks
- Generates actionable edit reports
- Preserves author voice

## Key Files to Remember

### Configuration
- `bookstrap.config.json`: Project settings (embedding provider, search provider, etc.)
- `.env`: API keys and credentials
- `BRD.md`: Book Requirements Document (source of truth for voice, structure, genre)

### Core Scripts
- `writer_methods.py`: Pre-write checks, entity extraction, gap flagging, citation tracking
- `researcher_methods.py`: Source ingestion workflow, gap resolution verification
- `editor_methods.py`: Timeline checks, voice checks, citation verification, edit reports
- `search_providers.py`: Unified interface for Tavily, Brave, Serper search APIs
- `recommendation_engine.py`: Suggests next steps based on project state

### Database Schema
- Core tables: `section`, `character`, `location`, `event`, `concept`, `source`, `chunk`
- Edge tables: `knows`, `precedes`, `supports`, `cites`, `appears_in`, `located_in`
- Tracking tables: `task`, `knowledge_gap`, `migration`

## Common Patterns

### Task-Based Execution
All workflows use tasks stored in database:
```sql
SELECT * FROM task WHERE type = 'write' AND status = 'pending' ORDER BY sequence;
```

Tasks have lifecycle: `pending` → `in_progress` → `completed` or `blocked`

### Knowledge Gap Handling
When writer encounters missing knowledge:
1. Create `knowledge_gap` record
2. Mark task as `blocked`
3. Report to user
4. User runs `/bookstrap-plan-research` to generate research tasks
5. User runs `/bookstrap-research-path` to resolve
6. Writer task unblocked, can proceed

### Citation Tracking
Sections linked to sources via `cites` edge:
```sql
RELATE section:[id]->cites->source:[source-id];
```

Editor verifies citation coverage (minimum 2 citations per 1000 words)

## Development Guidelines

### When Adding Features
1. Update relevant agent markdown file in `.claude/agents/`
2. Create Python utility in `scripts/` if needed
3. Add skill in `.claude/skills/bookstrap-<name>/SKILL.md` if user-facing
4. Update `bookstrap.schema.json` if config changes
5. Create migration if schema changes
6. Update this CLAUDE.md file

### When Debugging
1. Check `claude-progress.txt` for recent changes
2. Check database state with `/bookstrap-status`
3. Run consistency queries manually
4. Check logs in `logs/` directory
5. Verify configuration in `bookstrap.config.json`

## Testing Approach

- Integration tests for workflows (init, ingest, write)
- Unit tests for critical utilities (embedding, entity extraction)
- Manual testing with real book projects
- Test fixtures in `tests/fixtures/`

## Current State (Last Updated: 2026-02-01)

- ✅ Core schema implemented
- ✅ Agent framework complete
- ✅ Basic workflows operational
- ✅ Enhanced methods for all agents
- ✅ Orchestrator commands created
- ✅ Search provider abstraction
- ✅ Visualization exports
- ✅ Migration system
- ✅ Project export/archive
- 🚧 Genre-specific skills (in progress)
- 🚧 Advanced testing suite (planned)

## Known Issues / TODOs

- Genre skills incomplete (only fiction/nonfiction outlines exist)
- Test coverage limited
- Cloud upload for archives not implemented
- Embedding generation needs better error handling
- Source reliability evaluation could be more sophisticated

## Best Practices Learned

1. **Always commit after completing a section** - Makes progress recoverable
2. **Run consistency checks BEFORE writing** - Prevents timeline violations
3. **Flag gaps early** - Better than writing with insufficient knowledge
4. **Use semantic search heavily** - Finds relevant context beyond exact matches
5. **Verify sources before ingesting** - Prevents low-quality content in corpus
6. **Generate detailed edit reports** - Provides actionable feedback

## Resources

- SurrealDB Docs: https://surrealdb.com/docs
- Vector search: `WHERE embedding <|K|> $vector`
- Graph traversal: `->relationship->table.field`
- Time functions: `time::now()`

## Questions to Ask User

If unclear about project state:
- "Has the BRD been created yet?"
- "Do you want me to run the full workflow or just one step?"
- "Should I flag this gap or continue writing?"
- "What reliability threshold for sources? (high/medium/low)"

## Emergency Recovery

If database corrupted:
```bash
./scripts/restore-db.sh backups/latest-backup.surql
```

If git issues:
```bash
git reset --hard HEAD
./scripts/backup-db.sh manual-backup.surql
```

---

**Remember**: This is a research-grounded writing system. Every claim must trace back to a source in the database. No hallucination, no unsourced writing.
