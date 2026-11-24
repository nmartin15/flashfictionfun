"""Unit tests for backend story storage helpers."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sys

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "backend"))

from storage import (
    build_story_filename,
    get_stories_dir,
    list_story_files,
    parse_story_file,
    resolve_story_path,
    sanitize_filename,
    save_story_file,
    slugify,
)


class TestSanitizeFilename(unittest.TestCase):
    def test_strips_path_traversal(self):
        self.assertNotIn("/", sanitize_filename("../../../etc/passwd"))
        self.assertTrue(sanitize_filename("../../../etc/passwd").endswith(".md"))

    def test_strips_special_characters(self):
        result = sanitize_filename("story<script>alert('xss')</script>.md")
        self.assertTrue(all(c.isalnum() or c in "._-" for c in result))

    def test_adds_md_extension(self):
        self.assertEqual(sanitize_filename("my_story"), "my_story.md")


class TestStoriesDir(unittest.TestCase):
    def test_get_stories_dir_respects_env(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict(os.environ, {"STORIES_DIR": tmp}):
                path = get_stories_dir()
                self.assertEqual(path, Path(tmp).resolve())
                self.assertTrue(path.exists())

    def test_save_and_list_organized(self):
        with tempfile.TemporaryDirectory() as tmp:
            stories_dir = Path(tmp)
            saved = save_story_file(
                stories_dir,
                "Once upon a time in the attic.",
                spark="A letter in the attic",
                style="default",
                used_llm=True,
            )
            self.assertIn("/", saved["filename"])
            self.assertTrue((stories_dir / saved["filename"]).exists())
            listed = list_story_files(stories_dir)
            self.assertEqual(len(listed), 1)
            self.assertIn("letter", listed[0]["title"].lower())
            parsed = parse_story_file((stories_dir / saved["filename"]).read_text())
            self.assertEqual(parsed["meta"].get("style"), "default")
            self.assertTrue(parsed["meta"].get("used_llm"))
            self.assertIn("attic", parsed["story"])

    def test_slugify(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")
        self.assertTrue(build_story_filename("Rain on glass").endswith(".md"))

    def test_resolve_nested_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            stories_dir = Path(tmp)
            day = stories_dir / "2026-11-23"
            day.mkdir()
            target = day / "120000_test.md"
            target.write_text("---\nspark: \"x\"\n---\nHi\n", encoding="utf-8")
            resolved = resolve_story_path(stories_dir, "2026-11-23/120000_test.md")
            self.assertEqual(resolved, target.resolve())


if __name__ == "__main__":
    unittest.main()
