# Flash Fiction

**Web app that transforms any text into unique flash fiction. Every word earns its spot. 300–1000 words.**

## Docs

| Doc | Purpose |
|-----|---------|
| [CODING_STANDARDS.md](CODING_STANDARDS.md) | Coding standards, DRY, text utils |
| [STYLE_PROCESSING.md](STYLE_PROCESSING.md) | Style processors and form rules |
| [`.env.example`](.env.example) | Environment variable reference |

Completed planning docs and review artifacts live under local `_archive/` (gitignored).

## What It Does

Enter any text (an image description, a line, a concept) → get a complete, polished flash fiction story (OpenRouter draft when configured, else rule-based).

Generated stories are **auto-saved** locally under `stories/YYYY-MM-DD/` with YAML metadata (spark, style, word count). That folder is gitignored — your writing stays on your machine.

## Quick Start

**This is a browser app**, not a command-line tool. The terminal only starts the servers.

### Easiest: one script

```bash
./start.sh
```

Then open **http://localhost:5173** — type a spark, pick a style, generate.

Requires **Python 3.10+** (3.11 recommended) and Node 18+ the first time (the script installs deps if needed).

### Manual (two terminals)

```bash
# Terminal 1 — API
source .venv/bin/activate
cd backend && uvicorn main:app --reload --port 8000

# Terminal 2 — UI
cd frontend && npm run dev
```

Optional NLP (better voice / word-choice):

```bash
pip install -e ".[nlp]"
python -m spacy download en_core_web_sm
```

For a non-proxied API base URL, set `VITE_API_BASE` (see `.env.example`).

### Environment

Copy `.env.example` and export as needed:

- `STORIES_DIR` — where saved `.md` stories are stored (default `stories/`)
- `CORS_ORIGINS` — `*` for local; set explicit origins in production
- `RATE_LIMIT_*` — in-memory limiter for single-process demos
- `SENTRY_DSN` / `ENVIRONMENT` — optional error tracking

**Production note:** rate limiting is in-memory (per process). For multi-instance deploys, use a shared store such as Redis.

## Architecture

```
FlashFiction/
├── backend/     # FastAPI (main, models, storage, rate_limit, styles)
├── frontend/    # React + Vite + TypeScript UI
├── src/         # Flash fiction pipeline package
└── tests/       # unittest suite
```

## API

- `POST /api/generate` — generate flash fiction
- `POST /api/stories/save` — save a story
- `GET /api/stories` — list saved stories
- `GET /api/stories/{filename}` — get a story
- `DELETE /api/stories/{filename}` — delete a story
- `GET /api/styles` — list styles
- `GET /api/health` — health check

Interactive docs: `http://localhost:8000/docs`

## Testing

### Python

```bash
source .venv/bin/activate
coverage run -m unittest discover -s tests
coverage report
```

CI runs the same suite on push/PR (see `.github/workflows/ci.yml`). Coverage fail-under is 60% for `src/` + `backend/`.

### Frontend

```bash
cd frontend
npm test
npm run build
```

## How It Works

1. **Spark** — analyzes your text input  
2. **Micro-outline** — conflict-first structure  
3. **Draft** — OpenRouter prose when configured, else rule-based expansion  
4. **Compress** — enforces word limit  
5. **Polish** — light voice/style pass  

Result: a complete, unique flash fiction story.

## OpenRouter (optional, recommended for quality)

Drafting can use **OpenRouter** when a key is set. Compress/polish stay local. Without a key, the rule-based draft still works.

1. Put your key in a root `.env` file:

```bash
cp .env.example .env
# edit .env:
OPENROUTER_API_KEY=sk-or-v1-...
# optional:
# OPENROUTER_MODEL=openai/gpt-4o-mini
```

2. Restart the API (`./start.sh` or uvicorn).

3. In the UI, enable **Enhance with AI (OpenRouter)** (shown only when the key is detected).

Default model is `openai/gpt-4o-mini` (cheap + solid). Change `OPENROUTER_MODEL` to any OpenRouter model id.
