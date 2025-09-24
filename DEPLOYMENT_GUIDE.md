# 🚀 Deployment Guide - AI News Scraper + Lead Extractor

## 📋 Quick Start

### Option 1: Automated Setup
```bash
python deploy.py
```

### Option 2: Manual Setup
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Download spaCy model
python -m spacy download en_core_web_sm

# 3. Setup environment
cp env_example.txt .env
# Edit .env and add your Google Gemini API key

# 4. Run tests
python test_app.py

# 5. Start application
python run.py
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file with:
```bash
GEMINI_API_KEY=your_gemini_api_key_here
CUSTOM_NEWS_SOURCES=
RATE_LIMIT=60
```

### Get API Key
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to your `.env` file

## 🐳 Docker Deployment

### Using Docker Compose
```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Using Docker directly
```bash
# Build image
docker build -t ai-news-scraper .

# Run container
docker run -p 8501:8501 -e GEMINI_API_KEY=your_key ai-news-scraper
```

## 🌐 Production Deployment

### Cloud Platforms

#### Heroku
1. Create `Procfile`:
   ```
   web: streamlit run main.py --server.port=$PORT --server.address=0.0.0.0
   ```
2. Deploy to Heroku

#### AWS/GCP/Azure
1. Use Docker containers
2. Configure environment variables
3. Set up load balancing

### Environment Setup
- Python 3.8+
- 2GB RAM minimum
- 1GB storage
- Internet connection for API calls

## 📊 Monitoring

### Logs
- Application logs in `logs/` directory
- Error tracking in console output
- Performance metrics in dashboard

### Health Checks
- Run `python test_app.py` to verify setup
- Check API key validity
- Monitor memory usage

## 🔒 Security

### API Key Protection
- Store in environment variables only
- Never commit to version control
- Use different keys for dev/prod

### Data Privacy
- No data stored permanently
- All processing in memory
- Secure API communications

## 🚨 Troubleshooting

### Common Issues

#### Import Errors
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

#### API Key Issues
- Check `.env` file exists
- Verify API key is valid
- Ensure no extra spaces

#### Memory Issues
- Reduce article processing batch size
- Increase system memory
- Use Docker with memory limits

#### Network Issues
- Check internet connection
- Verify firewall settings
- Test API endpoints

### Debug Mode
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python run.py
```

## 📈 Performance Optimization

### Scaling
- Use multiple workers
- Implement caching
- Database for persistence
- Queue system for processing

### Monitoring
- CPU usage
- Memory consumption
- API rate limits
- Processing times

## 🔄 Updates

### Updating Dependencies
```bash
pip install -r requirements.txt --upgrade
```

### Code Updates
```bash
git pull origin main
python test_app.py
```

## 📞 Support

### Documentation
- README.md - User guide
- PROJECT_OVERVIEW.md - Technical details
- CONTRIBUTING.md - Development guide

### Testing
- Run `python test_app.py` before deployment
- Check all functions work
- Verify data integrity

### Issues
- Check logs first
- Run test suite
- Verify configuration
- Check API status

---

**Ready for production deployment! 🎉**

