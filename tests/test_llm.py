"""Tests for OpenRouter drafting helpers."""
import os
import unittest
from unittest.mock import MagicMock, patch

from src.llm import draft_with_openrouter, is_llm_configured
from src.pipeline import FlashFictionPipeline
from src.compression import count_words


class TestLLMConfig(unittest.TestCase):
    def test_not_configured_without_key(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("OPENROUTER_API_KEY", None)
            os.environ.pop("OPENAI_API_KEY", None)
            self.assertFalse(is_llm_configured())

    def test_configured_with_openrouter_key(self):
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "sk-test"}):
            self.assertTrue(is_llm_configured())


class TestDraftWithOpenRouter(unittest.TestCase):
    def test_returns_none_without_key(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("OPENROUTER_API_KEY", None)
            os.environ.pop("OPENAI_API_KEY", None)
            result = draft_with_openrouter("spark", {"conflict": "x", "resolution": "y"}, 300)
            self.assertIsNone(result)

    def test_parses_chat_completion(self):
        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "A short story about rain."}}]
        }
        mock_client = MagicMock()
        mock_client.__enter__.return_value = mock_client
        mock_client.__exit__.return_value = False
        mock_client.post.return_value = mock_response

        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "sk-test"}):
            with patch("httpx.Client", return_value=mock_client):
                result = draft_with_openrouter(
                    "Rain on glass",
                    {"conflict": "doubt", "resolution": "acceptance"},
                    300,
                )
        self.assertEqual(result, "A short story about rain.")
        mock_client.post.assert_called_once()


class TestPipelineLLMFallback(unittest.TestCase):
    def test_falls_back_without_key(self):
        with patch.dict(os.environ, {}, clear=True):
            os.environ.pop("OPENROUTER_API_KEY", None)
            os.environ.pop("OPENAI_API_KEY", None)
            pipeline = FlashFictionPipeline(max_words=400, use_llm=True)
            story = pipeline.run("A lantern over a frozen lake.")
            self.assertFalse(pipeline.last_used_llm)
            self.assertGreaterEqual(count_words(story), 300)

    def test_use_llm_false_skips_network(self):
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "sk-test"}):
            with patch("src.pipeline.draft_with_openrouter") as mock_draft:
                pipeline = FlashFictionPipeline(max_words=400, use_llm=False)
                story = pipeline.run("A lantern over a frozen lake.")
                mock_draft.assert_not_called()
                self.assertFalse(pipeline.last_used_llm)
                self.assertGreater(count_words(story), 0)


if __name__ == "__main__":
    unittest.main()
