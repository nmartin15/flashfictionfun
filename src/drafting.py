"""
Rule-based prose expansion: turn outline + spark into a story near target length.

The old pipeline concatenated meta notes (~20–40 words). This module builds
actual narrative beats and expands with scene detail until the target band.
"""
from __future__ import annotations

import random
import re
from typing import Dict, List, Optional

from .compression import count_words
from .text_utils import clean_whitespace


META_PREFIXES = (
    "introduce character",
    "introduce character/context",
    "in a single beat",
)


def _clean_spark_text(text: str) -> str:
    cleaned = clean_whitespace(text or "")
    lower = cleaned.lower()
    for prefix in META_PREFIXES:
        if lower.startswith(prefix):
            # Drop instructional preamble before the real spark
            parts = re.split(r"[.!?]\s+", cleaned, maxsplit=1)
            cleaned = parts[-1] if len(parts) > 1 else cleaned
            break
    return clean_whitespace(cleaned)


def _noun_from_spark(spark: Dict, spark_text: str) -> str:
    objects = (spark.get("visual_elements") or {}).get("objects") or []
    if objects:
        return str(objects[0])
    concepts = spark.get("key_concepts") or []
    for word in concepts:
        if isinstance(word, str) and word.isalpha() and len(word) > 3:
            return word
    words = [w.strip(".,;:!?\"'") for w in spark_text.split()]
    for w in words:
        if w[:1].isupper() and w.lower() not in {"a", "an", "the", "i"}:
            return w
    return "the moment"


def _setting_hint(spark: Dict, spark_text: str) -> str:
    settings = (spark.get("visual_elements") or {}).get("setting") or []
    if settings:
        return str(settings[0])
    lowered = spark_text.lower()
    for place in ("attic", "kitchen", "street", "room", "house", "garden", "station", "office", "lake", "forest"):
        if place in lowered:
            return place
    return "the quiet room"


def _with_article(noun: str) -> str:
    """Add a simple article when the noun phrase lacks one."""
    n = noun.strip()
    if not n:
        return "the moment"
    if n.lower().startswith(("a ", "an ", "the ", "their ", "her ", "his ", "its ")):
        return n
    if n.lower() in {"attic", "kitchen", "street", "room", "house", "garden", "station", "office", "lake", "forest"}:
        return f"the {n}"
    return f"the {n}"


def _beat_sentences(
    spark_text: str,
    conflict: str,
    resolution: str,
    subject: str,
    setting: str,
) -> List[str]:
    """Core narrative beats as readable prose (not meta instructions)."""
    conflict_clause = conflict.strip().rstrip(".")
    resolution_clause = resolution.strip().rstrip(".")
    subject_np = _with_article(subject)
    setting_np = _with_article(setting)

    if conflict_clause and not conflict_clause[0].isupper():
        conflict_line = f"Pressure gathers around the moment, {conflict_clause}."
    else:
        conflict_line = conflict_clause + (
            "." if conflict_clause and not conflict_clause.endswith((".", "!", "?")) else ""
        )

    if resolution_clause and resolution_clause[0].islower():
        resolution_line = f"In the end, what remains is quieter: {resolution_clause}."
    else:
        resolution_line = resolution_clause + (
            "." if resolution_clause and not resolution_clause.endswith((".", "!", "?")) else ""
        )

    opening = [
        spark_text if spark_text.endswith((".", "!", "?")) else f"{spark_text}.",
        f"It begins in {setting_np}, with {subject_np} already waiting in the air like dust in a shaft of light.",
        "Nothing announces itself. The ordinary holds, until it does not.",
    ]
    rising = [
        conflict_line,
        f"Every small sound in {setting_np} feels louder than it should.",
        f"They tell themselves it is nothing, even as {subject_np} pulls their attention back again.",
        "A choice sits in the body before it sits in the mouth.",
    ]
    turn = [
        "Then the truth of it lands, not as thunder, but as a detail that cannot be unread.",
        f"What they wanted from {subject_np} and what {subject_np} offers are no longer the same shape.",
        "The past does not ask permission; it simply arrives carrying its own weather.",
    ]
    close = [
        resolution_line,
        f"Afterward, {setting_np} looks unchanged, which is its own kind of cruelty.",
        "They leave with less certainty and more weight, which is how some stories insist on ending.",
    ]
    return [clean_whitespace(s) for s in opening + rising + turn + close if s and s.strip()]


def _filler_pool(subject: str, setting: str, spark_text: str) -> List[str]:
    """Extra scene sentences used to grow toward the word target."""
    subject_np = _with_article(subject)
    setting_np = _with_article(setting)
    pool = [
        f"Light shifts across {setting_np}, catching on edges that usually go unnoticed.",
        "Someone breathes in and holds it, as if air itself might spoil the next second.",
        "A memory brushes the present and leaves a bruise of recognition.",
        "They notice the temperature of the floor, the dryness of their palms, the stubborn tick of time.",
        f"{subject_np[0].upper() + subject_np[1:]} keeps returning to the center of the frame, patient and accusing.",
        "Outside, the world continues its indifferent errands.",
        "Inside, meaning rearranges itself without asking.",
        "They rehearse an explanation and discard it before the first word.",
        "What was once background becomes evidence.",
        "Silence thickens until it has a texture.",
        "They reach, hesitate, reach again.",
        "The body knows before the mind can invent a softer story.",
        "A doorframe becomes a threshold; a threshold becomes a verdict.",
        "They taste metal, or fear, or both.",
        "Somewhere a clock insists that nothing has changed, which is almost funny.",
        "Details collect like iron filings around a hidden magnet.",
        "They could leave. They do not leave. That is the whole plot for a while.",
        "When they finally move, the motion is smaller than the feeling that caused it.",
        f"The spark of it, {spark_text.rstrip('.')}, refuses to stay ornamental.",
        "By the time understanding arrives, it has already altered the room.",
    ]
    random.shuffle(pool)
    return pool


def expand_to_prose(
    outline: Dict[str, str],
    spark: Optional[Dict] = None,
    target_words: int = 500,
) -> str:
    """
    Expand outline + spark into prose near target_words.

    Aims for roughly 85–100% of target (never intentionally far under).
    """
    spark = spark or {}
    spark_text = _clean_spark_text(
        spark.get("spark") or outline.get("setup") or outline.get("spark") or ""
    )
    if not spark_text:
        spark_text = "Something small arrives and refuses to leave."

    conflict = outline.get("conflict") or "something unspoken presses forward"
    resolution = outline.get("resolution") or "a quieter truth remains"
    subject = _noun_from_spark(spark, spark_text)
    setting = _setting_hint(spark, spark_text)

    sentences = _beat_sentences(spark_text, conflict, resolution, subject, setting)
    fillers = _filler_pool(subject, setting, spark_text)

    # Floor: at least ~half target even for short styles; prefer close to target
    floor = max(80, int(target_words * 0.85))
    ceiling = target_words

    text = " ".join(sentences)
    filler_idx = 0
    # Insert fillers before the closing beats to keep ending intact
    insert_at = max(len(sentences) - 3, 3)

    while count_words(text) < floor and filler_idx < len(fillers) * 3:
        piece = fillers[filler_idx % len(fillers)]
        filler_idx += 1
        sentences.insert(insert_at, piece)
        insert_at += 1
        text = " ".join(sentences)
        if count_words(text) >= ceiling:
            break

    # Soft trim if we overshot (rare with this pool)
    words = text.split()
    if len(words) > ceiling:
        text = " ".join(words[:ceiling])
        if not text.endswith((".", "!", "?")):
            text += "."

    return clean_whitespace(text)
