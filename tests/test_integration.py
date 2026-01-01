"""
Integration tests for the full Flash Fiction pipeline.
Tests end-to-end story generation from input to final output.
"""
import unittest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pipeline import FlashFictionPipeline
from src.compression import count_words
from src.voice import NarrativeVoice, Tone


class TestFullPipelineIntegration(unittest.TestCase):
    """Test complete pipeline from input to output."""
    
    def setUp(self):
        """Set up pipeline for testing."""
        self.pipeline = FlashFictionPipeline(
            max_words=1000,
            enable_literary_devices=True,
            enable_themes=True,
        )
    
    def test_pipeline_basic_generation(self):
        """Test basic story generation through full pipeline."""
        input_text = "A woman finds an old letter in her grandmother's attic."
        
        result = self.pipeline.run(input_text)
        
        # Should return a string
        self.assertIsInstance(result, str)
        # Should not be empty
        self.assertGreater(len(result), 0)
        # Should be under word limit
        self.assertLessEqual(count_words(result), 1000)
        # Should contain some words from input (spark)
        self.assertTrue(any(word in result.lower() for word in input_text.lower().split()[:3]))
    
    def test_pipeline_with_style_configuration(self):
        """Test pipeline with specific voice and tone."""
        input_text = "The lighthouse keeper watched the storm approach."
        
        pipeline = FlashFictionPipeline(
            max_words=500,
            voice=NarrativeVoice.FIRST_PERSON,
            tone=Tone.DARK,
            enable_literary_devices=True,
            enable_themes=True,
        )
        
        result = pipeline.run(input_text)
        
        # Should respect word limit
        self.assertLessEqual(count_words(result), 500)
        # Should be non-empty
        self.assertGreater(len(result), 0)
    
    def test_pipeline_word_count_enforcement(self):
        """Test that pipeline enforces word count limits."""
        # Create input that would generate long text
        input_text = (
            "The ancient library held secrets that had been forgotten for centuries. "
            "Dust motes danced in the sunbeams that filtered through the stained glass windows. "
            "Shelves stretched to the ceiling, filled with leather-bound volumes. "
            "The librarian moved silently among the stacks, her fingers trailing along the spines. "
            "She knew every volume, every story, every secret contained within these walls."
        )
        
        pipeline = FlashFictionPipeline(max_words=100)
        result = pipeline.run(input_text)
        
        # Must be under or equal to limit
        word_count = count_words(result)
        self.assertLessEqual(word_count, 100, f"Expected <= 100 words, got {word_count}")
    
    def test_pipeline_stages_execution(self):
        """Test that all pipeline stages execute in order."""
        input_text = "A key unlocks a door that should never be opened."
        
        # Test individual stages
        spark = self.pipeline.capture_spark(input_text)
        self.assertIn("spark", spark)
        
        outline = self.pipeline.micro_outline(spark)
        self.assertIn("conflict", outline)
        self.assertIn("resolution", outline)
        
        draft = self.pipeline.draft(outline)
        self.assertIsInstance(draft, str)
        self.assertGreater(len(draft), 0)
        
        compressed = self.pipeline.compress(draft)
        self.assertLessEqual(count_words(compressed), 1000)
        
        polished = self.pipeline.polish(compressed)
        self.assertIsInstance(polished, str)
        self.assertGreater(len(polished), 0)
    
    def test_pipeline_without_literary_devices(self):
        """Test pipeline with literary devices disabled."""
        input_text = "The clock struck midnight."
        
        pipeline = FlashFictionPipeline(
            max_words=200,
            enable_literary_devices=False,
            enable_themes=False,
        )
        
        result = pipeline.run(input_text)
        
        # Should still generate valid output
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)
        self.assertLessEqual(count_words(result), 200)
    
    def test_pipeline_empty_input(self):
        """Test pipeline behavior with empty input."""
        input_text = ""
        
        # Should handle gracefully (may return empty or minimal output)
        result = self.pipeline.run(input_text)
        self.assertIsInstance(result, str)
        # Word count should still be valid
        self.assertLessEqual(count_words(result), 1000)
    
    def test_pipeline_very_short_input(self):
        """Test pipeline with minimal input."""
        input_text = "Key. Door."
        
        result = self.pipeline.run(input_text)
        
        # Should generate something meaningful
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), len(input_text))
        self.assertLessEqual(count_words(result), 1000)
    
    def test_pipeline_very_long_input(self):
        """Test pipeline with very long input (should compress)."""
        input_text = (
            "The ancient library held secrets that had been forgotten for centuries. "
            "Dust motes danced in the sunbeams that filtered through the stained glass windows, "
            "creating patterns of light and shadow on the worn wooden floors. "
            "Shelves stretched to the ceiling, filled with leather-bound volumes "
            "that whispered of knowledge long lost to the modern world. "
            "The librarian moved silently among the stacks, her fingers trailing along the spines "
            "of books as if communing with their spirits. She knew every volume, every story, "
            "every secret contained within these walls. The library was more than a repository "
            "of books; it was a living entity, breathing with the accumulated wisdom of generations. "
            "Scholars came from distant lands to consult the rare manuscripts, but few understood "
            "the true power that resided here. The librarian guarded not just books, but the very "
            "essence of human knowledge. Each tome told a story, not just in its words, but in the "
            "very fibers of its pages, the ink that had been carefully applied by scribes long dead. "
            "The library was a sanctuary for the curious, a refuge for the lost, and a treasure "
            "trove for those who sought to understand the mysteries of existence."
        )
        
        pipeline = FlashFictionPipeline(max_words=150)
        result = pipeline.run(input_text)
        
        # Should compress to word limit
        word_count = count_words(result)
        self.assertLessEqual(word_count, 150, f"Expected <= 150 words, got {word_count}")
        # Should still contain meaningful content
        self.assertGreater(len(result), 50)
    
    def test_pipeline_consistency(self):
        """Test that pipeline produces consistent output structure."""
        input_text = "A letter arrives that changes everything."
        
        result1 = self.pipeline.run(input_text)
        result2 = self.pipeline.run(input_text)
        
        # Both should be valid
        self.assertIsInstance(result1, str)
        self.assertIsInstance(result2, str)
        # Both should respect word limits
        self.assertLessEqual(count_words(result1), 1000)
        self.assertLessEqual(count_words(result2), 1000)
        # Note: Results may differ due to randomness in generation, but structure should be consistent


class TestPipelineErrorHandling(unittest.TestCase):
    """Test pipeline error handling and edge cases."""
    
    def setUp(self):
        """Set up pipeline for testing."""
        self.pipeline = FlashFictionPipeline(max_words=1000)
    
    def test_pipeline_with_special_characters(self):
        """Test pipeline with special characters in input."""
        input_text = "The café's menu had items like: crème brûlée, résumé, naïve."
        
        result = self.pipeline.run(input_text)
        
        # Should handle special characters gracefully
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)
        self.assertLessEqual(count_words(result), 1000)
    
    def test_pipeline_with_numbers(self):
        """Test pipeline with numbers in input."""
        input_text = "She found 42 letters in the box from 1999."
        
        result = self.pipeline.run(input_text)
        
        # Should handle numbers gracefully
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)
    
    def test_pipeline_with_punctuation(self):
        """Test pipeline with various punctuation."""
        input_text = "What? No! Yes... Maybe—perhaps."
        
        result = self.pipeline.run(input_text)
        
        # Should handle punctuation gracefully
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)


if __name__ == '__main__':
    unittest.main()

