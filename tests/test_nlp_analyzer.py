"""
Tests for NLP analyzer module.
"""

import unittest
import os
from unittest.mock import patch, MagicMock

# Add src to path
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from nlp_analyzer import NLPAnalyzer

class TestNLPAnalyzer(unittest.TestCase):
    """Test cases for NLPAnalyzer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.analyzer = NLPAnalyzer()
    
    def test_initialization(self):
        """Test NLPAnalyzer initialization."""
        self.assertIsNotNone(self.analyzer)
    
    def test_analyze_sentiment(self):
        """Test sentiment analysis."""
        # Test positive text
        positive_text = "This is a great meeting! I'm very happy with the results."
        sentiment = self.analyzer.analyze_sentiment(positive_text)
        self.assertIn("overall", sentiment)
        
        # Test negative text
        negative_text = "This is terrible. I'm very disappointed with the outcome."
        sentiment = self.analyzer.analyze_sentiment(negative_text)
        self.assertIn("overall", sentiment)
    
    def test_extract_keywords(self):
        """Test keyword extraction."""
        text = "We discussed the project timeline, budget allocation, and team resources."
        keywords = self.analyzer.extract_keywords(text, max_keywords=5)
        
        self.assertIsInstance(keywords, list)
        self.assertLessEqual(len(keywords), 5)
    
    def test_analyze_speaker_sentiment(self):
        """Test speaker sentiment analysis."""
        segments = [
            {
                "speaker": "Speaker_1",
                "text": "This is great!",
                "start": 0,
                "end": 2
            },
            {
                "speaker": "Speaker_2", 
                "text": "I disagree with this approach.",
                "start": 2,
                "end": 4
            }
        ]
        
        result = self.analyzer.analyze_speaker_sentiment(segments)
        
        self.assertIsInstance(result, dict)
        self.assertIn("Speaker_1", result)
        self.assertIn("Speaker_2", result)
    
    @patch('openai.ChatCompletion.create')
    def test_analyze_with_gpt4(self, mock_openai):
        """Test GPT-4 analysis."""
        # Mock OpenAI response
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = '{"summary": "Test summary"}'
        mock_openai.return_value = mock_response
        
        # Set API key
        self.analyzer.openai_api_key = "test_key"
        
        result = self.analyzer.analyze_with_gpt4("Test transcript")
        
        self.assertIsInstance(result, dict)
        mock_openai.assert_called_once()

if __name__ == '__main__':
    unittest.main()

