import google.generativeai as genai
import json
import re
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging
from models import Lead, NewsArticle, ContactInfo, LeadExtractionResult, IndustryType
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LeadExtractor:
    def __init__(self):
        self.config = Config()
        genai.configure(api_key=self.config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-pro')
    
    def extract_leads_from_articles(self, articles: List[NewsArticle]) -> LeadExtractionResult:
        """Extract leads from a list of news articles using AI analysis"""
        leads = []
        high_confidence_count = 0
        
        for article in articles:
            try:
                # Skip articles with low relevance
                if article.relevance_score and article.relevance_score < 5:
                    continue
                
                # Extract leads from this article
                article_leads = self._extract_leads_from_article(article)
                
                for lead in article_leads:
                    if lead.confidence_score >= 0.7:
                        high_confidence_count += 1
                    leads.append(lead)
                
            except Exception as e:
                logger.error(f"Error extracting leads from article {article.title}: {e}")
                continue
        
        # Sort leads by relevance score
        leads.sort(key=lambda x: x.relevance_score, reverse=True)
        
        return LeadExtractionResult(
            total_articles_processed=len(articles),
            leads_found=len(leads),
            high_confidence_leads=high_confidence_count,
            leads=leads,
            processing_summary=self._generate_processing_summary(leads)
        )
    
    def _extract_leads_from_article(self, article: NewsArticle) -> List[Lead]:
        """Extract leads from a single article using AI analysis"""
        try:
            # Prepare the prompt for AI analysis
            prompt = self._create_extraction_prompt(article)
            
            # Call Gemini API
            full_prompt = f"{self._get_system_prompt()}\n\n{prompt}"
            response = self.model.generate_content(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=2000,
                )
            )
            
            # Parse the response
            leads_data = self._parse_ai_response(response.text)
            
            # Convert to Lead objects
            leads = []
            for lead_data in leads_data:
                lead = self._create_lead_from_data(lead_data, article)
                if lead:
                    leads.append(lead)
            
            return leads
            
        except Exception as e:
            logger.error(f"Error in AI extraction for article {article.title}: {e}")
            return []
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for AI lead extraction"""
        return """You are an Elite Business Intelligence Agent specialized in news analysis and lead generation for AI agencies. 

Your task is to analyze news articles and extract high-value business leads that could benefit from AI services.

For each potential lead, extract:
1. Company name and industry
2. Key people (CEO, CTO, executives)
3. Recent funding/news context
4. Contact information hints
5. Relevance score (1-10)
6. Specific AI opportunity
7. Confidence score (0.0-1.0)

Focus on companies that show:
- Recent funding activity (Seed to Series C)
- Digital transformation initiatives
- Growth signals (hiring, expansion, new products)
- AI readiness indicators
- Target industries: SaaS, fintech, e-commerce, healthcare, manufacturing

Return results in valid JSON format only. If no leads are found, return an empty array."""
    
    def _create_extraction_prompt(self, article: NewsArticle) -> str:
        """Create the extraction prompt for a specific article"""
        return f"""
Analyze this news article and extract potential business leads for AI services:

Title: {article.title}
Source: {article.source}
Published: {article.published_date}
URL: {article.url}

Content:
{article.content[:3000]}...

Extract leads that meet these criteria:
- Companies with recent funding, growth, or digital transformation
- Industries: SaaS, fintech, e-commerce, healthcare, manufacturing, technology
- Key decision makers (CEO, CTO, executives)
- Clear AI service opportunities

Return as JSON array with this structure:
[
  {{
    "company": "Company Name",
    "industry": "Primary industry",
    "key_people": [
      {{"name": "CEO Name", "title": "CEO", "company": "Company Name"}},
      {{"name": "CTO Name", "title": "CTO", "company": "Company Name"}}
    ],
    "funding_or_news": "Recent funding round or significant news",
    "contact_hints": "LinkedIn profiles, company website, contact info",
    "relevance_score": 8,
    "ai_opportunity": "Specific AI service opportunity",
    "confidence_score": 0.85,
    "tags": ["funding", "SaaS", "growth"]
  }}
]

If no suitable leads found, return empty array [].
"""
    
    def _parse_ai_response(self, response: str) -> List[Dict[str, Any]]:
        """Parse AI response and extract leads data"""
        try:
            # Clean the response to extract JSON
            response = response.strip()
            
            # Find JSON array in the response
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                leads_data = json.loads(json_str)
                return leads_data if isinstance(leads_data, list) else []
            
            return []
            
        except Exception as e:
            logger.error(f"Error parsing AI response: {e}")
            return []
    
    def _create_lead_from_data(self, lead_data: Dict[str, Any], article: NewsArticle) -> Optional[Lead]:
        """Create a Lead object from extracted data"""
        try:
            # Validate required fields
            if not all(key in lead_data for key in ['company', 'industry', 'relevance_score', 'ai_opportunity']):
                return None
            
            # Convert key people
            key_people = []
            if 'key_people' in lead_data and isinstance(lead_data['key_people'], list):
                for person_data in lead_data['key_people']:
                    if isinstance(person_data, dict) and 'name' in person_data:
                        contact = ContactInfo(
                            name=person_data.get('name', ''),
                            title=person_data.get('title', ''),
                            company=lead_data['company'],
                            linkedin=person_data.get('linkedin'),
                            email=person_data.get('email'),
                            phone=person_data.get('phone')
                        )
                        key_people.append(contact)
            
            # Determine industry type
            industry_str = lead_data['industry'].lower()
            industry = IndustryType.TECHNOLOGY  # Default
            
            for industry_type in IndustryType:
                if industry_type.value.lower() in industry_str:
                    industry = industry_type
                    break
            
            # Create lead
            lead = Lead(
                company=lead_data['company'],
                industry=industry,
                key_people=key_people,
                funding_or_news=lead_data.get('funding_or_news', ''),
                contact_hints=lead_data.get('contact_hints', ''),
                relevance_score=min(max(int(lead_data.get('relevance_score', 5)), 1), 10),
                ai_opportunity=lead_data['ai_opportunity'],
                source_article=article.url,
                confidence_score=min(max(float(lead_data.get('confidence_score', 0.5)), 0.0), 1.0),
                tags=lead_data.get('tags', [])
            )
            
            return lead
            
        except Exception as e:
            logger.error(f"Error creating lead from data: {e}")
            return None
    
    def _generate_processing_summary(self, leads: List[Lead]) -> Dict[str, Any]:
        """Generate a summary of the processing results"""
        if not leads:
            return {"message": "No leads found"}
        
        # Industry distribution
        industry_counts = {}
        for lead in leads:
            industry = lead.industry.value
            industry_counts[industry] = industry_counts.get(industry, 0) + 1
        
        # Score distribution
        high_relevance = len([l for l in leads if l.relevance_score >= 8])
        medium_relevance = len([l for l in leads if 5 <= l.relevance_score < 8])
        low_relevance = len([l for l in leads if l.relevance_score < 5])
        
        # Confidence distribution
        high_confidence = len([l for l in leads if l.confidence_score >= 0.8])
        medium_confidence = len([l for l in leads if 0.6 <= l.confidence_score < 0.8])
        low_confidence = len([l for l in leads if l.confidence_score < 0.6])
        
        return {
            "total_leads": len(leads),
            "industry_distribution": industry_counts,
            "relevance_distribution": {
                "high": high_relevance,
                "medium": medium_relevance,
                "low": low_relevance
            },
            "confidence_distribution": {
                "high": high_confidence,
                "medium": medium_confidence,
                "low": low_confidence
            },
            "top_companies": [lead.company for lead in leads[:5]],
            "average_relevance_score": sum(lead.relevance_score for lead in leads) / len(leads),
            "average_confidence_score": sum(lead.confidence_score for lead in leads) / len(leads)
        }
    
    def filter_high_value_leads(self, leads: List[Lead], min_relevance: int = 7, min_confidence: float = 0.7) -> List[Lead]:
        """Filter leads to only high-value prospects"""
        return [
            lead for lead in leads 
            if lead.relevance_score >= min_relevance and lead.confidence_score >= min_confidence
        ]
    
    def export_leads_to_json(self, leads: List[Lead], filename: str = None) -> str:
        """Export leads to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"leads_{timestamp}.json"
        
        # Convert leads to dict format
        leads_data = [lead.dict() for lead in leads]
        
        # Save to file
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(leads_data, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"Exported {len(leads)} leads to {filename}")
        return filename
