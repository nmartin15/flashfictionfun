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
