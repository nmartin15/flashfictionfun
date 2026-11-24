"""Pydantic request/response models for the Flash Fiction API."""
from typing import List, Optional

from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    """Request model for story generation."""

    model_config = {
        "json_schema_extra": {
            "example": {
                "text": "A woman finds an old letter in her grandmother's attic.",
                "style": "horror",
                "max_words": 500,
            }
        }
    }

    text: str = Field(
        ...,
        description="Source text or prompt to transform into flash fiction.",
        min_length=1,
        max_length=10000,
    )
    style: Optional[str] = Field(
        "default",
        description="Flash fiction style identifier. Use /api/styles for options.",
    )
    max_words: Optional[int] = Field(
        1000,
        description="Maximum word count (300-1000). Some styles override this.",
        ge=300,
        le=1000,
    )
    use_llm: Optional[bool] = Field(
        None,
        description=(
            "Use OpenRouter for drafting when a key is configured. "
            "None/true = use LLM if available; false = rule-based only."
        ),
    )


class StoryResponse(BaseModel):
    """Response model for generated story."""

    story: str = Field(..., description="Generated flash fiction story.")
    word_count: int = Field(..., description="Word count of the generated story.", ge=0)
    spark: str = Field(..., description="Original input text used as the spark.")
    used_llm: bool = Field(
        False,
        description="Whether OpenRouter drafted this story.",
    )
    saved_as: Optional[str] = Field(
        None,
        description="Relative path under stories/ when auto-saved.",
    )


class SaveRequest(BaseModel):
    """Request model for saving story."""

    story: str = Field(..., description="Story text to save. Must not be empty.")
    filename: Optional[str] = Field(
        None,
        description="Optional filename. Sanitized; .md added if missing.",
    )
    spark: Optional[str] = Field(None, description="Optional spark/premise for metadata.")
    style: Optional[str] = Field(None, description="Optional style id for metadata.")
    used_llm: Optional[bool] = Field(False, description="Whether the draft used OpenRouter.")


class SaveResponse(BaseModel):
    """Response model for story save operation."""

    message: str
    filename: str
    path: str


class StoryListItem(BaseModel):
    """Model for individual story in the stories list."""

    filename: str
    path: str
    title: Optional[str] = None
    created: Optional[str] = None
    style: Optional[str] = None
    word_count: Optional[str] = None


class StoriesListResponse(BaseModel):
    """Response model for listing all saved stories."""

    stories: List[StoryListItem]


class StoryContentResponse(BaseModel):
    """Response model for retrieving a saved story's content."""

    story: str
    filename: str
    spark: Optional[str] = None
    style: Optional[str] = None
    used_llm: Optional[bool] = None


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""

    status: str = Field(..., description="Health status indicator.")
    llm_available: bool = Field(
        False,
        description="True when OPENROUTER_API_KEY (or OPENAI_API_KEY) is set.",
    )


class DeleteResponse(BaseModel):
    """Response model for story deletion."""

    message: str
    filename: str
