import requests
import feedparser
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any
from bs4 import BeautifulSoup
from newspaper import Article
import time
import logging
from models import NewsArticle, NewsSource
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NewsScraper:
    def __init__(self):
        self.config = Config()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def scrape_rss_feeds(self, days_back: int = 7) -> List[NewsArticle]:
        """Scrape news articles from RSS feeds"""
        articles = []
        cutoff_date = datetime.now() - timedelta(days=days_back)
        
        for source_name, feed_url in self.config.NEWS_SOURCES.items():
            try:
                logger.info(f"Scraping {source_name}...")
                feed = feedparser.parse(feed_url)
                
                for entry in feed.entries:
                    try:
                        # Parse publication date
                        pub_date = datetime.now()
                        if hasattr(entry, 'published_parsed') and entry.published_parsed:
                            pub_date = datetime(*entry.published_parsed[:6])
                        
                        # Skip old articles
                        if pub_date < cutoff_date:
                            continue
                        
                        # Extract article content
                        article_content = self._extract_article_content(entry.link)
                        
                        article = NewsArticle(
                            title=entry.title,
                            content=article_content,
                            url=entry.link,
                            source=source_name,
                            published_date=pub_date,
                            author=getattr(entry, 'author', None),
                            tags=self._extract_tags(entry)
                        )
                        
                        articles.append(article)
                        time.sleep(0.5)  # Rate limiting
                        
                    except Exception as e:
                        logger.error(f"Error processing article from {source_name}: {e}")
                        continue
                        
            except Exception as e:
                logger.error(f"Error scraping {source_name}: {e}")
                continue
        
        logger.info(f"Scraped {len(articles)} articles total")
        return articles
    
    def _extract_article_content(self, url: str) -> str:
        """Extract full article content from URL"""
        try:
            article = Article(url)
            article.download()
            article.parse()
            return article.text
        except Exception as e:
            logger.error(f"Error extracting content from {url}: {e}")
            return ""
    
    def _extract_tags(self, entry) -> List[str]:
        """Extract tags from RSS entry"""
        tags = []
        if hasattr(entry, 'tags'):
            for tag in entry.tags:
                tags.append(tag.term)
        return tags
    
    def scrape_google_news(self, query: str, days_back: int = 7) -> List[NewsArticle]:
        """Scrape Google News for specific queries"""
        articles = []
        cutoff_date = datetime.now() - timedelta(days=days_back)
        
        # Google News RSS URL with proper encoding
        import urllib.parse
        encoded_query = urllib.parse.quote_plus(query)
        google_news_url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
        
        try:
            feed = feedparser.parse(google_news_url)
            
            for entry in feed.entries:
                try:
                    # Parse publication date
                    pub_date = datetime.now()
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        pub_date = datetime(*entry.published_parsed[:6])
                    
                    if pub_date < cutoff_date:
                        continue
                    
                    # Extract content
                    article_content = self._extract_article_content(entry.link)
                    
                    article = NewsArticle(
                        title=entry.title,
                        content=article_content,
                        url=entry.link,
                        source="google_news",
                        published_date=pub_date,
                        tags=[query]
                    )
                    
                    articles.append(article)
                    time.sleep(0.5)
                    
                except Exception as e:
                    logger.error(f"Error processing Google News article: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"Error scraping Google News: {e}")
        
        return articles
    
    def get_ai_related_news(self, days_back: int = 7) -> List[NewsArticle]:
        """Get AI and tech-related news specifically"""
        ai_queries = [
            "AI startup funding",
            "artificial intelligence investment",
            "machine learning company",
            "tech startup series A",
            "SaaS funding round",
            "fintech investment",
            "digital transformation funding"
        ]
        
        all_articles = []
        
        # Scrape RSS feeds
        rss_articles = self.scrape_rss_feeds(days_back)
        all_articles.extend(rss_articles)
        
        # Scrape Google News for specific queries
        for query in ai_queries:
            google_articles = self.scrape_google_news(query, days_back)
            all_articles.extend(google_articles)
        
        # Filter for AI/tech relevance
        relevant_articles = self._filter_relevant_articles(all_articles)
        
        return relevant_articles
    
    def _filter_relevant_articles(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        """Filter articles for AI/tech relevance"""
        relevant_articles = []
        
        for article in articles:
            content_lower = (article.title + " " + article.content).lower()
            
            # Check for relevant keywords
            relevant_keywords = (
                self.config.LEAD_CRITERIA["funding_keywords"] +
                self.config.LEAD_CRITERIA["growth_keywords"] +
                self.config.LEAD_CRITERIA["ai_keywords"] +
                self.config.LEAD_CRITERIA["target_industries"]
            )
            
            if any(keyword.lower() in content_lower for keyword in relevant_keywords):
                article.relevance_score = self._calculate_relevance_score(article)
                relevant_articles.append(article)
        
        return relevant_articles
    
    def _calculate_relevance_score(self, article: NewsArticle) -> float:
        """Calculate relevance score for an article"""
        content_lower = (article.title + " " + article.content).lower()
        score = 0.0
        
        # Funding activity weight
        funding_matches = sum(1 for keyword in self.config.LEAD_CRITERIA["funding_keywords"] 
                            if keyword.lower() in content_lower)
        score += (funding_matches / len(self.config.LEAD_CRITERIA["funding_keywords"])) * self.config.SCORING_WEIGHTS["funding_activity"]
        
        # Growth signals weight
        growth_matches = sum(1 for keyword in self.config.LEAD_CRITERIA["growth_keywords"] 
                           if keyword.lower() in content_lower)
        score += (growth_matches / len(self.config.LEAD_CRITERIA["growth_keywords"])) * self.config.SCORING_WEIGHTS["growth_signals"]
        
        # AI readiness weight
        ai_matches = sum(1 for keyword in self.config.LEAD_CRITERIA["ai_keywords"] 
                        if keyword.lower() in content_lower)
        score += (ai_matches / len(self.config.LEAD_CRITERIA["ai_keywords"])) * self.config.SCORING_WEIGHTS["ai_readiness"]
        
        # Industry relevance weight
        industry_matches = sum(1 for keyword in self.config.LEAD_CRITERIA["target_industries"] 
                             if keyword.lower() in content_lower)
        score += (industry_matches / len(self.config.LEAD_CRITERIA["target_industries"])) * self.config.SCORING_WEIGHTS["industry_relevance"]
        
        return min(score * 10, 10.0)  # Scale to 1-10
