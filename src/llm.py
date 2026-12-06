"""
OpenRouter (OpenAI-compatible) draft generation.

Set OPENROUTER_API_KEY to enable. Falls back to rule-based drafting when unset
or when the request fails.
"""
from __future__ import annotations

import logging
import os
import re
from typing import Dict, Optional

logger = logging.getLogger(__name__)

DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "openai/gpt-4o-mini"


def is_llm_configured() -> bool:
    """True when an OpenRouter (or OpenAI-compatible) API key is present."""
    return bool(os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY"))


def _api_key() -> str:
    return (os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY") or "").strip()


def _base_url() -> str:
    return (
        os.getenv("OPENROUTER_BASE_URL")
        or os.getenv("OPENAI_BASE_URL")
        or DEFAULT_BASE_URL
    ).rstrip("/")


def _model() -> str:
    return os.getenv("OPENROUTER_MODEL") or os.getenv("LLM_MODEL") or DEFAULT_MODEL


def _strip_fences(text: str) -> str:
    """Remove markdown fences the model sometimes wraps around the story."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:\w+)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def _build_prompt(
    spark_text: str,
    outline: Dict[str, str],
    target_words: int,
    style_name: Optional[str] = None,
) -> str:
    style_line = f'Write in a "{style_name}" mode.' if style_name and style_name.lower() != "default" else ""
    # The spark is the source of truth. Generic conflict hints invented
    # rifts (a stern parent, a betrayal) that the spark never stated.
    _ = outline
    hints_block = """- Stay faithful to the spark. Do not contradict it or add a rift it does not state.
- Read plain language plainly. "Left with" or "came with" family means they went together.
- People named as family or companions are supportive unless the spark says otherwise: proud, present, encouraging.
- Pressure comes from the effort itself, a new place, a contest, ambition. Not from loved ones turning against her.
- Tenor: warm and forward. Nerve, pride, and belonging. Not shame, rejection, or a family fight.
- If the spark itself is dark, stay with that darkness. Do not sweeten a spark that asks for it."""

    low = max(250, int(target_words * 0.85))
    return f"""Write one complete flash fiction story from this spark:

\"{spark_text}\"

{style_line}

Length: {low}–{target_words} words. Hit that band.

Craft notes (use as inspiration, not lines to paste):
{hints_block}

Immersion (do this hard. Flash is short, so every sense must work):
- Put the reader in the body: temperature on skin, grit under nails, weight in the chest.
- Smell: dust, rain, metal, perfume, smoke, food, whatever the scene earns.
- Taste when it fits: blood, salt, coffee, ash, the air itself.
- Sound: not just dialogue. Include breath, floorboards, distant traffic, silence that presses.
- Sight: light quality, color, texture, small concrete objects, not vague "beauty."
- Prefer one sharp sensory hit over three vague adjectives.

Requirements:
- Full story: character, desire/pressure, turn, ending that lands.
- Present scene and action, never synopsis ("she realizes…", "the story shows…").
- Natural paragraphs. No title, no bullets, no word count, no commentary.
- Do not use em dashes. Use commas or periods instead.
- Output the story text only.
"""


def draft_with_openrouter(
    spark_text: str,
    outline: Dict[str, str],
    target_words: int,
    style_name: Optional[str] = None,
    timeout: float = 120.0,
) -> Optional[str]:
    """
    Call OpenRouter chat completions. Returns story text, or None on failure/skip.
    """
    key = _api_key()
    if not key:
        return None

    try:
        import httpx
    except ImportError:
        logger.error("httpx is required for OpenRouter drafting")
        return None

    # ~1.4 tokens/word + headroom for instructions
    max_tokens = min(4000, max(800, int(target_words * 1.6) + 200))

    url = f"{_base_url()}/chat/completions"
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "HTTP-Referer": os.getenv("OPENROUTER_SITE_URL", "http://localhost:5173"),
        "X-Title": os.getenv("OPENROUTER_APP_NAME", "Flash Fiction"),
    }
    payload = {
        "model": _model(),
        "messages": [
            {
                "role": "system",
                "content": (
                    "You write excellent flash fiction: compressed, concrete, emotionally precise. "
                    "Bring the reader into the body of the scene through smell, taste, touch, sound, and sight. "
                    "Prefer lived sensation and action over abstract emotion labels. "
                    "Honor the facts in the spark, including who is on the character's side. "
                    "When the spark is about drive, arrival, and family who came along, keep the tenor warm and affirmative. "
                    "Never narrate your process. Never use em dashes. Use commas or periods."
                ),
            },
            {
                "role": "user",
                "content": _build_prompt(spark_text, outline, target_words, style_name),
            },
        ],
        "temperature": 0.75,
        "max_tokens": max_tokens,
    }

    try:
        with httpx.Client(timeout=timeout) as client:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
        content = (
            data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
            .strip()
        )
        if not content:
            logger.error("OpenRouter returned empty content: %s", data)
            return None
        return _strip_fences(content)
    except Exception:
        logger.exception("OpenRouter draft failed; falling back to rule-based draft")
        return None
