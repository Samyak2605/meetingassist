"""
Meeting Companion - Main Streamlit Application
Transform any recorded or live meeting into actionable intelligence.
"""

import streamlit as st
import os
import json
import tempfile
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime
import logging
from dotenv import load_dotenv

# Import our modules
from src.audio_processor import AudioProcessor
from src.speaker_diarization import SpeakerDiarizer
from src.nlp_analyzer import NLPAnalyzer
from src.integrations import IntegrationManager
from src.utils import (
    setup_logging, load_config, save_analysis_result, 
    load_analysis_result, format_duration, format_timestamp,
    clean_text, validate_file_type, get_file_size_mb,
    get_sentiment_color, format_priority, format_speaker_name
)

# Configure logging
setup_logging()
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Meeting Companion",
    page_icon="🎤",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .success-message {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .error-message {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables."""
    if 'analysis_result' not in st.session_state:
        st.session_state.analysis_result = None
    if 'processing_status' not in st.session_state:
        st.session_state.processing_status = "ready"
    if 'uploaded_file' not in st.session_state:
        st.session_state.uploaded_file = None
    if 'config' not in st.session_state:
        st.session_state.config = {}

def load_env_config():
    """Load configuration from .env file."""
    load_dotenv()
    return {
        "openai_api_key": os.getenv("OPENAI_API_KEY", ""),
        "google_credentials_file": os.getenv("GOOGLE_CREDENTIALS_FILE", ""),
        "notion_api_key": os.getenv("NOTION_API_KEY", ""),
        "notion_database_id": os.getenv("NOTION_DATABASE_ID", ""),
        "huggingface_token": os.getenv("HUGGINGFACE_TOKEN", ""),
        "model_size": os.getenv("WHISPER_MODEL_SIZE", "base"),
        "enable_diarization": os.getenv("ENABLE_DIARIZATION", "true").lower() == "true",
        "language": os.getenv("LANGUAGE", "auto")
    }

def save_env_config(config):
    """Save configuration to .env file."""
    env_content = f"""# Meeting Companion Configuration
# Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

# API Keys
OPENAI_API_KEY={config.get('openai_api_key', '')}
GOOGLE_CREDENTIALS_FILE={config.get('google_credentials_file', '')}
NOTION_API_KEY={config.get('notion_api_key', '')}
NOTION_DATABASE_ID={config.get('notion_database_id', '')}
HUGGINGFACE_TOKEN={config.get('huggingface_token', '')}

# Processing Options
WHISPER_MODEL_SIZE={config.get('model_size', 'base')}
ENABLE_DIARIZATION={str(config.get('enable_diarization', True)).lower()}
LANGUAGE={config.get('language', 'auto')}

# App Configuration
DEBUG=True
HOST=0.0.0.0
PORT=8502
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    # Also update environment variables for current session
    for key, value in config.items():
        if value:
            os.environ[key.upper()] = str(value)

def main():
    """Main application function."""
    initialize_session_state()
    
    # Load configuration from .env file
    env_config = load_env_config()
    
    # Header
    st.markdown('<h1 class="main-header">🎤 Meeting Companion</h1>', unsafe_allow_html=True)
    st.markdown("Transform any recorded or live meeting into actionable intelligence with AI-powered analysis.")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Load existing values from .env or session state
        current_config = st.session_state.get('config', env_config)
        
        # API Keys
        st.subheader("API Keys")
        openai_key = st.text_input("OpenAI API Key", value=current_config.get('openai_api_key', ''), type="password", help="Required for GPT-4 analysis")
        google_creds = st.text_input("Google Credentials File", value=current_config.get('google_credentials_file', ''), help="Path to Google Calendar credentials JSON")
        notion_key = st.text_input("Notion API Key", value=current_config.get('notion_api_key', ''), type="password", help="For Notion integration")
        notion_db_id = st.text_input("Notion Database ID", value=current_config.get('notion_database_id', ''), help="Target Notion database for meeting notes")
        hf_token = st.text_input("Hugging Face Token (pyannote)", value=current_config.get('huggingface_token', ''), type="password", help="Optional: for diarization models")
        
        # Processing Options
        st.subheader("Processing Options")
        model_sizes = ["tiny", "base", "small", "medium", "large"]
        model_size_index = model_sizes.index(current_config.get('model_size', 'base'))
        model_size = st.selectbox("Whisper Model Size", model_sizes, index=model_size_index)
        enable_diarization = st.checkbox("Enable Speaker Diarization", value=current_config.get('enable_diarization', True))
        languages = ["auto", "en", "es", "fr", "de", "it", "pt", "ru", "ja", "ko", "zh"]
        current_lang = current_config.get('language', 'auto')
        language_index = languages.index(current_lang) if current_lang in languages else 0
        language = st.selectbox("Language", languages, index=language_index)
        
        # Save configuration
        col1, col2 = st.columns(2)
        with col1:
            if st.button("💾 Save to .env", type="primary"):
                config = {
                    "openai_api_key": openai_key,
                    "google_credentials_file": google_creds,
                    "notion_api_key": notion_key,
                    "notion_database_id": notion_db_id,
                    "huggingface_token": hf_token,
                    "model_size": model_size,
                    "enable_diarization": enable_diarization,
                    "language": language if language != "auto" else None
                }
                st.session_state.config = config
                save_env_config(config)
                st.success("✅ Saved to .env file!")
                st.rerun()
        
        with col2:
            if st.button("🔄 Load from .env"):
                st.session_state.config = load_env_config()
                st.success("✅ Loaded from .env file!")
                st.rerun()
    
    # Main content
    tab1, tab2, tab3, tab4 = st.tabs(["📁 Upload", "🔄 Processing", "📊 Results", "🔗 Integrations"])
    
    with tab1:
        st.header("📁 Upload Meeting File")
        
        # File upload
        uploaded_file = st.file_uploader(
            "Choose an audio or video file",
            type=['mp3', 'wav', 'mp4', 'avi', 'mov', 'mkv', 'm4a', 'flac'],
            help="Supported formats: MP3, WAV, MP4, AVI, MOV, MKV, M4A, FLAC"
        )
        
        if uploaded_file is not None:
            # Display file info
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("File Name", uploaded_file.name)
            with col2:
                st.metric("File Size", f"{len(uploaded_file.getvalue()) / (1024*1024):.2f} MB")
            with col3:
                st.metric("File Type", uploaded_file.type)
            
            # Validate file
            if validate_file_type(uploaded_file.name):
                st.success("✅ File format is supported!")
                
                # Save uploaded file
                if st.button("Start Processing", type="primary"):
                    st.session_state.uploaded_file = uploaded_file
                    st.session_state.processing_status = "processing"
                    st.rerun()
            else:
                st.error("❌ Unsupported file format!")
    
    with tab2:
        st.header("🔄 Processing Status")
        
        if st.session_state.processing_status == "processing" and st.session_state.uploaded_file:
            process_meeting_file()
        elif st.session_state.processing_status == "completed":
            st.success("✅ Processing completed!")
            st.balloons()
        else:
            st.info("👆 Please upload a file first to start processing.")
    
    with tab3:
        st.header("📊 Analysis Results")
        
        if st.session_state.analysis_result:
            display_analysis_results()
        else:
            st.info("📈 No analysis results available. Please process a meeting file first.")
    
    with tab4:
        st.header("🔗 Integrations")
        
        if st.session_state.analysis_result:
            display_integrations()
        else:
            st.info("🔗 No analysis results available for integration.")

def process_meeting_file():
    """Process the uploaded meeting file."""
    try:
        # Create progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Step 1: Save uploaded file
        status_text.text("📁 Saving uploaded file...")
        progress_bar.progress(10)
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(st.session_state.uploaded_file.name)[1]) as tmp_file:
            tmp_file.write(st.session_state.uploaded_file.getvalue())
            tmp_file_path = tmp_file.name
        
        # Step 2: Initialize processors
        status_text.text("🔧 Initializing processors...")
        progress_bar.progress(20)
        
        config = st.session_state.get('config', {})
        audio_processor = AudioProcessor(model_size=config.get('model_size', 'base'))
        nlp_analyzer = NLPAnalyzer(openai_api_key=config.get('openai_api_key'))
        
        # Step 3: Process audio
        status_text.text("🎤 Processing audio and generating transcript...")
        progress_bar.progress(40)
        
        language = config.get('language')
        transcription_result = audio_processor.process_meeting_file(tmp_file_path, language)
        
        # Step 4: Speaker diarization (if enabled)
        if config.get('enable_diarization', True):
            status_text.text("👥 Performing speaker diarization...")
            progress_bar.progress(60)
            
            diarizer = SpeakerDiarizer(hf_token=config.get('huggingface_token') or os.getenv('HUGGINGFACE_TOKEN'))
            diarization_segments = diarizer.diarize_speakers(transcription_result['processed_audio_path'])
            
            # Combine with transcription
            combined_segments = diarizer.combine_with_transcription(
                transcription_result['segments'], 
                diarization_segments
            )
            transcription_result['segments'] = combined_segments
        
        # Step 5: NLP Analysis
        status_text.text("🧠 Analyzing transcript with AI...")
        progress_bar.progress(80)
        
        analysis_result = nlp_analyzer.analyze_meeting(
            transcription_result['text'],
            transcription_result.get('segments', [])
        )
        
        # Step 6: Combine results
        status_text.text("📊 Finalizing analysis...")
        progress_bar.progress(90)
        
        final_result = {
            "transcription": transcription_result,
            "analysis": analysis_result,
            "timestamp": datetime.now().isoformat(),
            "file_name": st.session_state.uploaded_file.name,
            "file_size": len(st.session_state.uploaded_file.getvalue())
        }
        
        st.session_state.analysis_result = final_result
        st.session_state.processing_status = "completed"
        
        # Save result
        save_analysis_result(final_result, f"data/analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        
        progress_bar.progress(100)
        status_text.text("✅ Processing completed!")
        
        # Cleanup
        audio_processor.cleanup_temp_files(tmp_file_path, transcription_result.get('processed_audio_path'))
        
    except Exception as e:
        st.error(f"❌ Processing failed: {str(e)}")
        logger.error(f"Processing failed: {e}")
        st.session_state.processing_status = "error"

def display_analysis_results():
    """Display the analysis results."""
    result = st.session_state.analysis_result
    transcription = result['transcription']
    analysis = result['analysis']
    
    # Overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Duration", format_duration(transcription.get('duration', 0)))
    
    with col2:
        st.metric("Word Count", len(transcription.get('text', '').split()))
    
    with col3:
        action_items = analysis.get('gpt4_analysis', {}).get('action_items', [])
        st.metric("Action Items", len(action_items))
    
    with col4:
        decisions = analysis.get('gpt4_analysis', {}).get('key_decisions', [])
        st.metric("Key Decisions", len(decisions))
    
    # Tabs for different views
    tab_summary, tab_transcript, tab_speakers, tab_sentiment = st.tabs([
        "📋 Summary", "📝 Transcript", "👥 Speakers", "😊 Sentiment"
    ])
    
    with tab_summary:
        display_summary_tab(analysis)
    
    with tab_transcript:
        display_transcript_tab(transcription)
    
    with tab_speakers:
        display_speakers_tab(transcription, analysis)
    
    with tab_sentiment:
        display_sentiment_tab(analysis)

def display_summary_tab(analysis):
    """Display summary tab content."""
    gpt4_analysis = analysis.get('gpt4_analysis', {})
    
    # Meeting summary
    if gpt4_analysis.get('summary'):
        st.subheader("📋 Meeting Summary")
        st.write(gpt4_analysis['summary'])
    
    # Key decisions
    if gpt4_analysis.get('key_decisions'):
        st.subheader("🎯 Key Decisions")
        for i, decision in enumerate(gpt4_analysis['key_decisions'], 1):
            with st.expander(f"Decision {i}: {decision.get('decision', 'N/A')[:50]}..."):
                st.write(f"**Decision:** {decision.get('decision', 'N/A')}")
                st.write(f"**Context:** {decision.get('context', 'N/A')}")
                st.write(f"**Speaker:** {decision.get('speaker', 'Unknown')}")
    
    # Action items
    if gpt4_analysis.get('action_items'):
        st.subheader("✅ Action Items")
        for i, item in enumerate(gpt4_analysis['action_items'], 1):
            with st.expander(f"Task {i}: {item.get('task', 'N/A')[:50]}..."):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Task:** {item.get('task', 'N/A')}")
                    st.write(f"**Assignee:** {item.get('assignee', 'TBD')}")
                with col2:
                    st.write(f"**Priority:** {format_priority(item.get('priority', 'medium'))}")
                    st.write(f"**Deadline:** {item.get('deadline', 'Not specified')}")
    
    # Concerns and blockers
    if gpt4_analysis.get('concerns_blockers'):
        st.subheader("⚠️ Concerns & Blockers")
        for i, concern in enumerate(gpt4_analysis['concerns_blockers'], 1):
            with st.expander(f"Concern {i}: {concern.get('issue', 'N/A')[:50]}..."):
                st.write(f"**Issue:** {concern.get('issue', 'N/A')}")
                st.write(f"**Speaker:** {concern.get('speaker', 'Unknown')}")
                st.write(f"**Severity:** {format_priority(concern.get('severity', 'medium'))}")

def display_transcript_tab(transcription):
    """Display transcript tab content."""
    st.subheader("📝 Full Transcript")
    
    # Search functionality
    search_term = st.text_input("🔍 Search transcript", placeholder="Enter search term...")
    
    # Display transcript
    transcript_text = transcription.get('text', '')
    segments = transcription.get('segments', [])
    
    if search_term:
        # Highlight search term
        import re
        highlighted_text = re.sub(
            f'({re.escape(search_term)})', 
            r'<mark style="background-color: yellow;">\1</mark>', 
            transcript_text, 
            flags=re.IGNORECASE
        )
        st.markdown(highlighted_text, unsafe_allow_html=True)
    else:
        if segments:
            # Display with timestamps and speakers
            for segment in segments:
                speaker = format_speaker_name(segment.get('speaker', 'Unknown'))
                timestamp = format_timestamp(segment.get('start', 0))
                text = clean_text(segment.get('text', ''))
                
                if text:
                    st.write(f"**{timestamp} - {speaker}:** {text}")
        else:
            st.write(transcript_text)
    
    # Download transcript
    st.download_button(
        label="📥 Download Transcript",
        data=transcript_text,
        file_name=f"transcript_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
        mime="text/plain"
    )

def display_speakers_tab(transcription, analysis):
    """Display speakers tab content."""
    segments = transcription.get('segments', [])
    speaker_analysis = analysis.get('speaker_analysis', {})
    
    if not segments:
        st.info("No speaker information available.")
        return
    
    # Speaker statistics
    from src.speaker_diarization import SpeakerDiarizer
    diarizer = SpeakerDiarizer()
    speaker_stats = diarizer.get_speaker_statistics(segments)
    
    if speaker_stats:
        st.subheader("👥 Speaker Statistics")
        
        # Create speaker stats dataframe
        stats_data = []
        for speaker, stats in speaker_stats.items():
            stats_data.append({
                'Speaker': format_speaker_name(speaker),
                'Speaking Time': format_duration(stats['total_duration']),
                'Percentage': f"{stats['percentage']:.1f}%",
                'Segments': stats['segment_count'],
                'Words': stats['total_words']
            })
        
        df_stats = pd.DataFrame(stats_data)
        st.dataframe(df_stats, use_container_width=True)
        
        # Speaker speaking time chart
        fig = px.pie(
            df_stats, 
            values='Percentage', 
            names='Speaker',
            title="Speaking Time Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Speaker sentiment analysis
    if speaker_analysis:
        st.subheader("😊 Speaker Sentiment Analysis")
        
        sentiment_data = []
        for speaker, data in speaker_analysis.items():
            sentiment_data.append({
                'Speaker': format_speaker_name(speaker),
                'Overall Sentiment': data.get('overall_sentiment', 'neutral').title(),
                'Positive Segments': data.get('positive_segments', 0),
                'Negative Segments': data.get('negative_segments', 0),
                'Neutral Segments': data.get('neutral_segments', 0),
                'Total Segments': data.get('total_segments', 0)
            })
        
        df_sentiment = pd.DataFrame(sentiment_data)
        st.dataframe(df_sentiment, use_container_width=True)

def display_sentiment_tab(analysis):
    """Display sentiment analysis tab content."""
    speaker_analysis = analysis.get('speaker_analysis', {})
    
    if not speaker_analysis:
        st.info("No sentiment analysis available.")
        return
    
    st.subheader("😊 Sentiment Trends")
    
    # Create sentiment timeline
    all_trends = []
    for speaker, data in speaker_analysis.items():
        for trend_point in data.get('sentiment_trend', []):
            all_trends.append({
                'Time': trend_point['time'],
                'Speaker': format_speaker_name(speaker),
                'Sentiment': trend_point['sentiment'],
                'Confidence': trend_point['confidence']
            })
    
    if all_trends:
        df_trends = pd.DataFrame(all_trends)
        
        # Sentiment timeline chart
        # Ensure confidence values are positive for marker size and valid
        df_trends['Confidence'] = pd.to_numeric(df_trends['Confidence'], errors='coerce').fillna(0)
        df_trends['Confidence_Abs'] = df_trends['Confidence'].abs()
        
        # Ensure minimum size for visibility
        df_trends['Confidence_Abs'] = df_trends['Confidence_Abs'].clip(lower=0.1)
        
        fig = px.scatter(
            df_trends,
            x='Time',
            y='Speaker',
            color='Sentiment',
            size='Confidence_Abs',
            title="Sentiment Timeline by Speaker",
            color_discrete_map={
                'positive': '#28a745',
                'negative': '#dc3545',
                'neutral': '#6c757d'
            }
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Sentiment distribution
        sentiment_counts = df_trends['Sentiment'].value_counts()
        fig_pie = px.pie(
            values=sentiment_counts.values,
            names=sentiment_counts.index,
            title="Overall Sentiment Distribution"
        )
        st.plotly_chart(fig_pie, use_container_width=True)

def display_integrations():
    """Display integrations tab content."""
    st.subheader("🔗 Export & Integrations")
    
    result = st.session_state.analysis_result
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📅 Google Calendar")
        if st.button("📅 Create Follow-up Events", type="primary"):
            try:
                integration_manager = IntegrationManager()
                sync_result = integration_manager.sync_meeting_analysis(result)
                
                if sync_result.get('google_calendar', {}).get('success'):
                    events_created = sync_result['google_calendar'].get('events_created', 0)
                    st.success(f"✅ Created {events_created} calendar events!")
                else:
                    st.error("❌ Failed to create calendar events. Check your Google credentials.")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    with col2:
        st.subheader("📝 Notion")
        if st.button("📝 Create Meeting Page", type="primary"):
            try:
                integration_manager = IntegrationManager()
                sync_result = integration_manager.sync_meeting_analysis(result)
                
                if sync_result.get('notion', {}).get('success'):
                    st.success("✅ Created Notion page!")
                else:
                    st.error("❌ Failed to create Notion page. Check your Notion API key.")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    # Export options
    st.subheader("📤 Export Options")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 Export as JSON"):
            json_data = json.dumps(result, indent=2)
            st.download_button(
                label="📥 Download JSON",
                data=json_data,
                file_name=f"meeting_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    with col2:
        if st.button("📋 Export Summary"):
            summary_text = create_summary_text(result)
            st.download_button(
                label="📥 Download Summary",
                data=summary_text,
                file_name=f"meeting_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
    
    with col3:
        if st.button("📊 Export Action Items"):
            action_items_text = create_action_items_text(result)
            st.download_button(
                label="📥 Download Action Items",
                data=action_items_text,
                file_name=f"action_items_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )

def create_summary_text(result):
    """Create a text summary of the analysis."""
    analysis = result.get('analysis', {})
    gpt4_analysis = analysis.get('gpt4_analysis', {})
    
    summary = f"""
MEETING ANALYSIS SUMMARY
=======================

File: {result.get('file_name', 'Unknown')}
Processed: {result.get('timestamp', 'Unknown')}

SUMMARY:
{gpt4_analysis.get('summary', 'No summary available')}

KEY DECISIONS:
"""
    
    for i, decision in enumerate(gpt4_analysis.get('key_decisions', []), 1):
        summary += f"{i}. {decision.get('decision', 'N/A')}\n"
        summary += f"   Context: {decision.get('context', 'N/A')}\n"
        summary += f"   Speaker: {decision.get('speaker', 'Unknown')}\n\n"
    
    summary += "\nACTION ITEMS:\n"
    for i, item in enumerate(gpt4_analysis.get('action_items', []), 1):
        summary += f"{i}. {item.get('task', 'N/A')}\n"
        summary += f"   Assignee: {item.get('assignee', 'TBD')}\n"
        summary += f"   Priority: {item.get('priority', 'medium')}\n"
        summary += f"   Deadline: {item.get('deadline', 'Not specified')}\n\n"
    
    return summary

def create_action_items_text(result):
    """Create a text file with action items."""
    analysis = result.get('analysis', {})
    gpt4_analysis = analysis.get('gpt4_analysis', {})
    
    action_items_text = "ACTION ITEMS\n============\n\n"
    
    for i, item in enumerate(gpt4_analysis.get('action_items', []), 1):
        action_items_text += f"{i}. {item.get('task', 'N/A')}\n"
        action_items_text += f"   Assignee: {item.get('assignee', 'TBD')}\n"
        action_items_text += f"   Priority: {item.get('priority', 'medium')}\n"
        action_items_text += f"   Deadline: {item.get('deadline', 'Not specified')}\n"
        action_items_text += f"   Context: {item.get('context', 'N/A')}\n\n"
    
    return action_items_text

if __name__ == "__main__":
    main()

