# X AI News Scraper + Lead Extractor + Analyzer + Exporter + Reporter

## 🎯 Project Overview

A comprehensive AI-powered pipeline that scrapes news articles, extracts high-value business leads, analyzes them with advanced scoring, and provides detailed reporting and export capabilities.

## 🏗️ Architecture

### Core Components

1. **News Scraper** (`news_scraper.py`)
   - Multi-source RSS feed scraping (TechCrunch, VentureBeat, Forbes, etc.)
   - Google News integration with custom queries
   - Intelligent relevance scoring
   - Rate limiting and error handling

2. **Enhanced Lead Extractor** (`enhanced_lead_extractor.py`)
   - **Regex Extraction**: Email addresses, phone numbers, websites
   - **spaCy NER**: Organizations, people, locations
   - **LangChain Integration**: Google Gemini for structured data extraction
   - **Lead Scoring**: Confidence and relevance metrics
   - **Industry Classification**: Automatic categorization

3. **Dashboard & Analytics** (`dashboard.py`)
   - Comprehensive visualizations
   - Industry distribution analysis
   - Confidence score analysis
   - Contact information completeness
   - Trend analysis over time

4. **Main Application** (`main.py`)
   - Streamlit web interface
   - 5 main tabs: News Scraping, Lead Extraction, Dashboard, Hot Leads, Export
   - Real-time processing and visualization

## 🚀 Features

### News Scraping
- **Multi-source**: 6+ major news sources
- **Smart filtering**: AI-powered relevance scoring
- **Time range**: Configurable (1-30 days)
- **Rate limiting**: Respects source limits

### Lead Extraction
- **Regex patterns**: Email, phone, website detection
- **spaCy NER**: Named entity recognition
- **LLM enhancement**: Google Gemini for structured extraction
- **Contact extraction**: Key people, titles, contact info
- **Industry classification**: Automatic categorization

### Lead Analysis & Scoring
- **Confidence scoring**: 0.0-1.0 scale
- **Relevance scoring**: 1-10 scale
- **Industry prioritization**: Tech/AI/business focus
- **Duplicate filtering**: Smart deduplication
- **Quality metrics**: Contact completeness analysis

### Export & Reporting
- **Multiple formats**: JSON, CSV, Excel
- **Download buttons**: One-click file downloads
- **Comprehensive reports**: Processing summaries
- **Data visualization**: Charts and analytics

### Dashboard Features
- **Overview metrics**: Total leads, success rates
- **Industry analysis**: Distribution charts
- **Confidence analysis**: Score distributions
- **Hot leads**: Top prospects with filtering
- **Contact analysis**: Completeness metrics
- **Trend analysis**: Time-based insights

## 📊 Data Flow

```
News Sources → Scraping → Article Processing → Lead Extraction → Analysis → Dashboard → Export
     ↓              ↓              ↓              ↓              ↓           ↓         ↓
RSS Feeds    Relevance    NER + Regex    LLM Enhancement   Scoring    Visualization  Files
Google News   Scoring     Contact Info   Structured Data   Filtering   Analytics    Reports
```

## 🛠️ Installation

### Quick Setup
```bash
python setup.py
```

### Manual Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Create environment file
cp env_example.txt .env
# Edit .env and add your Google Gemini API key

# Run application
python run.py
```

## 🔧 Configuration

### Environment Variables
```bash
GEMINI_API_KEY=your_gemini_api_key_here
CUSTOM_NEWS_SOURCES=optional_custom_sources
RATE_LIMIT=60
```

### Lead Extraction Criteria
- **Funding Activity**: Recent capital raises (Seed to Series C)
- **Growth Signals**: Team expansion, new markets, product launches
- **AI Readiness**: Automation, data analytics, digital transformation
- **Industry Focus**: SaaS, fintech, e-commerce, healthcare, manufacturing
- **Decision Makers**: C-level executives and key stakeholders

## 📈 Usage

### 1. News Scraping
- Configure time range (1-30 days)
- Click "Scrape AI-Related News"
- Review scraped articles and relevance scores

### 2. Lead Extraction
- The Google Gemini API key is automatically loaded from the .env file
- Set minimum relevance and confidence scores
- Click "Extract Leads from Articles"
- Review extracted leads with detailed information

### 3. Dashboard
- View comprehensive analytics
- Industry distribution charts
- Confidence score analysis
- Contact information completeness

### 4. Hot Leads
- Filter by confidence and relevance
- View top prospects
- Access source articles

### 5. Export & Reports
- Export to JSON, CSV, or Excel
- Download comprehensive reports
- View processing summaries

## 📋 Output Format

### Lead Data Structure
```json
{
  "company": "Company Name",
  "industry": "Technology",
  "relevance_score": 8,
  "confidence_score": 0.85,
  "ai_opportunity": "Specific AI service opportunity",
  "recent_news": "Recent funding round or significant news",
  "contact_hints": "Email: contact@company.com, Phone: +1234567890",
  "key_people": [
    {
      "name": "CEO Name",
      "title": "CEO",
      "company": "Company Name",
      "email": "ceo@company.com",
      "phone": "+1234567890"
    }
  ],
  "tags": ["funding", "SaaS", "growth"],
  "source_article": "https://example.com/article",
  "extraction_date": "2024-01-01T12:00:00Z"
}
```

## 🔍 Technical Details

### Dependencies
- **Streamlit**: Web interface
- **spaCy**: Named entity recognition
- **LangChain**: LLM integration
- **Google Gemini**: AI processing
- **Plotly**: Data visualization
- **Pandas**: Data processing
- **OpenPyXL**: Excel export

### Performance
- **Scalable**: Handles large volumes of articles
- **Efficient**: Rate limiting and caching
- **Robust**: Error handling and recovery
- **Fast**: Optimized processing pipeline

## 🎨 UI Features

- **Modern Design**: Clean, professional interface
- **Responsive**: Works on all screen sizes
- **Interactive**: Real-time filtering and visualization
- **User-friendly**: Intuitive navigation and controls

## 🔒 Security

- **API Key Protection**: Secure environment variable handling
- **Data Privacy**: No data stored permanently
- **Rate Limiting**: Respects API limits
- **Error Handling**: Graceful failure recovery

## 📚 API Reference

### NewsScraper
- `scrape_rss_feeds(days_back)`: Scrape RSS feeds
- `scrape_google_news(query, days_back)`: Scrape Google News
- `get_ai_related_news(days_back)`: Get AI-related news

### EnhancedLeadExtractor
- `extract_leads_from_articles(articles)`: Extract leads from articles
- `filter_high_value_leads(leads, min_confidence, min_relevance)`: Filter leads
- `export_leads_to_csv(leads, filename)`: Export to CSV
- `export_leads_to_excel(leads, filename)`: Export to Excel

### LeadDashboard
- `display_full_dashboard(result)`: Display complete dashboard
- `display_hot_leads(leads, top_n)`: Display hot leads
- `display_industry_analysis(leads)`: Display industry analysis

## 🚀 Future Enhancements

- **Database Integration**: Persistent storage
- **Email Integration**: Direct outreach capabilities
- **CRM Integration**: Export to popular CRMs
- **Advanced Analytics**: Machine learning insights
- **Multi-language Support**: International news sources
- **API Endpoints**: REST API for integration

## 📞 Support

For issues and questions:
1. Check the troubleshooting section in README.md
2. Review the configuration options
3. Ensure all dependencies are installed
4. Verify API key is correct

## 📄 License

This project is licensed under the MIT License.

---

**Built with ❤️ for AI agencies and lead generation professionals**
