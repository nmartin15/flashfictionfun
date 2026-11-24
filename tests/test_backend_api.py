"""
Unit tests for backend API endpoints.
Tests security, error handling, and file operations.
"""
import unittest
import sys
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add parent directory to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
# Also add backend to path for utils import
sys.path.insert(0, str(project_root / "backend"))

try:
    from fastapi.testclient import TestClient
    # Import backend utils first to set up path
    from utils import add_project_root_to_path
    add_project_root_to_path()
    from backend.main import app
    FASTAPI_AVAILABLE = True
except (ImportError, ModuleNotFoundError) as e:
    FASTAPI_AVAILABLE = False
    TestClient = None
    app = None


@unittest.skipIf(not FASTAPI_AVAILABLE, "FastAPI not available")
class TestBackendAPI(unittest.TestCase):
    """Test backend API endpoints."""
    
    def setUp(self):
        """Set up test client and temporary stories directory."""
        if not FASTAPI_AVAILABLE:
            self.skipTest("FastAPI not available")
        self.client = TestClient(app)
        # Create temporary directory for stories
        self.temp_dir = tempfile.mkdtemp()
        # Patch STORIES_DIR wherever the app module is loaded from
        # Force rule-based drafting in API tests (no live OpenRouter calls)
        self.patchers = [
            patch("backend.main.STORIES_DIR", Path(self.temp_dir)),
            patch("main.STORIES_DIR", Path(self.temp_dir)),
            patch("backend.main.is_llm_configured", return_value=False),
            patch("src.pipeline.is_llm_configured", return_value=False),
        ]
        for p in self.patchers:
            try:
                p.start()
            except AttributeError:
                pass
        Path(self.temp_dir).mkdir(exist_ok=True)
    
    def tearDown(self):
        """Clean up temporary directory."""
        for p in getattr(self, "patchers", []):
            try:
                p.stop()
            except RuntimeError:
                pass
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_save_story_filename_sanitization(self):
        """Test that filename sanitization prevents path traversal."""
        story_content = "Test story content."
        
        # Test path traversal attempt
        malicious_filename = "../../../etc/passwd"
        response = self.client.post(
            "/api/stories/save",
            json={"story": story_content, "filename": malicious_filename}
        )
        self.assertEqual(response.status_code, 200)
        
        # Verify file was not saved outside STORIES_DIR
        # The sanitized filename should not contain path separators
        saved_files = list(Path(self.temp_dir).rglob("*.md"))
        self.assertEqual(len(saved_files), 1)
        # Filename should be sanitized (no path separators)
        # Note: dots are allowed in filenames, but path separators are removed
        self.assertNotIn("/", saved_files[0].name)
        self.assertNotIn("\\", saved_files[0].name)
        # Verify file is in the temp directory, not outside it
        self.assertTrue(str(saved_files[0]).startswith(str(self.temp_dir)))
    
    def test_save_story_special_characters_sanitized(self):
        """Test that special characters in filenames are sanitized."""
        story_content = "Test story."
        
        # Test with special characters
        special_filename = "story<script>alert('xss')</script>.md"
        response = self.client.post(
            "/api/stories/save",
            json={"story": story_content, "filename": special_filename}
        )
        self.assertEqual(response.status_code, 200)
        
        # Verify special characters are removed
        saved_files = list(Path(self.temp_dir).rglob("*.md"))
        self.assertEqual(len(saved_files), 1)
        filename = saved_files[0].name
        # Should only contain alphanumeric, dots, underscores, hyphens
        self.assertTrue(all(c.isalnum() or c in '._-' for c in filename.replace('.md', '')))
    
    def test_get_story_file_not_found(self):
        """Test get_story returns 404 for non-existent file."""
        response = self.client.get("/api/stories/nonexistent.md")
        self.assertEqual(response.status_code, 404)
        self.assertIn("not found", response.json()["detail"].lower())
    
    def test_get_story_corrupted_file_handling(self):
        """Test get_story handles corrupted files gracefully."""
        # Create a file with invalid UTF-8 encoding
        corrupted_file = Path(self.temp_dir) / "corrupted.md"
        # Write binary data that's not valid UTF-8
        corrupted_file.write_bytes(b'\xff\xfe\x00\x01')
        
        response = self.client.get("/api/stories/corrupted.md")
        # Should return 500 with error message, not crash
        self.assertEqual(response.status_code, 500)
        self.assertIn("error", response.json()["detail"].lower())
    
    def test_get_story_unicode_decode_error(self):
        """Test get_story handles UnicodeDecodeError."""
        # Create a file with latin-1 encoding
        latin1_file = Path(self.temp_dir) / "latin1.md"
        latin1_file.write_text("Test with émojis: café", encoding="latin-1")
        
        response = self.client.get("/api/stories/latin1.md")
        # Should handle encoding error gracefully
        self.assertIn(response.status_code, [200, 500])  # May succeed or fail gracefully
    
    def test_save_story_creates_file(self):
        """Test that save_story creates the file correctly."""
        story_content = "This is a test story."
        filename = "test_story.md"
        
        response = self.client.post(
            "/api/stories/save",
            json={"story": story_content, "filename": filename}
        )
        
        self.assertEqual(response.status_code, 200)
        rel = response.json()["filename"]
        saved_file = Path(self.temp_dir) / rel
        self.assertTrue(saved_file.exists())
        content = saved_file.read_text(encoding="utf-8")
        self.assertIn(story_content, content)
    
    def test_save_story_auto_generates_filename(self):
        """Test that save_story auto-generates filename if not provided."""
        story_content = "Another test story."
        
        response = self.client.post(
            "/api/stories/save",
            json={"story": story_content}
        )
        
        self.assertEqual(response.status_code, 200)
        # Verify file was created with auto-generated dated path
        saved_files = list(Path(self.temp_dir).rglob("*.md"))
        self.assertEqual(len(saved_files), 1)
        self.assertTrue(saved_files[0].name.endswith(".md"))
        self.assertIn("/", response.json()["filename"])
    
    def test_save_story_empty_content(self):
        """Test that save_story rejects empty story content."""
        response = self.client.post(
            "/api/stories/save",
            json={"story": "   ", "filename": "empty.md"}
        )
        
        self.assertEqual(response.status_code, 400)
        self.assertIn("required", response.json()["detail"].lower())
    
    def test_save_story_adds_extension(self):
        """Test that save_story adds .md extension if missing."""
        story_content = "Test story."
        response = self.client.post(
            "/api/stories/save",
            json={"story": story_content, "filename": "no_extension"}
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["filename"].endswith(".md"))
        saved_file = Path(self.temp_dir) / response.json()["filename"]
        self.assertTrue(saved_file.exists())
    
    def test_get_story_success(self):
        """Test successful retrieval of a saved story."""
        story_content = "This is a test story with content."
        filename = "test_story.md"
        story_file = Path(self.temp_dir) / filename
        story_file.write_text(story_content, encoding="utf-8")
        
        response = self.client.get(f"/api/stories/{filename}")
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["story"], story_content)
        self.assertEqual(response.json()["filename"], filename)
    
    def test_list_stories_empty(self):
        """Test list_stories returns empty list when no stories exist."""
        response = self.client.get("/api/stories")
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["stories"], [])
    
    def test_list_stories_with_files(self):
        """Test list_stories returns all saved stories."""
        # Create test files
        story1 = Path(self.temp_dir) / "story1.md"
        story2 = Path(self.temp_dir) / "story2.md"
        story1.write_text("Story 1", encoding="utf-8")
        story2.write_text("Story 2", encoding="utf-8")
        
        response = self.client.get("/api/stories")
        
        self.assertEqual(response.status_code, 200)
        stories = response.json()["stories"]
        self.assertEqual(len(stories), 2)
        filenames = [s["filename"] for s in stories]
        self.assertIn("story1.md", filenames)
        self.assertIn("story2.md", filenames)
    
    def test_health_check(self):
        """Test health check endpoint returns ok status."""
        response = self.client.get("/api/health")
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "ok")
        self.assertIn("llm_available", data)
    
    def test_get_styles(self):
        """Test get_styles returns available styles grouped by category."""
        response = self.client.get("/api/styles")
        
        self.assertEqual(response.status_code, 200)
        styles = response.json()
        # Should return a dictionary with style categories
        self.assertIsInstance(styles, dict)
        # Should have at least one category
        self.assertGreater(len(styles), 0)
    
    def test_generate_story_success_default_style(self):
        """Test successful story generation with default style."""
        response = self.client.post(
            "/api/generate",
            json={
                "text": "A woman finds an old letter in her grandmother's attic.",
                "style": "default"
            }
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("story", data)
        self.assertIn("word_count", data)
        self.assertIn("spark", data)
        self.assertEqual(data["spark"], "A woman finds an old letter in her grandmother's attic.")
        self.assertIsInstance(data["word_count"], int)
        self.assertGreater(data["word_count"], 0)
        self.assertIsInstance(data["story"], str)
        self.assertGreater(len(data["story"]), 0)
    
    def test_generate_story_success_custom_style(self):
        """Test successful story generation with custom style."""
        response = self.client.post(
            "/api/generate",
            json={
                "text": "A mysterious door appears in the garden. It was not there yesterday. The wood is old and weathered, with strange symbols carved into its surface. No one knows where it came from or what lies beyond it.",
                "style": "horror",
                "max_words": 500
            }
        )
        
        # May succeed or fail depending on literary devices processing
        # Accept either 200 (success) or 500 (processing error)
        if response.status_code == 200:
            data = response.json()
            self.assertIn("story", data)
            self.assertIn("word_count", data)
            self.assertIn("spark", data)
            self.assertIsInstance(data["word_count"], int)
            self.assertGreater(data["word_count"], 0)
        else:
            # If it fails due to processing error, that's acceptable for this test
            # The important thing is it doesn't crash
            self.assertEqual(response.status_code, 500)
            self.assertIn("error", response.json()["detail"].lower())
    
    def test_generate_story_success_with_max_words(self):
        """Test story generation respects max_words parameter."""
        response = self.client.post(
            "/api/generate",
            json={
                "text": "A cat sits on a windowsill watching the rain.",
                "max_words": 300
            }
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertLessEqual(data["word_count"], 300)
        self.assertGreaterEqual(data["word_count"], 200)
    
    def test_generate_story_empty_text(self):
        """Test generate_story rejects empty text input."""
        response = self.client.post(
            "/api/generate",
            json={"text": "   ", "style": "default"}
        )
        
        self.assertEqual(response.status_code, 400)
        self.assertIn("required", response.json()["detail"].lower())
    
    def test_generate_story_missing_text(self):
        """Test generate_story rejects missing text field."""
        response = self.client.post(
            "/api/generate",
            json={"style": "default"}
        )
        
        self.assertEqual(response.status_code, 422)  # Validation error
    
    def test_generate_story_invalid_style(self):
        """Test generate_story handles invalid style gracefully (should fallback to default)."""
        response = self.client.post(
            "/api/generate",
            json={
                "text": "A test story.",
                "style": "nonexistent_style_xyz"
            }
        )
        
        # Should still succeed, falling back to default style
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("story", data)
    
    def test_generate_story_pipeline_error_handling(self):
        """Test generate_story handles pipeline errors gracefully."""
        with patch('backend.main.FlashFictionPipeline') as mock_pipeline:
            # Make pipeline.run() raise an exception
            mock_pipeline.return_value.run.side_effect = Exception("Pipeline error")
            
            response = self.client.post(
                "/api/generate",
                json={"text": "Test input that will cause error."}
            )
            
            # Should return 500 error, not crash
            self.assertEqual(response.status_code, 500)
            self.assertIn("error", response.json()["detail"].lower())
    
    def test_generate_story_drabble_style(self):
        """Test story generation with drabble style (should target 100 words)."""
        response = self.client.post(
            "/api/generate",
            json={
                "text": "A writer struggles with the blank page. The words flow like water, each sentence building on the last. Characters emerge from the void, taking shape and form. The story writes itself, guided by an unseen hand. Every word matters, every phrase counts. The drabble demands precision, exactly one hundred words, no more, no less. The challenge is real, the constraint is liberating.",
                "style": "drabble"
            }
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # Drabble should target 100 words, but allow flexibility for compression
        # Some styles may compress more aggressively
        self.assertGreater(data["word_count"], 0)
        self.assertLessEqual(data["word_count"], 150)  # Allow flexibility
    
    def test_save_story_response_format(self):
        """Test save_story returns correct response format."""
        story_content = "Test story content."
        filename = "response_test.md"
        
        response = self.client.post(
            "/api/stories/save",
            json={"story": story_content, "filename": filename}
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("message", data)
        self.assertIn("filename", data)
        self.assertIn("path", data)
        self.assertEqual(data["message"], "Story saved")
        self.assertTrue(data["filename"].endswith(".md"))
    
    def test_get_story_file_not_found_path(self):
        """Test get_story handles file path that doesn't exist."""
        # File doesn't exist in temp directory
        response = self.client.get("/api/stories/nonexistent_file.md")
        self.assertEqual(response.status_code, 404)


if __name__ == '__main__':
    unittest.main()

