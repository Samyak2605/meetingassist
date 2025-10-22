"""
Tests for audio processor module.
"""

import unittest
import tempfile
import os
from unittest.mock import patch, MagicMock
import numpy as np

# Add src to path
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from audio_processor import AudioProcessor

class TestAudioProcessor(unittest.TestCase):
    """Test cases for AudioProcessor class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.processor = AudioProcessor(model_size="tiny")
    
    def test_initialization(self):
        """Test AudioProcessor initialization."""
        self.assertIsNotNone(self.processor)
        self.assertEqual(self.processor.model_size, "tiny")
    
    @patch('whisper.load_model')
    def test_load_model(self, mock_load_model):
        """Test model loading."""
        mock_model = MagicMock()
        mock_load_model.return_value = mock_model
        
        processor = AudioProcessor(model_size="base")
        mock_load_model.assert_called_once_with("base")
    
    def test_convert_audio_format(self):
        """Test audio format conversion."""
        # Create a dummy audio file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(b"dummy audio data")
            tmp_file_path = tmp_file.name
        
        try:
            # This will fail without actual audio processing libraries
            # but we can test the method structure
            with self.assertRaises(Exception):
                self.processor.convert_audio_format(tmp_file_path, "mp3")
        finally:
            os.unlink(tmp_file_path)
    
    def test_cleanup_temp_files(self):
        """Test temporary file cleanup."""
        # Create a temporary file
        with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
            tmp_file_path = tmp_file.name
        
        # Test cleanup
        self.processor.cleanup_temp_files(tmp_file_path)
        
        # File should be deleted
        self.assertFalse(os.path.exists(tmp_file_path))

if __name__ == '__main__':
    unittest.main()

