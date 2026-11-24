"""Organized markdown storage for flash fiction stories."""
from __future__ import annotations

import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Optional


def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


def get_stories_dir() -> Path:
    """
    Resolve STORIES_DIR (default: <project>/stories) and ensure it exists.

    Relative paths are always anchored to the project root so cwd does not matter.
    """
    raw = os.getenv("STORIES_DIR", "stories")
    path = Path(raw)
    if not path.is_absolute():
        path = project_root() / path
    path.mkdir(parents=True, exist_ok=True)
    return path.resolve()


def sanitize_filename(filename: str) -> str:
    """Strip path traversal and unsafe characters; ensure .md extension."""
    name = Path(filename).name
    if not name.endswith(".md"):
        name = f"{name}.md"
    return re.sub(r"[^a-zA-Z0-9_.-]", "", name)


def slugify(text: str, max_len: int = 48) -> str:
    """Make a short filesystem-safe slug from story/spark text."""
    words = re.findall(r"[a-zA-Z0-9]+", (text or "").lower())
    slug = "-".join(words[:8]) if words else "story"
    return slug[:max_len].strip("-") or "story"


def _day_dir(stories_dir: Path, when: Optional[datetime] = None) -> Path:
    when = when or datetime.now()
    day = stories_dir / when.strftime("%Y-%m-%d")
    day.mkdir(parents=True, exist_ok=True)
    return day


def build_story_filename(spark: str = "", when: Optional[datetime] = None) -> str:
    """Filename only: HHMMSS_slug.md"""
    when = when or datetime.now()
    return f"{when.strftime('%H%M%S')}_{slugify(spark)}.md"


def build_story_markdown(
    story: str,
    *,
    spark: str = "",
    style: str = "default",
    used_llm: bool = False,
    word_count: Optional[int] = None,
    created_at: Optional[datetime] = None,
) -> str:
    """Wrap story body in YAML frontmatter for clean archives."""
    created_at = created_at or datetime.now()
    words = word_count if word_count is not None else len(story.split())
    spark_one_line = " ".join((spark or "").split())
    front = [
        "---",
        f'created: "{created_at.isoformat(timespec="seconds")}"',
        f'spark: "{spark_one_line.replace(chr(34), chr(39))}"',
        f'style: "{style}"',
        f"word_count: {words}",
        f"used_llm: {'true' if used_llm else 'false'}",
        "---",
        "",
        story.strip(),
        "",
    ]
    return "\n".join(front)


def parse_story_file(text: str) -> dict[str, Any]:
    """Split optional frontmatter from body."""
    if not text.startswith("---"):
        return {"meta": {}, "story": text}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {"meta": {}, "story": text}
    meta: dict[str, Any] = {}
    for line in parts[1].strip().splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip().strip('"')
        if key == "word_count":
            try:
                meta[key] = int(value)
            except ValueError:
                meta[key] = value
        elif key == "used_llm":
            meta[key] = value.lower() == "true"
        else:
            meta[key] = value
    return {"meta": meta, "story": parts[2].lstrip("\n")}


def save_story_file(
    stories_dir: Path,
    story: str,
    *,
    spark: str = "",
    style: str = "default",
    used_llm: bool = False,
    filename: Optional[str] = None,
) -> dict[str, str]:
    """
    Save a story under stories/YYYY-MM-DD/HHMMSS_slug.md

    Returns filename (relative to stories_dir), path, and display title.
    """
    when = datetime.now()
    day = _day_dir(stories_dir, when)
    name = sanitize_filename(filename) if filename else build_story_filename(spark, when)
    # Keep custom names in today's folder too
    filepath = day / name
    # Avoid overwrite collisions
    if filepath.exists() and not filename:
        stem = filepath.stem
        n = 2
        while filepath.exists():
            filepath = day / f"{stem}-{n}.md"
            n += 1
        name = filepath.name

    content = build_story_markdown(
        story,
        spark=spark,
        style=style,
        used_llm=used_llm,
    )
    filepath.write_text(content, encoding="utf-8")
    rel = str(filepath.relative_to(stories_dir))
    return {
        "filename": rel,
        "path": str(filepath),
        "title": name.replace(".md", "").replace("_", " "),
    }


def resolve_story_path(stories_dir: Path, filename: str) -> Path:
    """
    Resolve a story path safely under stories_dir.

    Accepts either a bare filename (legacy) or YYYY-MM-DD/name.md.
    """
    raw = filename.replace("\\", "/").lstrip("/")
    # Allow one date folder + file
    parts = [p for p in raw.split("/") if p and p != ".."]
    if len(parts) == 1:
        # Prefer exact nested match; fall back to recursive search for legacy
        direct = stories_dir / sanitize_filename(parts[0])
        if direct.exists():
            return direct.resolve()
        matches = list(stories_dir.rglob(sanitize_filename(parts[0])))
        if matches:
            return matches[0].resolve()
        return (stories_dir / sanitize_filename(parts[0])).resolve()
    if len(parts) == 2 and re.fullmatch(r"\d{4}-\d{2}-\d{2}", parts[0]):
        candidate = (stories_dir / parts[0] / sanitize_filename(parts[1])).resolve()
        return candidate
    raise ValueError("Invalid story path")


def list_story_files(stories_dir: Path) -> list[dict[str, str]]:
    """List stories newest-first, including nested date folders."""
    files = sorted(
        stories_dir.rglob("*.md"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    items: list[dict[str, str]] = []
    for path in files:
        rel = str(path.relative_to(stories_dir))
        parsed = parse_story_file(path.read_text(encoding="utf-8"))
        meta = parsed.get("meta") or {}
        title = meta.get("spark") or path.stem.replace("_", " ")
        if isinstance(title, str) and len(title) > 72:
            title = title[:69] + "…"
        items.append(
            {
                "filename": rel,
                "path": str(path),
                "title": str(title),
                "created": str(meta.get("created") or ""),
                "style": str(meta.get("style") or ""),
                "word_count": str(meta.get("word_count") or ""),
            }
        )
    return items


def default_story_filename(stories_dir: Path) -> str:
    """Legacy helper — prefer build_story_filename for new saves."""
    return build_story_filename("story")
