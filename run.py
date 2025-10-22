#!/usr/bin/env python3
"""
Run script for Meeting Companion.
"""

import os
import sys
import subprocess
import logging

def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import streamlit
        import whisper
        import openai
        import pandas
        import plotly
        print("✅ All required dependencies are installed!")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install dependencies with: pip install -r requirements.txt")
        return False

def setup_environment():
    """Setup environment variables and directories."""
    # Create necessary directories
    os.makedirs("data", exist_ok=True)
    os.makedirs("models", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    
    # Check for .env file
    if not os.path.exists(".env"):
        if os.path.exists("env.example"):
            print("📝 Creating .env file from env.example")
            with open("env.example", "r") as f:
                content = f.read()
            with open(".env", "w") as f:
                f.write(content)
            print("⚠️  Please edit .env file with your API keys!")
        else:
            print("⚠️  No .env file found. Please create one with your API keys.")
    
    print("✅ Environment setup complete!")

def run_application():
    """Run the Streamlit application."""
    try:
        print("🚀 Starting Meeting Companion...")
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port", "8501",
            "--server.address", "0.0.0.0",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Meeting Companion stopped!")
    except Exception as e:
        print(f"❌ Error running application: {e}")

def main():
    """Main function."""
    print("🎤 Meeting Companion - Setup & Run")
    print("=" * 40)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Setup environment
    setup_environment()
    
    # Run application
    run_application()

if __name__ == "__main__":
    main()

