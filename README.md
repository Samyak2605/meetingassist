# 🎙️ Meeting Companion

An intelligent meeting analysis tool that transforms audio/video recordings into actionable insights using AI.

## ✨ Features

- **🎵 Audio Processing**: Supports multiple formats (MP3, WAV, MP4, AVI, MOV, M4A, FLAC)
- **📝 Transcription**: High-quality speech-to-text using OpenAI Whisper
- **👥 Speaker Diarization**: Identifies who spoke when (requires Hugging Face token)
- **🧠 AI Analysis**: Extracts key decisions, action items, and insights using GPT
- **📊 Sentiment Analysis**: Tracks emotional tone throughout the meeting
- **📈 Visualizations**: Interactive charts and graphs for meeting insights
- **💾 Export**: Save analysis results as JSON

## 📱 Usage

1. Upload an audio/video file (MP3, WAV, MP4, etc.)
2. Wait for processing (transcription may take a few minutes)
3. View results in the interactive dashboard:
   - Meeting summary and key decisions
   - Action items and follow-ups
   - Sentiment analysis and trends
   - Speaker statistics and insights

## 🔧 Configuration

## 📁 Project Structure

```
Meeting Companion/
├── app.py                    # Main Streamlit application
├── run_meeting_companion.py  # Auto-start script
├── start_app.sh             # Shell script launcher
├── requirements.txt         # Python dependencies
├── src/                     # Source code
│   ├── audio_processor.py   # Audio handling & transcription
│   ├── speaker_diarization.py # Speaker identification
│   ├── nlp_analyzer.py      # AI analysis & insights
│   ├── integrations.py      # External API integrations
│   └── utils.py             # Utility functions
├── data/                    # Analysis results storage
└── tests/                   # Test files
```

Made with ❤️ for better meeting insights