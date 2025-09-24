from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class IndustryType(str, Enum):
    SAAS = "SaaS"
    FINTECH = "Fintech"
    ECOMMERCE = "E-commerce"
    HEALTHCARE = "Healthcare"
    MANUFACTURING = "Manufacturing"
    TECHNOLOGY = "Technology"
    SOFTWARE = "Software"
    DIGITAL = "Digital"
    STARTUP = "Startup"
    SCALEUP = "Scale-up"

class NewsArticle(BaseModel):
    title: str
    content: str
    url: str
    source: str
    published_date: datetime
    author: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    relevance_score: Optional[float] = None

class ContactInfo(BaseModel):
    name: str
    title: str
    company: str
    linkedin: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

class Lead(BaseModel):
    company: str
    industry: IndustryType
    key_people: List[ContactInfo]
    funding_or_news: str
    contact_hints: str
    relevance_score: int = Field(ge=1, le=10)
    ai_opportunity: str
    source_article: str
    extraction_date: datetime = Field(default_factory=datetime.now)
    confidence_score: float = Field(ge=0.0, le=1.0)
    tags: List[str] = Field(default_factory=list)
    
    class Config:
        use_enum_values = True

class LeadExtractionResult(BaseModel):
    total_articles_processed: int
    leads_found: int
    high_confidence_leads: int
    extraction_date: datetime = Field(default_factory=datetime.now)
    leads: List[Lead]
    processing_summary: Dict[str, Any]

class NewsSource(BaseModel):
    name: str
    url: str
    rss_feed: str
    active: bool = True
    last_scraped: Optional[datetime] = None
