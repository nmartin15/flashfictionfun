"""
FastAPI backend for Flash Fiction web app.
Wraps the Python pipeline to provide REST API.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Optional, List
import os
from pathlib import Path

import logging
import re

# Initialize Sentry error tracking (before other imports)
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.logging import LoggingIntegration

# Configure Sentry if DSN is provided via environment variable
SENTRY_DSN = os.getenv("SENTRY_DSN")
if SENTRY_DSN:
    sentry_sdk.init(
        dsn=SENTRY_DSN,
        integrations=[
            FastApiIntegration(),
            LoggingIntegration(level=logging.ERROR, event_level=logging.ERROR),
        ],
        traces_sample_rate=0.1,  # Capture 10% of transactions for performance monitoring
        environment=os.getenv("ENVIRONMENT", "production"),
    )

from utils import add_project_root_to_path

add_project_root_to_path()

from src.pipeline import FlashFictionPipeline
from src.voice import Tone, NarrativeVoice
from styles import get_style, list_styles, list_styles_grouped

# Configure logging
logging.basicConfig(level=logging.ERROR)

app = FastAPI(
    title="Flash Fiction Generator API",
    description="Transform any text into polished flash fiction. Every word earns its spot through compression, conflict scaffolding, and literary refinement.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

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
    
    class Config:
        schema_extra = {
            "example": {
                "text": "A woman finds an old letter in her grandmother's attic that changes everything she thought she knew about her family.",
                "style": "horror",
                "max_words": 500
            }
        }
    
    text: str = Field(
        ...,
        description="Source text or prompt to transform into flash fiction. Every word in the output will earn its spot.",
        example="A woman finds an old letter in her grandmother's attic that changes everything she thought she knew about her family."
    )
    style: Optional[str] = Field(
        "default",
        description="Flash fiction style identifier. Available styles include: 'default', 'drabble', 'horror', 'romance', 'speculative', 'twitterature', 'prose-poem', 'minimalist', 'maximalist', and many more. Use '/api/styles' to see all available styles.",
        example="horror"
    )
    max_words: Optional[int] = Field(
        1000,
        description="Maximum word count for the generated story. Some styles (like 'drabble') override this with their own target word count.",
        example=500,
        ge=50,
        le=5000
    )


class StoryResponse(BaseModel):
    """Response model for generated story."""
    
    class Config:
        schema_extra = {
            "example": {
                "story": "The letter crinkled in her hands, yellowed with age. Each word revealed a truth she'd never imagined. Her grandmother's secret, hidden for decades, now lay exposed in faded ink.",
                "word_count": 47,
                "spark": "A woman finds an old letter in her grandmother's attic that changes everything she thought she knew about her family."
            }
        }
    
    story: str = Field(
        ...,
        description="The generated flash fiction story. Every word has earned its spot through the compression and refinement process.",
        example="The letter crinkled in her hands, yellowed with age. Each word revealed a truth she'd never imagined. Her grandmother's secret, hidden for decades, now lay exposed in faded ink."
    )
    word_count: int = Field(
        ...,
        description="Actual word count of the generated story. May differ from max_words if the style has its own target (e.g., drabble is exactly 100 words).",
        example=47,
        ge=0
    )
    spark: str = Field(
        ...,
        description="The original input text that served as the creative spark for the story generation.",
        example="A woman finds an old letter in her grandmother's attic that changes everything she thought she knew about her family."
    )


class SaveRequest(BaseModel):
    """Request model for saving story."""
    
    class Config:
        schema_extra = {
            "example": {
                "story": "The letter crinkled in her hands, yellowed with age. Each word revealed a truth she'd never imagined.",
                "filename": "grandmothers_letter"
            }
        }
    
    story: str = Field(
        ...,
        description="The complete story text to save to a file. Must not be empty.",
        example="The letter crinkled in her hands, yellowed with age. Each word revealed a truth she'd never imagined."
    )
    filename: Optional[str] = Field(
        None,
        description="Optional filename for the saved story. If not provided, a default name will be generated. Must be a valid filename (alphanumeric, dots, dashes, underscores only). Extension will be added if missing.",
        example="grandmothers_letter"
    )


class SaveResponse(BaseModel):
    """Response model for story save operation."""
    
    class Config:
        schema_extra = {
            "example": {
                "message": "Story saved",
                "filename": "grandmothers_letter.md",
                "path": "stories/grandmothers_letter.md"
            }
        }
    
    message: str = Field(
        ...,
        description="Success message confirming the story was saved.",
        example="Story saved"
    )
    filename: str = Field(
        ...,
        description="The filename used to save the story (with .md extension).",
        example="grandmothers_letter.md"
    )
    path: str = Field(
        ...,
        description="Full path to the saved story file.",
        example="stories/grandmothers_letter.md"
    )


class StoryListItem(BaseModel):
    """Model for individual story in the stories list."""
    
    filename: str = Field(
        ...,
        description="Name of the story file.",
        example="grandmothers_letter.md"
    )
    path: str = Field(
        ...,
        description="Full path to the story file.",
        example="stories/grandmothers_letter.md"
    )


class StoriesListResponse(BaseModel):
    """Response model for listing all saved stories."""
    
    class Config:
        schema_extra = {
            "example": {
                "stories": [
                    {
                        "filename": "grandmothers_letter.md",
                        "path": "stories/grandmothers_letter.md"
                    },
                    {
                        "filename": "story_1.md",
                        "path": "stories/story_1.md"
                    }
                ]
            }
        }
    
    stories: List[StoryListItem] = Field(
        ...,
        description="List of all saved story files with their metadata."
    )


class StoryContentResponse(BaseModel):
    """Response model for retrieving a saved story's content."""
    
    class Config:
        schema_extra = {
            "example": {
                "story": "The letter crinkled in her hands, yellowed with age. Each word revealed a truth she'd never imagined.",
                "filename": "grandmothers_letter.md"
            }
        }
    
    story: str = Field(
        ...,
        description="The complete story text content.",
        example="The letter crinkled in her hands, yellowed with age. Each word revealed a truth she'd never imagined."
    )
    filename: str = Field(
        ...,
        description="Name of the story file.",
        example="grandmothers_letter.md"
    )


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""
    
    class Config:
        schema_extra = {
            "example": {
                "status": "ok"
            }
        }
    
    status: str = Field(
        ...,
        description="Health status indicator. Returns 'ok' when the API is operational.",
        example="ok"
    )


@app.get("/api/health", response_model=HealthResponse, tags=["System"])
def health_check():
    """
    Health check endpoint.
    
    Use this endpoint to verify the API is operational. Returns a simple status indicator.
    Useful for monitoring, load balancers, and deployment health checks.
    
    Returns:
        HealthResponse: Status indicator confirming the API is operational.
    """
    return {"status": "ok"}


@app.get("/api/styles", tags=["Styles"])
def get_styles():
    """
    Get all available flash fiction styles grouped by category.
    
    Returns styles organized into three categories:
    - **Form Styles**: Structural formats (drabble, twitterature, prose-poem, etc.)
    - **Genre Styles**: Genre-specific approaches (horror, romance, speculative, etc.)
    - **Stylistic Approaches**: Narrative techniques (minimalist, twist-ending, etc.)
    
    Each style includes configuration for tone, voice, pacing, and literary device preferences.
    Use the style identifier (e.g., "horror", "drabble") in the `/api/generate` endpoint.
    
    Returns:
        dict: Styles grouped by category, each containing name, description, tone, voice, and other configuration.
        
    Example Response:
        ```json
        {
          "Form Styles": {
            "drabble": {
              "name": "Drabble",
              "description": "Exactly 100 words",
              "tone": "varied",
              "voice": "third_person"
            }
          },
          "Genre Styles": {
            "horror": {
              "name": "Horror",
              "description": "Dark, suspenseful",
              "tone": "dark",
              "voice": "third_person"
            }
          }
        }
        ```
    """
    return list_styles_grouped()


@app.post("/api/generate", response_model=StoryResponse, tags=["Generation"])
def generate_story(request: GenerateRequest):
    """
    Generate unique flash fiction from text input.
    
    Transforms input text into compressed, polished flash fiction using the specified style.
    The pipeline applies compression, conflict scaffolding, literary devices, and refinement
    to ensure every word earns its spot.
    
    Args:
        request: Generation request containing text, style, and max_words.
        
    Returns:
        StoryResponse: Generated story with word count and original spark text.
        
    Raises:
        HTTPException: 400 if text input is empty, 500 if generation fails.
    """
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
        logging.exception("Story generation failed")
        # Capture exception in Sentry if configured
        if SENTRY_DSN:
            sentry_sdk.capture_exception(e)
        raise HTTPException(status_code=500, detail="Generation failed: An unexpected error occurred.")


@app.get("/api/stories", response_model=StoriesListResponse, tags=["Stories"])
def list_stories():
    """
    List all saved stories.
    
    Returns metadata for all markdown story files in the stories directory.
    Use the filename from the response to retrieve individual stories via `/api/stories/{filename}`.
    
    Returns:
        StoriesListResponse: Dictionary with 'stories' key containing list of story metadata
              (filename and path for each saved story).
              
    Example Response:
        ```json
        {
          "stories": [
            {
              "filename": "grandmothers_letter.md",
              "path": "stories/grandmothers_letter.md"
            },
            {
              "filename": "story_1.md",
              "path": "stories/story_1.md"
            }
          ]
        }
        ```
    """
    stories = []
    for file in STORIES_DIR.glob("*.md"):
        stories.append({
            "filename": file.name,
            "path": str(file),
        })
    return {"stories": stories}


@app.post("/api/stories/save", response_model=SaveResponse, tags=["Stories"])
def save_story(request: SaveRequest):
    """
    Save a story to file.
    
    Persists the story text to a markdown file in the stories directory.
    Filename is sanitized to prevent path traversal attacks.
    
    Args:
        request: Save request containing story text and optional filename.
        
    Returns:
        dict: Confirmation message with saved filename and path.
        
    Raises:
        HTTPException: 400 if story content is empty.
    """
    if not request.story.strip():
        raise HTTPException(status_code=400, detail="Story content is required")
    
    filename = request.filename or f"story_{len(list(STORIES_DIR.glob('*.md')))}.md"
    if not filename.endswith(".md"):
        filename += ".md"
    
    # Sanitize filename to prevent path traversal
    filename = re.sub(r'[^a-zA-Z0-9_.-]', '', filename)
    
    filepath = STORIES_DIR / filename
    filepath.write_text(request.story, encoding="utf-8")
    
    return {"message": "Story saved", "filename": filename, "path": str(filepath)}


@app.get("/api/stories/{filename}", response_model=StoryContentResponse, tags=["Stories"])
def get_story(filename: str):
    """
    Get a saved story by filename.
    
    Retrieves the content of a previously saved story file.
    
    Args:
        filename: Name of the story file to retrieve (must exist in stories directory).
        
    Returns:
        dict: Story content and filename.
        
    Raises:
        HTTPException: 404 if story not found, 500 if file read fails.
    """
    filepath = STORIES_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Story not found")
    
    try:
        return {"story": filepath.read_text(encoding="utf-8"), "filename": filename}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Story file not found.")
    except UnicodeDecodeError:
        raise HTTPException(status_code=500, detail="Error decoding story file. The file may be corrupted.")
    except Exception as e:
        logging.exception(f"Error reading story file: {filename}")
        # Capture exception in Sentry if configured
        if SENTRY_DSN:
            sentry_sdk.capture_exception(e)
        raise HTTPException(status_code=500, detail=f"Failed to read story: {str(e)}")


# Serve frontend in production
if os.path.exists("frontend/dist"):
    app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="static")

