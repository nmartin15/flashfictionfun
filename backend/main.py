"""
FastAPI backend for Flash Fiction web app.
Wraps the Python pipeline to provide REST API.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
import os
from pathlib import Path

import sys
from pathlib import Path

# Add parent directory to path to import src
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pipeline import FlashFictionPipeline
from src.voice import Tone, NarrativeVoice
from styles import get_style, list_styles, list_styles_grouped

app = FastAPI(title="Flash Fiction Generator")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure stories directory exists
STORIES_DIR = Path("stories")
STORIES_DIR.mkdir(exist_ok=True)


class GenerateRequest(BaseModel):
    """Request model for story generation."""
    text: str
    style: Optional[str] = "default"
    max_words: Optional[int] = 1000


class StoryResponse(BaseModel):
    """Response model for generated story."""
    story: str
    word_count: int
    spark: str


class SaveRequest(BaseModel):
    """Request model for saving story."""
    story: str
    filename: Optional[str] = None


@app.get("/api/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/api/styles")
def get_styles():
    """Get all available flash fiction styles grouped by category."""
    return list_styles_grouped()


@app.post("/api/generate", response_model=StoryResponse)
def generate_story(request: GenerateRequest):
    """Generate unique flash fiction from text input. Every word earns its spot."""
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text input is required")
    
    # Get style configuration
    style = get_style(request.style or "default")
    
    # Use style's target words if processor exists, otherwise use request or default
    target_words = style.get_target_words() if hasattr(style, 'get_target_words') else (request.max_words or 1000)
    
    pipeline = FlashFictionPipeline(
        max_words=target_words,
        tone=style.tone,
        voice=style.voice,
        pacing=style.pacing,
        enable_literary_devices=True,
        enable_themes=True,
        style_processor=style.processor if hasattr(style, 'processor') else None,
    )
    
    try:
        story = pipeline.run(
            request.text,
            include_sensory=style.include_sensory,
            include_metaphor=style.include_metaphor,
            include_ambiguity=style.include_ambiguity,
            include_symbolism=style.include_symbolism,
        )
        
        word_count = len(story.split())
        
        return StoryResponse(
            story=story,
            word_count=word_count,
            spark=request.text,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


@app.get("/api/stories")
def list_stories():
    """List all saved stories."""
    stories = []
    for file in STORIES_DIR.glob("*.md"):
        stories.append({
            "filename": file.name,
            "path": str(file),
        })
    return {"stories": stories}


@app.post("/api/stories/save")
def save_story(request: SaveRequest):
    """Save a story to file."""
    if not request.story.strip():
        raise HTTPException(status_code=400, detail="Story content is required")
    
    filename = request.filename or f"story_{len(list(STORIES_DIR.glob('*.md')))}.md"
    if not filename.endswith(".md"):
        filename += ".md"
    
    filepath = STORIES_DIR / filename
    filepath.write_text(request.story, encoding="utf-8")
    
    return {"message": "Story saved", "filename": filename, "path": str(filepath)}


@app.get("/api/stories/{filename}")
def get_story(filename: str):
    """Get a saved story."""
    filepath = STORIES_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Story not found")
    
    return {"story": filepath.read_text(encoding="utf-8"), "filename": filename}


# Serve frontend in production
if os.path.exists("frontend/dist"):
    app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="static")

