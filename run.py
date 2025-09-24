#!/usr/bin/env python3
"""
AI News Scraper + Lead Extractor Agent
Main entry point for the application
"""

import os
import sys
import subprocess
from pathlib import Path

def check_dependencies():
    """Check if all required dependencies are installed"""
    try:
        import streamlit
        import requests
        import feedparser
        import google.generativeai
        import pandas
        import plotly
        import newspaper
        print("✓ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists and has required variables"""
    env_file = Path(".env")
    if not env_file.exists():
        print("⚠ .env file not found")
        print("Please copy env_example.txt to .env and add your Google Gemini API key")
        return False
    
    with open(env_file, 'r') as f:
        content = f.read()
        if "your_gemini_api_key_here" in content:
            print("⚠ Please update your Google Gemini API key in .env file")
            return False
    
    print("✓ Environment file configured")
    return True

def main():
    """Main entry point"""
    print("X AI News Scraper + Lead Extractor Agent")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check environment
    if not check_env_file():
        print("\nNote: You can still run the app and enter your API key in the UI")
    
    print("\nStarting the application...")
    print("The app will open in your default web browser")
    print("Press Ctrl+C to stop the application")
    print("-" * 50)
    
    try:
        # Run Streamlit app
        subprocess.run([sys.executable, "-m", "streamlit", "run", "main.py"], check=True)
    except KeyboardInterrupt:
        print("\nApplication stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"Error running application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
