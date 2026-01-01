# Flash Fiction Generator

**Web app that transforms any text input into unique flash fiction. Every word earns its spot. ≤1000 words.**

> 📋 **Coding Standards**: See [CODING_STANDARDS.md](CODING_STANDARDS.md) for DRY principles, best practices, and code organization guidelines.

## What It Does

Enter any text (an image description, a line, a concept) → Get a complete, polished flash fiction story.

**Unlike storycraft** (multi-file story structure), this generates **one complete story** in seconds.

## Features

- **Text Input** → Any freeform text becomes a spark
- **Unique Generation** → Every run creates a different story
- **Word Count Enforcement** → Always ≤1000 words
- **Creative Enhancements** → Literary devices, themes, voice
- **Save Stories** → Save generated stories to `/stories/`

## Quick Start

### Backend (FastAPI)

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

#### Environment Variables

- `SENTRY_DSN` (optional): Sentry DSN for error tracking in production. If not set, Sentry is disabled.
  - Get your DSN from [sentry.io](https://sentry.io) after creating a project
  - Example: `export SENTRY_DSN="https://your-dsn@sentry.io/project-id"`
  - When configured, exceptions are automatically captured with full stack traces
- `ENVIRONMENT` (optional): Environment name (e.g., "production", "staging", "development"). Defaults to "production" when Sentry is enabled.

#### Optional: NLP Library for Enhanced Voice Conversion

For improved voice conversion accuracy (context-aware pronoun resolution), install spaCy:

```bash
# Install spaCy
pip install spacy

# Download English language model
python -m spacy download en_core_web_sm
```

**Note:** The application works without spaCy - it automatically falls back to regex-based conversion. However, NLP provides more accurate pronoun resolution, especially for ambiguous cases like "her" (possessive vs object pronoun).

### Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`

## Architecture

```
FlashFiction/
├── backend/          # FastAPI wraps Python pipeline
│   └── main.py      # API endpoints
├── frontend/         # React UI
│   └── src/App.jsx  # Simple input → generate → display
└── src/              # Python pipeline (unchanged)
```

## API

- `POST /api/generate` - Generate flash fiction from text
- `POST /api/stories/save` - Save a story
- `GET /api/stories` - List saved stories

## How It Works

1. **Spark Capture** - Analyzes your text input
2. **Micro-Outline** - Creates conflict-first structure
3. **Draft** - Generates compressed prose
4. **Compress** - Enforces word limit (smart compression)
5. **Polish** - Adds literary devices, themes, voice

Result: A complete, unique flash fiction story.

## Testing

### Unit Tests

Run all unit tests:
```bash
python3 -m unittest discover tests
```

Run specific test suites:
```bash
# Integration tests (full pipeline)
python3 -m unittest tests.test_integration -v

# Compression tests (including error scenarios)
python3 -m unittest tests.test_compression -v

# Backend API tests
python3 -m unittest tests.test_backend_api -v
```

### Performance Benchmarks

Run benchmark tests to measure performance of optimized functions:
```bash
python3 -m unittest tests.test_benchmarks -v
```

Benchmarks test key functions across different input sizes:
- **Text utilities**: `split_sentences`, `join_sentences`, `clean_whitespace`, `insert_sentence`, `modify_sentence`
- **Compression**: `smart_compress`, `remove_redundancy`, `compress_sentences`, `preserve_key_moments`, `count_words`
- **Word choice**: `optimize_word_choice`, `remove_fillers`, `strengthen_verbs`
- **Optimizations**: `parse_line_for_tone`, `create_resonance` (validates recent optimizations)
- **End-to-end**: Full compression pipeline and text processing chains

Results show timing in nanoseconds (ns), microseconds (μs), milliseconds (ms), or seconds (s) per function call.

### Test Coverage

The test suite includes:
- **Unit tests**: Individual function testing with edge cases
- **Integration tests**: Full pipeline end-to-end testing
- **Error scenario tests**: Handling of empty strings, invalid inputs, unicode, special characters
- **Performance benchmarks**: Validation of optimization improvements
- **API tests**: Backend endpoint testing with security validation
