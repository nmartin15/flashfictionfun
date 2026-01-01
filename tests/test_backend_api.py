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
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from fastapi.testclient import TestClient
    from backend.main import app
    FASTAPI_AVAILABLE = True
except ImportError:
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
        # Patch STORIES_DIR to use temp directory
        self.patcher = patch('backend.main.STORIES_DIR', Path(self.temp_dir))
        self.patcher.start()
        # Ensure directory exists
        Path(self.temp_dir).mkdir(exist_ok=True)
    
    def tearDown(self):
        """Clean up temporary directory."""
        self.patcher.stop()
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
        saved_files = list(Path(self.temp_dir).glob("*.md"))
        self.assertEqual(len(saved_files), 1)
        # Filename should be sanitized (no path separators)
        self.assertNotIn("..", saved_files[0].name)
        self.assertNotIn("/", saved_files[0].name)
        self.assertNotIn("\\", saved_files[0].name)
    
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
        saved_files = list(Path(self.temp_dir).glob("*.md"))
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
        # Verify file was created
        saved_file = Path(self.temp_dir) / filename
        self.assertTrue(saved_file.exists())
        self.assertEqual(saved_file.read_text(encoding="utf-8"), story_content)
    
    def test_save_story_auto_generates_filename(self):
        """Test that save_story auto-generates filename if not provided."""
        story_content = "Another test story."
        
        response = self.client.post(
            "/api/stories/save",
            json={"story": story_content}
        )
        
        self.assertEqual(response.status_code, 200)
        # Verify file was created with auto-generated name
        saved_files = list(Path(self.temp_dir).glob("*.md"))
        self.assertEqual(len(saved_files), 1)
        self.assertTrue(saved_files[0].name.startswith("story_"))


if __name__ == '__main__':
    unittest.main()

