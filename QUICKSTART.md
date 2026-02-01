# Quickstart

Get a research-grounded book project running in 5 minutes.

## Prerequisites

- [Claude Code](https://claude.ai/download) installed
- Docker running
- API keys for Gemini and Tavily (or alternatives)

## 1. Clone and Enter

```bash
git clone https://github.com/mikkelkrogsholm/bookstrap.git my-book
cd my-book
rm -rf .git && git init  # Start fresh history
```

## 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your API keys:

```
GEMINI_API_KEY=your-gemini-key
TAVILY_API_KEY=your-tavily-key
SURREALDB_PASSWORD=root
```

## 3. Start Database

```bash
docker-compose up -d
```

Verify it's running:

```bash
curl http://localhost:2665/health
```

## 4. Open in Claude Code

```bash
claude .
```

## 5. Initialize Your Book

In Claude Code, run:

```
/bookstrap-init
```

Answer the questions about your book (genre, audience, premise, etc.). This creates:
- `BRD.md` - Your Book Requirements Document
- `bookstrap.config.json` - Project configuration
- Database schema initialized

## 6. Start Writing

The typical workflow:

```
/bookstrap-ingest ./research/        # Load your research materials
/bookstrap-plan-research             # Identify knowledge gaps
/bookstrap-research                  # Fill gaps with web research
/bookstrap-plan-write                # Generate chapter outline
/bookstrap-write                     # Write sections (grounded in sources)
/bookstrap-edit                      # Review for consistency
/bookstrap-status                    # Check progress anytime
```

## Command Reference

| Command | What it does |
|---------|--------------|
| `/bookstrap-init` | Create BRD and initialize project |
| `/bookstrap-ingest` | Load PDFs, markdown, URLs into database |
| `/bookstrap-plan-research` | Analyze gaps, generate research tasks |
| `/bookstrap-research` | Execute research tasks |
| `/bookstrap-plan-write` | Create chapter/section outline |
| `/bookstrap-write` | Write one section (database-grounded) |
| `/bookstrap-edit` | Review section for consistency |
| `/bookstrap-status` | Show progress dashboard |
| `/bookstrap-query` | Ask questions about your corpus |

## Key Concepts

**Research-first**: Every claim traces back to a source. The writer agent has no web access - it can only use what's in the database.

**Knowledge gaps**: When writing discovers missing information, it flags a gap instead of making things up. Run `/bookstrap-research` to fill gaps.

**Atomic tasks**: Each command does one thing. Progress is committed after each step.

## Troubleshooting

**Database won't start**
```bash
docker logs bookstrap-db
```

**Port already in use**
```bash
docker ps -a  # Find conflicting container
docker stop <container-id>
```

**Reset everything**
```bash
docker-compose down
rm -rf data/*
docker-compose up -d
```

## Next Steps

- Read `BRD.md` after init to refine your book's direction
- Check `README.md` for full documentation
- See `docs/PRD.md` for architecture details
