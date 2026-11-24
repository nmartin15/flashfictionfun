"""Unit tests for style registry and style processors."""
import sys
import unittest
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "backend"))

from utils import add_project_root_to_path

add_project_root_to_path()

from styles import ALL_STYLES, get_style, list_styles, list_styles_grouped
from src.style_processors import (
    StyleProcessor,
    drabble_compression,
    twitterature_draft,
)
from src.compression import count_words


class TestStyleRegistry(unittest.TestCase):
    def test_default_style_exists(self):
        style = get_style("default")
        self.assertEqual(style.name, "Default")
        self.assertIn("default", ALL_STYLES)

    def test_unknown_style_falls_back_to_default(self):
        style = get_style("not-a-real-style")
        self.assertEqual(style.name, get_style("default").name)

    def test_list_styles_grouped_has_categories(self):
        grouped = list_styles_grouped()
        self.assertIsInstance(grouped, dict)
        self.assertGreater(len(grouped), 0)
        for category, styles in grouped.items():
            self.assertIsInstance(category, str)
            self.assertIsInstance(styles, dict)

    def test_list_styles_flat(self):
        flat = list_styles()
        self.assertIn("default", flat)
        self.assertIn("name", flat["default"])

    def test_common_styles_present(self):
        for key in ("drabble", "horror", "minimalist", "twitterature"):
            self.assertIn(key, ALL_STYLES)
            self.assertIs(get_style(key), ALL_STYLES[key])


class TestStyleProcessors(unittest.TestCase):
    def test_style_processor_passthrough(self):
        processor = StyleProcessor(name="t", description="d", category="c")
        outline = {"setup": "a", "conflict": "b", "resolution": "c"}
        self.assertEqual(processor.process_outline(outline), outline)
        self.assertEqual(processor.process_draft("hello"), "hello")

    def test_drabble_compression_respects_target(self):
        long_draft = " ".join(["word"] * 250)
        result = drabble_compression(long_draft, 100)
        self.assertLessEqual(count_words(result), 100)

    def test_twitterature_draft_shortens(self):
        long_text = " ".join(["word"] * 200)
        result = twitterature_draft(long_text)
        # Each chunk should fit a tweet; overall draft may be multi-line
        for line in result.split("\n"):
            if line.strip():
                self.assertLessEqual(len(line), 280)


if __name__ == "__main__":
    unittest.main()
