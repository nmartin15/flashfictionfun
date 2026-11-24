"""Tests for prose expansion toward target word counts."""
import unittest

from src.compression import count_words
from src.drafting import expand_to_prose
from src.pipeline import FlashFictionPipeline


class TestDrafting(unittest.TestCase):
    def test_expand_reaches_target_band(self):
        outline = {
            "setup": "A lantern hangs over a frozen lake.",
            "conflict": "faces the unknown",
            "resolution": "leaves a quieter truth",
        }
        spark = {
            "spark": "A lantern hangs over a frozen lake.",
            "visual_elements": {"objects": ["lantern"], "setting": ["lake"]},
            "key_concepts": ["lantern", "lake"],
        }
        prose = expand_to_prose(outline, spark=spark, target_words=400)
        wc = count_words(prose)
        self.assertGreaterEqual(wc, 340)
        self.assertLessEqual(wc, 400)
        self.assertNotIn("Introduce character", prose)

    def test_pipeline_default_length(self):
        pipeline = FlashFictionPipeline(max_words=500)
        result = pipeline.run("Rain stitches the city windows shut.")
        wc = count_words(result)
        self.assertGreaterEqual(wc, 400)
        self.assertLessEqual(wc, 500)


if __name__ == "__main__":
    unittest.main()
