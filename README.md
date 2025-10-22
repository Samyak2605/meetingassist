# Meeting Companion 🎤

Transform any recorded or live meeting into actionable intelligence with AI-powered analysis.

## ✨ Features

- 🎤 **Audio/Video Processing**: Extract transcripts from any audio/video format (.mp3, .wav, .mp4, .avi, .mov, .mkv, .m4a, .flac)
- 👥 **Speaker Diarization**: Identify and separate different speakers using advanced AI
- 🧠 **AI Analysis**: Extract decisions, tasks, concerns, and follow-ups using GPT-3.5/GPT-4
- 😊 **Sentiment Analysis**: Track emotion trends per speaker with confidence scores
- 📊 **Interactive Dashboard**: Beautiful Streamlit interface with real-time visualizations
- 📅 **Calendar Integration**: Auto-sync meeting insights with Google Calendar
- 📝 **Notion Integration**: Store meeting notes and action items in Notion
- 🔄 **Real-time Processing**: Live meeting analysis and transcription
- 📈 **Analytics**: Comprehensive meeting analytics and insights

## 🚀 Quick Start

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/meeting-companion.git
   cd meeting-companion
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   ```bash
   cp env.example .env
   # Edit .env with your API keys (see API Keys section below)
   ```

4. **Run the application**:
   ```bash
   streamlit run app.py
   ```

5. **Open your browser** and go to `http://localhost:8502`

## 🔑 API Keys Required

### Required
- **OpenAI API Key**: For GPT-3.5/GPT-4 analysis and transcript processing
  - Get it from: https://platform.openai.com/api-keys

### Optional
- **Hugging Face Token**: For speaker diarization (if you want to identify different speakers)
  - Get it from: https://huggingface.co/settings/tokens
- **Google Calendar API**: For calendar integration
  - Set up at: https://console.cloud.google.com/
- **Notion API Key**: For storing meeting notes
  - Get it from: https://www.notion.so/my-integrations

## 📁 Project Structure

```
meeting-companion/
├── app.py                    # Main Streamlit application
├── run.py                    # Application runner script
├── requirements.txt          # Python dependencies
├── env.example              # Environment variables template
├── Dockerfile               # Docker configuration
├── docker-compose.yml       # Docker Compose setup
├── README.md                # This file
├── DEPLOYMENT.md            # Deployment instructions
├── src/
│   ├── __init__.py
│   ├── audio_processor.py   # Audio/video processing with Whisper
│   ├── nlp_analyzer.py      # NLP and sentiment analysis
│   ├── speaker_diarization.py # Speaker identification
│   ├── integrations.py      # Calendar and Notion APIs
│   └── utils.py             # Utility functions
├── data/                    # Temporary file storage (gitignored)
├── models/                  # ML models and weights (gitignored)
└── tests/                   # Test files
    ├── test_audio_processor.py
    └── test_nlp_analyzer.py
```

## 🎯 Usage

1. **Upload Audio/Video**: Drag and drop any supported audio or video file
2. **Processing**: The app will automatically:
   - Extract audio from video files
   - Transcribe using OpenAI Whisper
   - Identify speakers (if HF token provided)
   - Analyze sentiment and extract insights
3. **View Results**: Explore the interactive dashboard with:
   - Meeting summary and key decisions
   - Action items and follow-ups
   - Sentiment analysis and trends
   - Speaker statistics and participation
4. **Export**: Save insights to Google Calendar or Notion

## 🚀 Deployment Options

### 1. Render (Recommended)
- Connect your GitHub repository
- Set environment variables in Render dashboard
- Automatic deployments on push

### 2. Railway
- One-click deployment from GitHub
- Built-in environment variable management
- Automatic HTTPS

### 3. Docker
```bash
# Build and run with Docker
docker-compose up --build
```

### 4. Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp env.example .env
# Edit .env with your API keys

# Run the application
streamlit run app.py
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file based on `env.example`:

```bash
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional
HUGGINGFACE_TOKEN=your_huggingface_token_here
GOOGLE_CALENDAR_CREDENTIALS_FILE=path/to/credentials.json
NOTION_API_KEY=your_notion_api_key_here
NOTION_DATABASE_ID=your_notion_database_id_here

# App Configuration
STREAMLIT_SERVER_PORT=8502
WHISPER_MODEL_SIZE=base
ENABLE_DIARIZATION=true
ENABLE_SENTIMENT_ANALYSIS=true
```

## 🛠️ Development

### Running Tests
```bash
python -m pytest tests/
```

### Code Quality
```bash
# Format code
black src/ app.py

# Lint code
flake8 src/ app.py
```

## 📊 Features in Detail

### Audio Processing
- Supports all major audio/video formats
- Automatic format conversion to WAV
- Optimized for meeting audio quality
- Real-time processing capabilities

### AI Analysis
- **Meeting Summary**: Intelligent contextual summaries
- **Key Decisions**: Extracted with context and speakers
- **Action Items**: With assignees and deadlines
- **Sentiment Analysis**: Per-speaker emotion tracking
- **Topic Extraction**: Key discussion themes

### Speaker Diarization
- Advanced AI-powered speaker identification
- Handles multiple speakers in meetings
- Confidence scoring for speaker assignments
- Fallback to generic speaker labels if unavailable

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI for Whisper and GPT models
- Hugging Face for speaker diarization models
- Streamlit for the amazing web framework
- The open-source community for various libraries and tools

