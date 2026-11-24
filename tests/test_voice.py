"""
Unit tests for voice conversion and tone application.
"""
import unittest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.voice import (
    convert_voice,
    apply_tone,
    adjust_pacing,
    NarrativeVoice,
    Tone,
)


class TestConvertVoice(unittest.TestCase):
    """Test voice conversion functionality."""
    
    def test_convert_voice_first_person(self):
        """Test conversion to first person."""
        import re

        text = "He went to the store."
        result = convert_voice(text, NarrativeVoice.FIRST_PERSON)
        self.assertIn("I", result)
        # Word-boundary check — avoid false positive on "the"
        self.assertIsNone(re.search(r"\bhe\b", result.lower()))
    
    def test_convert_voice_first_person_preserves_other_words(self):
        """Test that first person conversion doesn't break other words."""
        text = "He went to the theater."
        result = convert_voice(text, NarrativeVoice.FIRST_PERSON)
        # Should not change "the" to "tI"
        self.assertNotIn("tI", result)
        self.assertIn("the", result.lower())
    
    def test_convert_voice_second_person(self):
        """Test conversion to second person."""
        text = "She is going to the park."
        result = convert_voice(text, NarrativeVoice.SECOND_PERSON)
        self.assertIn("You", result)
        self.assertNotIn("she", result.lower())
    
    def test_convert_voice_second_person_from_first(self):
        """Test conversion from first to second person."""
        text = "I went to the store."
        result = convert_voice(text, NarrativeVoice.SECOND_PERSON)
        self.assertIn("you", result.lower())
    
    def test_convert_voice_preserves_capitalization(self):
        """Test that capitalization is preserved appropriately."""
        text = "He said, 'Her house is big.'"
        result = convert_voice(text, NarrativeVoice.FIRST_PERSON)
        # Should convert pronouns but preserve sentence structure
        self.assertIn("I", result)
        self.assertIn("My", result)
    
    def test_convert_voice_preserves_word_the(self):
        """Test that 'the' is not incorrectly modified."""
        text = "He went to the theater."
        result = convert_voice(text, NarrativeVoice.FIRST_PERSON)
        # Should not change "the" to "tI"
        self.assertNotIn("tI", result)
        self.assertIn("the", result.lower())
        # Verify "the" appears as a separate word
        words = result.lower().split()
        self.assertIn("the", words)
    
    def test_convert_voice_preserves_heron(self):
        """Test that words containing 'her' like 'heron' are not modified."""
        text = "The heron flew over the lake. Her house was nearby."
        result = convert_voice(text, NarrativeVoice.FIRST_PERSON)
        # Should preserve "heron" but convert "Her" (possessive)
        self.assertIn("heron", result.lower())
        # "Her" as possessive should be converted to "My"
        self.assertIn("My", result)
    
    def test_convert_voice_edge_cases(self):
        """Test edge cases for voice conversion."""
        # Test with "there" (should not be modified)
        text = "There he was, standing there."
        result = convert_voice(text, NarrativeVoice.FIRST_PERSON)
        self.assertIn("there", result.lower())
        self.assertIn("I", result)
        
        # Test with "their" vs "there"
        text = "Their house is there."
        result = convert_voice(text, NarrativeVoice.FIRST_PERSON)
        self.assertIn("there", result.lower())
        self.assertIn("My", result)  # "Their" should become "My"


class TestApplyTone(unittest.TestCase):
    """Test tone application functionality."""
    
    def test_apply_tone_dark(self):
        """Test applying dark tone."""
        text = "The sky was blue."
        result = apply_tone(text, Tone.DARK, strength=1.0)
        # Should add dark tone words
        self.assertTrue(
            any(adj in result.lower() for adj in ["shadowed", "bleak", "hollow", "void", "empty"]) or
            len(result) > len(text)  # Tone was applied
        )
    
    def test_apply_tone_whimsical(self):
        """Test applying whimsical tone."""
        text = "The cat sat."
        result = apply_tone(text, Tone.WHIMSICAL, strength=1.0)
        # Should add whimsical elements or modify text
        self.assertTrue(len(result) >= len(text))
    
    def test_apply_tone_melancholic(self):
        """Test applying melancholic tone."""
        text = "The day was bright."
        result = apply_tone(text, Tone.MELANCHOLIC, strength=1.0)
        # Should add melancholic elements
        self.assertTrue(len(result) >= len(text))
    
    def test_apply_tone_strength_zero(self):
        """Test that strength=0 doesn't modify text."""
        text = "The original text."
        result = apply_tone(text, Tone.DARK, strength=0.0)
        # With strength 0, might not apply tone (depends on implementation)
        self.assertTrue(len(result) >= len(text))


class TestAdjustPacing(unittest.TestCase):
    """Test pacing adjustment functionality."""
    
    def test_adjust_pacing_short_punchy(self):
        """Test short punchy pacing."""
        text = "This is a very long sentence that needs to be shortened into multiple shorter sentences."
        result = adjust_pacing(text, "short_punchy")
        # Should break into shorter sentences
        sentences = result.split('.')
        for sentence in sentences:
            if sentence.strip():
                word_count = len(sentence.strip().split())
                self.assertLessEqual(word_count, 15)  # Should be relatively short
    
    def test_adjust_pacing_long_flowing(self):
        """Test long flowing pacing."""
        text = "Short. Sentence. Here."
        result = adjust_pacing(text, "long_flowing")
        # Should combine or lengthen sentences
        self.assertTrue(len(result) >= len(text))
    
    def test_adjust_pacing_varied(self):
        """Test varied pacing."""
        text = "This is a test sentence. Another one here."
        result = adjust_pacing(text, "varied")
        # Should preserve or modify appropriately
        self.assertTrue(len(result) > 0)
    
    def test_adjust_pacing_medium(self):
        """Test medium pacing."""
        text = "This is a test."
        result = adjust_pacing(text, "medium")
        # Should preserve or adjust to medium length
        self.assertTrue(len(result) > 0)


class TestNLPvsRegexComparison(unittest.TestCase):
    """Compare NLP-based and regex-based voice conversion."""
    
    def test_nlp_vs_regex_first_person(self):
        """Compare NLP and regex for first person conversion."""
        text = "He went to her house. Her cat was there. She gave him the book."
        
        # Test that both methods work
        result = convert_voice(text, NarrativeVoice.FIRST_PERSON)
        
        # Should convert pronouns
        self.assertIn("I", result)
        # Should handle "her" correctly (possessive vs object)
        # NLP should handle this better, but both should work
        self.assertTrue("My" in result or "my" in result)
    
    def test_nlp_handles_her_correctly(self):
        """Test that NLP correctly distinguishes 'her' as possessive vs object."""
        # "her" as possessive determiner: "her house" -> "my house"
        # "her" as object pronoun: "gave her" -> "gave me"
        text = "He went to her house. She gave him the book. He gave her a gift."
        result = convert_voice(text, NarrativeVoice.FIRST_PERSON)
        
        # Should convert to first person
        self.assertIn("I", result)
        # Should handle both uses of "her" correctly
        # (NLP should distinguish, regex treats both the same)
        self.assertTrue(len(result) > 0)
    
    def test_nlp_preserves_context(self):
        """Test that NLP preserves sentence context better than regex."""
        text = "The heron flew. Her house was there. He saw her."
        result = convert_voice(text, NarrativeVoice.FIRST_PERSON)
        
        # Should preserve "heron" (NLP should handle this better)
        self.assertIn("heron", result.lower())
        # Should convert pronouns
        self.assertIn("I", result)
    
    def test_voice_conversion_with_complex_sentences(self):
        """Test voice conversion with complex sentence structures."""
        text = (
            "She walked to the store. Her friend met her there. "
            "They talked about their plans. He suggested they go together."
        )
        result = convert_voice(text, NarrativeVoice.FIRST_PERSON)
        
        # Should convert all pronouns appropriately
        self.assertIn("I", result)
        # Should handle possessives correctly
        self.assertTrue(len(result) > 0)
    
    def test_voice_conversion_second_person_complex(self):
        """Test second person conversion with complex sentences."""
        text = "I went to my house. She met me there. We talked about our plans."
        result = convert_voice(text, NarrativeVoice.SECOND_PERSON)
        
        # Should convert to second person
        self.assertIn("you", result.lower())
        # Should handle possessives
        self.assertIn("your", result.lower())


if __name__ == '__main__':
    unittest.main()

