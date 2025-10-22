#!/usr/bin/env python3
"""
Test script for Meeting Companion application.
"""

import sys
import os

def test_imports():
    """Test all required imports."""
    print("🧪 Testing imports...")
    
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        from src.audio_processor import AudioProcessor
        print("✅ AudioProcessor imported successfully")
    except ImportError as e:
        print(f"❌ AudioProcessor import failed: {e}")
        return False
    
    try:
        from src.nlp_analyzer import NLPAnalyzer
        print("✅ NLPAnalyzer imported successfully")
    except ImportError as e:
        print(f"❌ NLPAnalyzer import failed: {e}")
        return False
    
    try:
        from src.integrations import IntegrationManager
        print("✅ IntegrationManager imported successfully")
    except ImportError as e:
        print(f"❌ IntegrationManager import failed: {e}")
        return False
    
    try:
        from src.utils import setup_logging, load_config
        print("✅ Utils imported successfully")
    except ImportError as e:
        print(f"❌ Utils import failed: {e}")
        return False
    
    return True

def test_audio_processor():
    """Test AudioProcessor initialization."""
    print("\n🎤 Testing AudioProcessor...")
    
    try:
        from src.audio_processor import AudioProcessor
        processor = AudioProcessor(model_size="tiny")
        print("✅ AudioProcessor initialized successfully")
        return True
    except Exception as e:
        print(f"❌ AudioProcessor initialization failed: {e}")
        return False

def test_nlp_analyzer():
    """Test NLPAnalyzer initialization."""
    print("\n🧠 Testing NLPAnalyzer...")
    
    try:
        from src.nlp_analyzer import NLPAnalyzer
        analyzer = NLPAnalyzer()
        print("✅ NLPAnalyzer initialized successfully")
        
        # Test sentiment analysis
        sentiment = analyzer.analyze_sentiment("This is a great meeting!")
        print(f"✅ Sentiment analysis working: {sentiment.get('overall', 'unknown')}")
        
        return True
    except Exception as e:
        print(f"❌ NLPAnalyzer test failed: {e}")
        return False

def test_integrations():
    """Test IntegrationManager initialization."""
    print("\n🔗 Testing IntegrationManager...")
    
    try:
        from src.integrations import IntegrationManager
        manager = IntegrationManager()
        print("✅ IntegrationManager initialized successfully")
        return True
    except Exception as e:
        print(f"❌ IntegrationManager test failed: {e}")
        return False

def test_utils():
    """Test utility functions."""
    print("\n🛠️ Testing utility functions...")
    
    try:
        from src.utils import format_duration, format_timestamp, clean_text
        print("✅ Utility functions imported successfully")
        
        # Test utility functions
        duration = format_duration(125.5)
        timestamp = format_timestamp(125.5)
        cleaned = clean_text("  This is a test  ")
        
        print(f"✅ Duration formatting: {duration}")
        print(f"✅ Timestamp formatting: {timestamp}")
        print(f"✅ Text cleaning: '{cleaned}'")
        
        return True
    except Exception as e:
        print(f"❌ Utils test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🎤 Meeting Companion - Test Suite")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_audio_processor,
        test_nlp_analyzer,
        test_integrations,
        test_utils
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Meeting Companion is ready to use.")
        return True
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

