# Meeting Companion - Deployment Guide

## 🚀 Quick Start

### Local Development

1. **Clone and setup**:
   ```bash
   git clone <repository-url>
   cd meeting-companion
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   ```bash
   cp env.example .env
   # Edit .env with your API keys
   ```

3. **Run the application**:
   ```bash
   python run.py
   # OR
   streamlit run app.py
   ```

### Docker Deployment

1. **Build and run with Docker**:
   ```bash
   docker-compose up --build
   ```

2. **Access the application**:
   - Open http://localhost:8501 in your browser

## ☁️ Cloud Deployment

### Option 1: Render (Recommended)

1. **Create a new Web Service on Render**
2. **Connect your GitHub repository**
3. **Configure build settings**:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0`
4. **Add environment variables**:
   - `OPENAI_API_KEY`
   - `GOOGLE_CREDENTIALS_FILE` (if using Google Calendar)
   - `NOTION_API_KEY` (if using Notion)

### Option 2: Railway

1. **Connect your GitHub repository to Railway**
2. **Railway will auto-detect Python and install dependencies**
3. **Add environment variables in Railway dashboard**
4. **Deploy automatically on git push**

### Option 3: Heroku

1. **Create a `Procfile`**:
   ```
   web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
   ```

2. **Deploy with Heroku CLI**:
   ```bash
   heroku create your-app-name
   git push heroku main
   ```

### Option 4: AWS/GCP with Docker

1. **Build Docker image**:
   ```bash
   docker build -t meeting-companion .
   ```

2. **Run container**:
   ```bash
   docker run -p 8501:8501 -e OPENAI_API_KEY=your_key meeting-companion
   ```

## 🔧 Configuration

### Required API Keys

1. **OpenAI API Key** (Required):
   - Get from: https://platform.openai.com/api-keys
   - Used for GPT-4 analysis

2. **Google Calendar API** (Optional):
   - Enable Google Calendar API in Google Cloud Console
   - Download credentials JSON file
   - Set `GOOGLE_CREDENTIALS_FILE` environment variable

3. **Notion API** (Optional):
   - Get from: https://www.notion.so/my-integrations
   - Create a database and get database ID
   - Set `NOTION_API_KEY` and `NOTION_DATABASE_ID`

### Environment Variables

```bash
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional - Google Calendar
GOOGLE_CREDENTIALS_FILE=path/to/credentials.json
GOOGLE_TOKEN_FILE=path/to/token.json

# Optional - Notion
NOTION_API_KEY=your_notion_api_key_here
NOTION_DATABASE_ID=your_notion_database_id_here

# Optional - AssemblyAI (alternative to Whisper)
ASSEMBLYAI_API_KEY=your_assemblyai_api_key_here

# App Configuration
DEBUG=True
HOST=0.0.0.0
PORT=8501
```

## 📊 Monitoring & Logs

### Log Files
- Application logs: `logs/meeting_companion.log`
- Analysis results: `data/analysis_*.json`

### Health Checks
- Streamlit health endpoint: `/_stcore/health`
- Docker health check configured

## 🔒 Security Considerations

1. **API Keys**: Never commit API keys to version control
2. **File Storage**: Temporary files are cleaned up automatically
3. **Data Privacy**: Audio files are processed locally and not stored permanently
4. **HTTPS**: Use HTTPS in production environments

## 🐛 Troubleshooting

### Common Issues

1. **Whisper model download fails**:
   - Check internet connection
   - Try smaller model size (tiny, base)

2. **OpenAI API errors**:
   - Verify API key is correct
   - Check API quota and billing

3. **Memory issues**:
   - Use smaller Whisper model
   - Process shorter audio files
   - Increase container memory limits

4. **Port conflicts**:
   - Change port in docker-compose.yml
   - Use different port in deployment

### Performance Optimization

1. **Use smaller models for faster processing**:
   - Whisper: `tiny` or `base` instead of `large`
   - Disable speaker diarization for speed

2. **Caching**:
   - Analysis results are cached in `data/` directory
   - Reuse results for same files

3. **Resource limits**:
   - Set memory limits for containers
   - Use CPU limits for cost optimization

## 📈 Scaling

### Horizontal Scaling
- Use load balancer with multiple instances
- Store shared data in external database
- Use Redis for session management

### Vertical Scaling
- Increase container resources
- Use GPU instances for faster processing
- Optimize model sizes

## 🔄 CI/CD

### GitHub Actions Example

```yaml
name: Deploy to Render
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Render
        uses: johnbeynon/render-deploy-action@v0.0.8
        with:
          service-id: ${{ secrets.RENDER_SERVICE_ID }}
          api-key: ${{ secrets.RENDER_API_KEY }}
```

## 📞 Support

For issues and questions:
- Check the logs in `logs/meeting_companion.log`
- Review the troubleshooting section
- Create an issue in the repository

