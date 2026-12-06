"""
Unit tests for text_utils module.
Tests template formatting and error handling.
"""
import unittest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.text_utils import format_template, remove_em_dashes


class TestFormatTemplate(unittest.TestCase):
    """Test format_template function."""
    
    def test_format_template_basic(self):
        """Test basic template formatting."""
        template = "Hello {name}, you are {age} years old."
        defaults = {"name": "World", "age": 0}
        result = format_template(template, defaults, name="Alice", age=25)
        self.assertEqual(result, "Hello Alice, you are 25 years old.")
    
    def test_format_template_with_defaults(self):
        """Test template formatting with defaults."""
        template = "Hello {name}, you are {age} years old."
        defaults = {"name": "World", "age": 0}
        result = format_template(template, defaults)
        self.assertEqual(result, "Hello World, you are 0 years old.")
    
    def test_format_template_missing_key(self):
        """Test template formatting with missing key."""
        template = "Hello {name}, you are {age} years old."
        defaults = {"name": "World"}
        result = format_template(template, defaults)
        # Should use placeholder for missing key
        self.assertIn("Hello", result)
        self.assertIn("World", result)
    
    def test_format_template_invalid_format_specifier(self):
        """Test template formatting with invalid format specifier."""
        template = "The value is {value:.2f}"
        defaults = {"value": "not a number"}
        result = format_template(template, defaults)
        # Should return template or handle error gracefully
        self.assertIsInstance(result, str)
        # Should not crash
    
    def test_format_template_type_mismatch(self):
        """Test template formatting with type mismatch."""
        template = "Count: {count:d}"
        defaults = {"count": "not an integer"}
        result = format_template(template, defaults)
        # Should handle error gracefully
        self.assertIsInstance(result, str)
    
    def test_format_template_unbalanced_braces(self):
        """Test template formatting with unbalanced braces."""
        template = "Hello {name, you are {age} years old."
        defaults = {"name": "World", "age": 25}
        result = format_template(template, defaults)
        # Should handle error gracefully
        self.assertIsInstance(result, str)
    
    def test_format_template_empty_template(self):
        """Test template formatting with empty template."""
        template = ""
        defaults = {}
        result = format_template(template, defaults)
        self.assertEqual(result, "")
    
    def test_format_template_no_placeholders(self):
        """Test template formatting with no placeholders."""
        template = "Hello World"
        defaults = {}
        result = format_template(template, defaults)
        self.assertEqual(result, "Hello World")


class TestRemoveEmDashes(unittest.TestCase):
    """Generated prose must not keep em dashes."""

    def test_replaces_em_dash_with_comma(self):
        result = remove_em_dashes("She waited—then she left. A door — a verdict.")
        self.assertNotIn("\u2014", result)
        self.assertEqual(result, "She waited, then she left. A door, a verdict.")

    def test_keeps_paragraph_breaks(self):
        result = remove_em_dashes("First line—still here.\n\nSecond—line.")
        self.assertEqual(result, "First line, still here.\n\nSecond, line.")


if __name__ == '__main__':
    unittest.main()

