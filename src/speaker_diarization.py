"""
Speaker diarization module for Meeting Companion.
Identifies and separates different speakers in audio.
"""

import os
import tempfile
import numpy as np
from typing import Dict, List, Tuple
import logging
from pyannote.audio import Pipeline
import torch

logger = logging.getLogger(__name__)

class SpeakerDiarizer:
    """Handles speaker diarization using pyannote.audio."""
    
    def __init__(self, hf_token: str = None):
        """
        Initialize the speaker diarizer.
        
        Args:
            hf_token: Hugging Face token for accessing pre-trained models
        """
        self.hf_token = hf_token
        self.pipeline = None
        self._load_pipeline()
    
    def _load_pipeline(self):
        """Load the diarization pipeline."""
        try:
            logger.info("Loading speaker diarization pipeline")
            
            # Use a lightweight model for better performance
            self.pipeline = Pipeline.from_pretrained(
                "pyannote/speaker-diarization-3.1",
                token=self.hf_token
            )
            
            # Move to GPU if available
            if torch.cuda.is_available():
                self.pipeline = self.pipeline.to(torch.device("cuda"))
                logger.info("Pipeline loaded on GPU")
            else:
                logger.info("Pipeline loaded on CPU")
                
        except Exception as e:
            logger.error(f"Failed to load diarization pipeline: {e}")
            # Fallback to a simpler approach
            self.pipeline = None
    
    def diarize_speakers(self, audio_path: str) -> List[Dict]:
        """
        Perform speaker diarization on audio file.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            List of speaker segments with timestamps
        """
        try:
            if self.pipeline is None:
                logger.warning("Diarization pipeline not available, returning empty segments")
                return []
            
            logger.info(f"Performing speaker diarization on: {audio_path}")
            
            # Run diarization
            diarization = self.pipeline(audio_path)
            
            # Convert to our format
            segments = []
            for turn, _, speaker in diarization.itertracks(yield_label=True):
                segments.append({
                    "start": turn.start,
                    "end": turn.end,
                    "speaker": speaker,
                    "duration": turn.end - turn.start
                })
            
            # Sort by start time
            segments.sort(key=lambda x: x["start"])
            
            logger.info(f"Diarization completed. Found {len(segments)} segments from {len(set(s['speaker'] for s in segments))} speakers")
            return segments
            
        except Exception as e:
            logger.error(f"Failed to perform speaker diarization: {e}")
            return []
    
    def combine_with_transcription(self, transcription_segments: List[Dict], 
                                 diarization_segments: List[Dict]) -> List[Dict]:
        """
        Combine transcription segments with speaker diarization.
        
        Args:
            transcription_segments: Segments from transcription
            diarization_segments: Segments from diarization
            
        Returns:
            Combined segments with speaker information
        """
        try:
            logger.info("Combining transcription with speaker diarization")
            
            combined_segments = []
            
            for trans_segment in transcription_segments:
                # Find overlapping diarization segment
                speaker = "Unknown"
                for diar_segment in diarization_segments:
                    # Check for overlap
                    if (trans_segment["start"] >= diar_segment["start"] and 
                        trans_segment["start"] < diar_segment["end"]):
                        speaker = diar_segment["speaker"]
                        break
                
                combined_segment = {
                    "start": trans_segment["start"],
                    "end": trans_segment["end"],
                    "text": trans_segment["text"],
                    "speaker": speaker,
                    "confidence": trans_segment.get("confidence", 0)
                }
                combined_segments.append(combined_segment)
            
            logger.info(f"Combined {len(combined_segments)} segments with speaker information")
            return combined_segments
            
        except Exception as e:
            logger.error(f"Failed to combine transcription with diarization: {e}")
            return transcription_segments  # Return original segments if combination fails
    
    def get_speaker_statistics(self, segments: List[Dict]) -> Dict:
        """
        Calculate speaker statistics from segments.
        
        Args:
            segments: List of segments with speaker information
            
        Returns:
            Dictionary with speaker statistics
        """
        try:
            speaker_stats = {}
            
            for segment in segments:
                speaker = segment.get("speaker", "Unknown")
                duration = segment.get("end", 0) - segment.get("start", 0)
                
                if speaker not in speaker_stats:
                    speaker_stats[speaker] = {
                        "total_duration": 0,
                        "segment_count": 0,
                        "total_words": 0
                    }
                
                speaker_stats[speaker]["total_duration"] += duration
                speaker_stats[speaker]["segment_count"] += 1
                speaker_stats[speaker]["total_words"] += len(segment.get("text", "").split())
            
            # Calculate percentages
            total_duration = sum(stats["total_duration"] for stats in speaker_stats.values())
            
            for speaker, stats in speaker_stats.items():
                stats["percentage"] = (stats["total_duration"] / total_duration * 100) if total_duration > 0 else 0
                stats["average_segment_duration"] = stats["total_duration"] / stats["segment_count"] if stats["segment_count"] > 0 else 0
            
            logger.info(f"Calculated statistics for {len(speaker_stats)} speakers")
            return speaker_stats
            
        except Exception as e:
            logger.error(f"Failed to calculate speaker statistics: {e}")
            return {}

