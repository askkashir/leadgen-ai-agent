import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Google Gemini API Configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    
    # News Sources Configuration
    NEWS_SOURCES = {
        "techcrunch": "https://techcrunch.com/feed/",
        "venturebeat": "https://venturebeat.com/feed/",
        "forbes_tech": "https://www.forbes.com/technology/feed/",
        "crunchbase": "https://www.crunchbase.com/feed/",
        "ai_news": "https://artificialintelligence-news.com/feed/",
        "startup_grind": "https://www.startupgrind.com/blog/feed/"
    }
    
    # Lead Extraction Criteria
    LEAD_CRITERIA = {
        "funding_keywords": [
            "funding", "investment", "series", "seed", "round", "raised",
            "venture", "capital", "funding round", "investment round"
        ],
        "growth_keywords": [
            "expansion", "growth", "hiring", "scaling", "launch", "new product",
            "acquisition", "merger", "partnership", "strategic"
        ],
        "ai_keywords": [
            "artificial intelligence", "machine learning", "AI", "ML", "automation",
            "data analytics", "digital transformation", "tech stack", "innovation"
        ],
        "target_industries": [
            "SaaS", "fintech", "e-commerce", "healthcare", "manufacturing",
            "technology", "software", "digital", "startup", "scale-up"
        ]
    }
    
    # Scoring Configuration
    SCORING_WEIGHTS = {
        "funding_activity": 0.3,
        "growth_signals": 0.25,
        "ai_readiness": 0.25,
        "industry_relevance": 0.2
    }
    
    # Output Configuration
    OUTPUT_DIR = "output"
    LEADS_FILE = "extracted_leads.json"
    REPORTS_DIR = "reports"
