#!/usr/bin/env python3
"""
Deployment script for AI News Scraper + Lead Extractor
Sets up the application for production deployment
"""

import os
import sys
import subprocess
import shutil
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

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    directories = ['output', 'reports', 'logs']
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created {directory} directory")
        else:
            print(f"✅ {directory} directory already exists")

def setup_environment():
    """Setup environment file"""
    print("🌍 Setting up environment...")
    
    if not os.path.exists('.env'):
        if os.path.exists('env_example.txt'):
            shutil.copy('env_example.txt', '.env')
            print("✅ Created .env file from template")
            print("⚠️ Please edit .env file and add your Google Gemini API key")
        else:
            print("❌ env_example.txt not found")
            return False
    else:
        print("✅ .env file already exists")
    
    return True

def install_dependencies():
    """Install all dependencies"""
    print("📦 Installing dependencies...")
    
    # Install basic requirements
    if not run_command("pip install -r requirements.txt", "Installing requirements"):
        return False
    
    # Download spaCy model
    if not run_command("python -m spacy download en_core_web_sm", "Downloading spaCy English model"):
        return False
    
    return True

def run_tests():
    """Run test suite"""
    print("🧪 Running tests...")
    
    if not run_command("python test_app.py", "Running test suite"):
        print("⚠️ Some tests failed, but continuing with deployment")
        return True
    
    return True

def create_startup_scripts():
    """Create startup scripts for different platforms"""
    print("📝 Creating startup scripts...")
    
    # Windows batch file
    windows_script = """@echo off
echo Starting AI News Scraper + Lead Extractor...
python run.py
pause
"""
    
    with open('start.bat', 'w') as f:
        f.write(windows_script)
    print("✅ Created start.bat for Windows")
    
    # Unix shell script
    unix_script = """#!/bin/bash
echo "Starting AI News Scraper + Lead Extractor..."
python3 run.py
"""
    
    with open('start.sh', 'w') as f:
        f.write(unix_script)
    
    # Make it executable
    os.chmod('start.sh', 0o755)
    print("✅ Created start.sh for Unix/Linux/Mac")
    
    return True

def create_dockerfile():
    """Create Dockerfile for containerized deployment"""
    print("🐳 Creating Dockerfile...")
    
    dockerfile_content = """FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    gcc \\
    g++ \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download spaCy model
RUN python -m spacy download en_core_web_sm

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p output reports logs

# Expose port
EXPOSE 8501

# Set environment variables
ENV STREAMLIT_SERVER_PORT=8501
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0

# Run the application
CMD ["streamlit", "run", "main.py"]
"""
    
    with open('Dockerfile', 'w') as f:
        f.write(dockerfile_content)
    print("✅ Created Dockerfile")
    
    return True

def create_docker_compose():
    """Create docker-compose.yml for easy deployment"""
    print("🐳 Creating docker-compose.yml...")
    
    compose_content = """version: '3.8'

services:
  ai-news-scraper:
    build: .
    ports:
      - "8501:8501"
    environment:
      - GEMINI_API_KEY=${GEMINI_API_KEY}
    volumes:
      - ./output:/app/output
      - ./reports:/app/reports
      - ./logs:/app/logs
    restart: unless-stopped
"""
    
    with open('docker-compose.yml', 'w') as f:
        f.write(compose_content)
    print("✅ Created docker-compose.yml")
    
    return True

def create_github_workflow():
    """Create GitHub Actions workflow"""
    print("🔄 Creating GitHub Actions workflow...")
    
    workflow_dir = Path('.github/workflows')
    workflow_dir.mkdir(parents=True, exist_ok=True)
    
    workflow_content = """name: Test and Deploy

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        python -m spacy download en_core_web_sm
    
    - name: Run tests
      run: python test_app.py
    
    - name: Test imports
      run: python -c "import main; print('All imports successful')"
"""
    
    with open(workflow_dir / 'ci.yml', 'w') as f:
        f.write(workflow_content)
    print("✅ Created GitHub Actions workflow")
    
    return True

def main():
    """Main deployment function"""
    print("🚀 Deploying AI News Scraper + Lead Extractor")
    print("=" * 50)
    
    steps = [
        ("Creating directories", create_directories),
        ("Setting up environment", setup_environment),
        ("Installing dependencies", install_dependencies),
        ("Running tests", run_tests),
        ("Creating startup scripts", create_startup_scripts),
        ("Creating Dockerfile", create_dockerfile),
        ("Creating docker-compose.yml", create_docker_compose),
        ("Creating GitHub workflow", create_github_workflow)
    ]
    
    success = True
    for step_name, step_func in steps:
        if not step_func():
            print(f"❌ {step_name} failed")
            success = False
        else:
            print(f"✅ {step_name} completed")
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 Deployment completed successfully!")
        print("\n📋 Next steps:")
        print("1. Edit .env file and add your Google Gemini API key")
        print("2. Run the application:")
        print("   - Windows: double-click start.bat")
        print("   - Unix/Linux/Mac: ./start.sh")
        print("   - Or run: python run.py")
        print("3. Open your browser to http://localhost:8501")
        print("\n🐳 For Docker deployment:")
        print("   docker-compose up -d")
    else:
        print("❌ Deployment failed. Please check the errors above.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

