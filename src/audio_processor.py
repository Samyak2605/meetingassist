"""
Audio and video processing module for Meeting Companion.
Handles file upload, audio extraction, and transcription using Whisper.
"""

import os
import tempfile
import whisper
import librosa
import soundfile as sf
from moviepy.video.io.VideoFileClip import VideoFileClip
from pydub import AudioSegment
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class AudioProcessor:
    """Handles audio/video processing and transcription."""
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize the audio processor.
        
        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
        """
        self.model_size = model_size
        self.whisper_model = None
        self._load_model()
    
    def _load_model(self):
        """Load the Whisper model."""
        try:
            logger.info(f"Loading Whisper model: {self.model_size}")
            # Force CPU to avoid meta tensor issues and any accidental MPS/CUDA usage
            import torch
            os.environ["CUDA_VISIBLE_DEVICES"] = ""
            os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
            os.environ["TOKENIZERS_PARALLELISM"] = "false"

            # Ensure default device/tensor on CPU
            try:
                torch.set_default_device("cpu")
            except Exception:
                # set_default_device not available on some torch versions; ignore
                pass

            device = "cpu"

            # First attempt: CPU load with explicit dtype
            try:
                self.whisper_model = whisper.load_model(
                    self.model_size,
                    device=device,
                    download_root=None,
                    in_memory=False
                )
            except Exception as inner_e:
                # If we hit a meta-tensor error, try a very explicit CPU reload
                err_msg = str(inner_e).lower()
                if "meta tensor" in err_msg or "to_empty" in err_msg:
                    logger.warning("Meta tensor error detected; retrying Whisper load strictly on CPU with float32.")
                    # Best-effort cleanup
                    try:
                        import gc
                        gc.collect()
                        torch.cuda.empty_cache() if torch.cuda.is_available() else None
                    except Exception:
                        pass
                    # Retry
                    self.whisper_model = whisper.load_model(
                        self.model_size,
                        device="cpu"
                    )
                else:
                    raise
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise
    
    def extract_audio_from_video(self, video_path: str, output_path: str = None) -> str:
        """
        Extract audio from video file.
        
        Args:
            video_path: Path to video file
            output_path: Output path for audio file (optional)
            
        Returns:
            Path to extracted audio file
        """
        try:
            if output_path is None:
                output_path = tempfile.mktemp(suffix=".wav")
            
            logger.info(f"Extracting audio from video: {video_path}")
            video = VideoFileClip(video_path)
            audio = video.audio
            audio.write_audiofile(output_path, verbose=False, logger=None)
            audio.close()
            video.close()
            
            logger.info(f"Audio extracted to: {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Failed to extract audio from video: {e}")
            raise
    
    def convert_audio_format(self, input_path: str, output_format: str = "wav") -> str:
        """
        Convert audio file to specified format.
        
        Args:
            input_path: Path to input audio file
            output_format: Target format (wav, mp3, etc.)
            
        Returns:
            Path to converted audio file
        """
        try:
            output_path = tempfile.mktemp(suffix=f".{output_format}")
            
            logger.info(f"Converting audio format: {input_path} -> {output_path}")
            audio = AudioSegment.from_file(input_path)
            audio.export(output_path, format=output_format)
            
            logger.info(f"Audio converted to: {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Failed to convert audio format: {e}")
            raise
    
    def transcribe_audio(self, audio_path: str, language: str = None) -> Dict:
        """
        Transcribe audio file using Whisper.
        
        Args:
            audio_path: Path to audio file
            language: Language code (optional, auto-detect if None)
            
        Returns:
            Dictionary containing transcription results
        """
        try:
            logger.info(f"Transcribing audio: {audio_path}")
            
            # Load audio with librosa for better processing
            audio_data, sample_rate = librosa.load(audio_path, sr=16000)
            
            # Transcribe using Whisper
            result = self.whisper_model.transcribe(
                audio_data,
                language=language,
                fp16=False
            )
            
            # Process segments for better structure
            segments = []
            for segment in result.get("segments", []):
                segments.append({
                    "start": segment["start"],
                    "end": segment["end"],
                    "text": segment["text"].strip(),
                    "confidence": segment.get("no_speech_prob", 0)
                })
            
            transcription_result = {
                "text": result["text"].strip(),
                "language": result.get("language", "unknown"),
                "segments": segments,
                "duration": len(audio_data) / sample_rate
            }
            
            logger.info(f"Transcription completed. Duration: {transcription_result['duration']:.2f}s")
            return transcription_result
            
        except Exception as e:
            logger.error(f"Failed to transcribe audio: {e}")
            raise
    
    def process_meeting_file(self, file_path: str, language: str = None) -> Dict:
        """
        Process a meeting file (audio or video) and return transcription.
        
        Args:
            file_path: Path to meeting file
            language: Language code (optional)
            
        Returns:
            Dictionary containing transcription and metadata
        """
        try:
            logger.info(f"Processing meeting file: {file_path}")
            
            # Determine file type
            file_ext = os.path.splitext(file_path)[1].lower()
            audio_path = file_path
            
            # Extract audio from video if needed
            if file_ext in ['.mp4', '.avi', '.mov', '.mkv']:
                audio_path = self.extract_audio_from_video(file_path)
            
            # Convert to WAV for better processing
            if file_ext not in ['.wav']:
                audio_path = self.convert_audio_format(audio_path, "wav")
            
            # Transcribe audio
            transcription = self.transcribe_audio(audio_path, language)
            
            # Add file metadata
            transcription["file_path"] = file_path
            transcription["file_type"] = file_ext
            transcription["processed_audio_path"] = audio_path
            
            logger.info("Meeting file processed successfully")
            return transcription
            
        except Exception as e:
            logger.error(f"Failed to process meeting file: {e}")
            raise
    
    def cleanup_temp_files(self, *file_paths):
        """Clean up temporary files."""
        for file_path in file_paths:
            try:
                if file_path and os.path.exists(file_path):
                    os.remove(file_path)
                    logger.info(f"Cleaned up temp file: {file_path}")
            except Exception as e:
                logger.warning(f"Failed to clean up temp file {file_path}: {e}")
