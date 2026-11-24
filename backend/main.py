"""
FastAPI backend for Flash Fiction web app.
Wraps the Python pipeline to provide REST API.
"""
import logging
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:
    pass

# Initialize Sentry error tracking (optional)
SENTRY_DSN = os.getenv("SENTRY_DSN")
try:
    import sentry_sdk
    from sentry_sdk.integrations.fastapi import FastApiIntegration
    from sentry_sdk.integrations.logging import LoggingIntegration

    if SENTRY_DSN:
        sentry_sdk.init(
            dsn=SENTRY_DSN,
            integrations=[
                FastApiIntegration(),
                LoggingIntegration(level=logging.ERROR, event_level=logging.ERROR),
            ],
            traces_sample_rate=0.1,
            environment=os.getenv("ENVIRONMENT", "production"),
        )
except ImportError:
    sentry_sdk = None

from utils import add_project_root_to_path

add_project_root_to_path()

from src.llm import is_llm_configured
from src.pipeline import FlashFictionPipeline
from styles import get_style, list_styles_grouped

from models import (
    DeleteResponse,
    GenerateRequest,
    HealthResponse,
    SaveRequest,
    SaveResponse,
    StoriesListResponse,
    StoryContentResponse,
    StoryResponse,
)
from rate_limit import create_rate_limit_middleware
from storage import (
    get_stories_dir,
    list_story_files,
    parse_story_file,
    resolve_story_path,
    save_story_file,
)

logging.basicConfig(level=logging.ERROR)

app = FastAPI(
    title="Flash Fiction Generator API",
    description=(
        "Transform any text into polished flash fiction. Every word earns its spot "
        "through compression, conflict scaffolding, and literary refinement."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS if CORS_ORIGINS != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STORIES_DIR = get_stories_dir()

RATE_LIMIT_ENABLED = os.getenv("RATE_LIMIT_ENABLED", "true").lower() == "true"
RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
RATE_LIMIT_WINDOW = int(os.getenv("RATE_LIMIT_WINDOW", "60"))

app.middleware("http")(
    create_rate_limit_middleware(
        enabled=RATE_LIMIT_ENABLED,
        max_requests=RATE_LIMIT_REQUESTS,
        window_seconds=RATE_LIMIT_WINDOW,
    )
)


@app.get("/api/health", response_model=HealthResponse, tags=["System"])
def health_check():
    """Health check for monitoring and load balancers."""
    return {"status": "ok", "llm_available": is_llm_configured()}


@app.get("/api/styles", tags=["Styles"])
def get_styles():
    """Return all flash fiction styles grouped by category."""
    return list_styles_grouped()


@app.post("/api/generate", response_model=StoryResponse, tags=["Generation"])
def generate_story(request: GenerateRequest):
    """Generate flash fiction from text input using the selected style."""
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text input is required")

    if len(request.text) > 10000:
        raise HTTPException(
            status_code=400,
            detail="Text input is too long. Maximum 10,000 characters.",
        )

    style = get_style(request.style or "default")
    # Strict form styles (drabble, etc.) own their word target via processor.
    # Otherwise honor the UI slider (max_words).
    if getattr(style, "processor", None) is not None:
        target_words = style.get_target_words()
    else:
        target_words = request.max_words or 1000

    want_llm = request.use_llm if request.use_llm is not None else True

    pipeline = FlashFictionPipeline(
        max_words=target_words,
        tone=style.tone,
        voice=style.voice,
        pacing=style.pacing,
        enable_literary_devices=True,
        enable_themes=True,
        style_processor=style.processor if hasattr(style, "processor") else None,
        use_llm=want_llm,
        style_name=getattr(style, "name", request.style),
    )

    try:
        story = pipeline.run(
            request.text,
            include_sensory=style.include_sensory,
            include_metaphor=style.include_metaphor,
            include_ambiguity=style.include_ambiguity,
            include_symbolism=style.include_symbolism,
        )
        saved_as = None
        try:
            saved = save_story_file(
                STORIES_DIR,
                story,
                spark=request.text,
                style=request.style or "default",
                used_llm=pipeline.last_used_llm,
            )
            saved_as = saved["filename"]
        except Exception:
            logging.exception("Auto-save after generate failed")
        return StoryResponse(
            story=story,
            word_count=len(story.split()),
            spark=request.text,
            used_llm=pipeline.last_used_llm,
            saved_as=saved_as,
        )
    except Exception as e:
        logging.exception("Story generation failed")
        if SENTRY_DSN and sentry_sdk:
            sentry_sdk.capture_exception(e)
        raise HTTPException(
            status_code=500,
            detail="Generation failed: An unexpected error occurred.",
        )


@app.get("/api/stories", response_model=StoriesListResponse, tags=["Stories"])
def list_stories():
    """List all saved stories."""
    return {"stories": list_story_files(STORIES_DIR)}


@app.post("/api/stories/save", response_model=SaveResponse, tags=["Stories"])
def save_story(request: SaveRequest):
    """Save a story under stories/YYYY-MM-DD/ with metadata frontmatter."""
    if not request.story.strip():
        raise HTTPException(status_code=400, detail="Story content is required")

    try:
        saved = save_story_file(
            STORIES_DIR,
            request.story,
            spark=request.spark or "",
            style=request.style or "default",
            used_llm=bool(request.used_llm),
            filename=request.filename,
        )
    except Exception as e:
        logging.exception("Story save failed")
        if SENTRY_DSN and sentry_sdk:
            sentry_sdk.capture_exception(e)
        raise HTTPException(status_code=500, detail="Failed to save story")

    return {
        "message": "Story saved",
        "filename": saved["filename"],
        "path": saved["path"],
    }


@app.get("/api/stories/{filename:path}", response_model=StoryContentResponse, tags=["Stories"])
def get_story(filename: str):
    """Get a saved story by relative path (supports dated folders)."""
    try:
        filepath = resolve_story_path(STORIES_DIR, filename)
        root = STORIES_DIR.resolve()
        filepath = filepath.resolve()
        filepath.relative_to(root)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid story path")

    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Story not found")

    try:
        parsed = parse_story_file(filepath.read_text(encoding="utf-8"))
        meta = parsed.get("meta") or {}
        return {
            "story": parsed["story"],
            "filename": str(filepath.relative_to(root)),
            "spark": meta.get("spark"),
            "style": meta.get("style"),
            "used_llm": meta.get("used_llm"),
        }
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Story file not found.")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=500,
            detail="Error decoding story file. The file may be corrupted.",
        )
    except Exception as e:
        logging.exception("Error reading story file: %s", filename)
        if SENTRY_DSN and sentry_sdk:
            sentry_sdk.capture_exception(e)
        raise HTTPException(status_code=500, detail=f"Failed to read story: {str(e)}")


@app.delete("/api/stories/{filename:path}", response_model=DeleteResponse, tags=["Stories"])
def delete_story(filename: str):
    """Delete a saved story by relative path."""
    try:
        filepath = resolve_story_path(STORIES_DIR, filename)
        root = STORIES_DIR.resolve()
        filepath = filepath.resolve()
        filepath.relative_to(root)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid story path")

    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Story not found")

    try:
        rel = str(filepath.relative_to(root))
        filepath.unlink()
        return {"message": "Story deleted", "filename": rel}
    except Exception as e:
        logging.exception("Error deleting story file: %s", filename)
        if SENTRY_DSN and sentry_sdk:
            sentry_sdk.capture_exception(e)
        raise HTTPException(status_code=500, detail=f"Failed to delete story: {str(e)}")


if Path("frontend/dist").exists():
    app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="static")
