#!/usr/bin/env python3
"""
Setup script for AI News Scraper + Lead Extractor + Analyzer + Exporter + Reporter
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version.split()[0]} detected")
    return True

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    
    # Install basic requirements
    if not run_command("pip install -r requirements.txt", "Installing requirements"):
        return False
    
    # Download spaCy model
    if not run_command("python -m spacy download en_core_web_sm", "Downloading spaCy English model"):
        return False
    
    return True

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = Path(".env")
    if not env_file.exists():
        print("📝 Creating .env file...")
        with open(env_file, 'w') as f:
            f.write("""# Google Gemini API Configuration
GEMINI_API_KEY=your_gemini_api_key_here

# Optional: Custom news sources (comma-separated URLs)
CUSTOM_NEWS_SOURCES=

# Optional: Rate limiting (requests per minute)
RATE_LIMIT=60
""")
        print("✅ .env file created. Please add your Google Gemini API key.")
    else:
        print("✅ .env file already exists")

def test_imports():
    """Test if all modules can be imported"""
    print("🧪 Testing imports...")
    
    try:
        import streamlit
        import pandas
        import plotly
        import spacy
        import langchain
        import google.generativeai
        import openpyxl
        import matplotlib
        import seaborn
        import sklearn
        print("✅ All dependencies imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Setting up AI News Scraper + Lead Extractor + Analyzer + Exporter + Reporter")
    print("=" * 80)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Setup failed during dependency installation")
        sys.exit(1)
    
    # Create .env file
    create_env_file()
    
    # Test imports
    if not test_imports():
        print("❌ Setup failed during import testing")
        sys.exit(1)
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Add your Google Gemini API key to the .env file")
    print("2. Run the application with: python run.py")
    print("3. Open your browser to http://localhost:8501")
    print("\n🔗 Get your API key from: https://makersuite.google.com/app/apikey")

if __name__ == "__main__":
    main()

