"""
Utility functions for Meeting Companion.
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import hashlib

logger = logging.getLogger(__name__)

def setup_logging(level: str = "INFO") -> None:
    """Setup logging configuration."""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('meeting_companion.log')
        ]
    )

def load_config() -> Dict[str, Any]:
    """Load configuration from environment variables."""
    config = {
        "openai_api_key": os.getenv("OPENAI_API_KEY"),
        "google_credentials_file": os.getenv("GOOGLE_CREDENTIALS_FILE"),
        "google_token_file": os.getenv("GOOGLE_TOKEN_FILE", "token.json"),
        "notion_api_key": os.getenv("NOTION_API_KEY"),
        "notion_database_id": os.getenv("NOTION_DATABASE_ID"),
        "assemblyai_api_key": os.getenv("ASSEMBLYAI_API_KEY"),
        "debug": os.getenv("DEBUG", "False").lower() == "true",
        "host": os.getenv("HOST", "0.0.0.0"),
        "port": int(os.getenv("PORT", "8501"))
    }
    return config

def save_analysis_result(result: Dict, file_path: str) -> bool:
    """Save analysis result to file."""
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        logger.info(f"Analysis result saved to: {file_path}")
        return True
    except Exception as e:
        logger.error(f"Failed to save analysis result: {e}")
        return False

def load_analysis_result(file_path: str) -> Optional[Dict]:
    """Load analysis result from file."""
    try:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                result = json.load(f)
            logger.info(f"Analysis result loaded from: {file_path}")
            return result
    except Exception as e:
        logger.error(f"Failed to load analysis result: {e}")
    return None

def generate_file_hash(file_path: str) -> str:
    """Generate MD5 hash of file."""
    try:
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except Exception as e:
        logger.error(f"Failed to generate file hash: {e}")
        return ""

def format_duration(seconds: float) -> str:
    """Format duration in seconds to human readable format."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f}m"
    else:
        hours = seconds / 3600
        return f"{hours:.1f}h"

def format_timestamp(seconds: float) -> str:
    """Format timestamp in seconds to MM:SS format."""
    minutes = int(seconds // 60)
    seconds = int(seconds % 60)
    return f"{minutes:02d}:{seconds:02d}"

def clean_text(text: str) -> str:
    """Clean and normalize text."""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = " ".join(text.split())
    
    # Remove common transcription artifacts
    text = text.replace("[inaudible]", "")
    text = text.replace("[music]", "")
    text = text.replace("[applause]", "")
    
    return text.strip()

def validate_file_type(file_path: str) -> bool:
    """Validate if file type is supported."""
    supported_extensions = {'.mp3', '.wav', '.mp4', '.avi', '.mov', '.mkv', '.m4a', '.flac'}
    file_ext = os.path.splitext(file_path)[1].lower()
    return file_ext in supported_extensions

def get_file_size_mb(file_path: str) -> float:
    """Get file size in MB."""
    try:
        size_bytes = os.path.getsize(file_path)
        return size_bytes / (1024 * 1024)
    except Exception:
        return 0.0

def create_temp_file(suffix: str = ".tmp") -> str:
    """Create a temporary file and return its path."""
    import tempfile
    return tempfile.mktemp(suffix=suffix)

def ensure_directory(path: str) -> None:
    """Ensure directory exists."""
    os.makedirs(path, exist_ok=True)

def get_timestamp() -> str:
    """Get current timestamp as ISO string."""
    return datetime.now().isoformat()

def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to maximum length."""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."

def merge_dicts(*dicts: Dict) -> Dict:
    """Merge multiple dictionaries."""
    result = {}
    for d in dicts:
        result.update(d)
    return result

def safe_get(dictionary: Dict, key: str, default: Any = None) -> Any:
    """Safely get value from dictionary."""
    return dictionary.get(key, default) if dictionary else default

def is_valid_email(email: str) -> bool:
    """Check if email address is valid."""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def extract_emails_from_text(text: str) -> List[str]:
    """Extract email addresses from text."""
    import re
    pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return re.findall(pattern, text)

def format_speaker_name(speaker: str) -> str:
    """Format speaker name for display."""
    if not speaker or speaker == "Unknown":
        return "Unknown Speaker"
    return speaker.replace("SPEAKER_", "Speaker ")

def calculate_speaking_time_percentage(speaker_stats: Dict, total_duration: float) -> Dict:
    """Calculate speaking time percentage for each speaker."""
    for speaker, stats in speaker_stats.items():
        if total_duration > 0:
            stats["percentage"] = (stats["total_duration"] / total_duration) * 100
        else:
            stats["percentage"] = 0
    return speaker_stats

def get_sentiment_color(sentiment: str) -> str:
    """Get color code for sentiment."""
    sentiment_colors = {
        "positive": "#28a745",
        "negative": "#dc3545", 
        "neutral": "#6c757d"
    }
    return sentiment_colors.get(sentiment.lower(), "#6c757d")

def format_priority(priority: str) -> str:
    """Format priority level."""
    priority_map = {
        "high": "🔴 High",
        "medium": "🟡 Medium", 
        "low": "🟢 Low"
    }
    return priority_map.get(priority.lower(), "🟡 Medium")

