# Web App Architecture Plan

**Transform Flash Fiction Pipeline into a web application like storycraft.**

## Architecture

```
FlashFiction/
├── backend/              # FastAPI backend (wraps Python pipeline)
│   ├── api/             # API routes
│   ├── models/          # Request/response models
│   └── main.py          # FastAPI app
├── frontend/            # React frontend
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── App.jsx
│   │   └── api.js       # API client
│   └── package.json
├── src/                 # Existing Python pipeline (unchanged)
└── requirements.txt     # Updated with FastAPI
```

## Features

- **Text Input**: User enters freeform text (spark/idea)
- **Generate Story**: Click button → API calls pipeline → returns unique flash fiction
- **Display Story**: Show generated story with word count
- **Edit Story**: Markdown editor for editing generated story
- **Save Story**: Save to `/stories/` directory
- **Regenerate**: Generate new story from same input

## API Endpoints

- `POST /api/generate` - Generate flash fiction from text
- `GET /api/stories` - List saved stories
- `POST /api/stories/save` - Save a story
- `GET /api/stories/:id` - Get a story

## Tech Stack

- **Backend**: FastAPI (Python) - wraps existing pipeline
- **Frontend**: React + Vite
- **Styling**: CSS (similar to storycraft)

