import re
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import pandas as pd
import spacy
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain.schema import HumanMessage
from models import NewsArticle, Lead, ContactInfo, LeadExtractionResult, IndustryType
from config import Config
from utils import (
    validate_email, validate_phone, validate_url, sanitize_text, 
    sanitize_company_name, validate_confidence_score, validate_relevance_score,
    clean_contact_info, validate_industry, safe_get, format_phone_number,
    truncate_text, log_error_with_context, validate_api_key, normalize_whitespace
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedLeadExtractor:
    def __init__(self):
        self.config = Config()
        self.nlp = None
        self.llm = None
        self._initialize_models()
        
        # Regex patterns for contact extraction
        self.email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        self.phone_pattern = re.compile(r'(\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})')
        self.website_pattern = re.compile(r'https?://(?:[-\w.])+(?:\:[0-9]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:[\w.])*)?)?')
        
        # Industry keywords for scoring
        self.tech_keywords = [
            'technology', 'tech', 'software', 'ai', 'artificial intelligence',
            'machine learning', 'data', 'analytics', 'cloud', 'saas', 'fintech',
            'startup', 'innovation', 'digital', 'automation', 'platform'
        ]
        
        self.business_keywords = [
            'business', 'enterprise', 'corporate', 'company', 'firm',
            'organization', 'corporation', 'inc', 'llc', 'ltd', 'group'
        ]
    
    def _initialize_models(self):
        """Initialize spaCy and LangChain models"""
        try:
            # Try to load spaCy model, download if not available
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                logger.warning("spaCy model not found. Please run: python -m spacy download en_core_web_sm")
                # Fallback to basic model
                self.nlp = spacy.blank("en")
            
            # Initialize LangChain with Google Gemini
            if self.config.GEMINI_API_KEY:
                self.llm = ChatGoogleGenerativeAI(
                    model="gemini-pro",
                    google_api_key=self.config.GEMINI_API_KEY,
                    temperature=0.3
                )
            else:
                logger.warning("No Gemini API key found. LLM features will be disabled.")
                
        except Exception as e:
            logger.error(f"Error initializing models: {e}")
    
    def extract_leads_from_articles(self, articles: List[NewsArticle]) -> LeadExtractionResult:
        """Extract leads from articles using enhanced pipeline"""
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
        
        # Sort leads by confidence score
        leads.sort(key=lambda x: x.confidence_score, reverse=True)
        
        return LeadExtractionResult(
            total_articles_processed=len(articles),
            leads_found=len(leads),
            high_confidence_leads=high_confidence_count,
            leads=leads,
            processing_summary=self._generate_processing_summary(leads)
        )
    
    def _extract_leads_from_article(self, article: NewsArticle) -> List[Lead]:
        """Extract leads from a single article using enhanced pipeline"""
        leads = []
        
        try:
            # Step 1: Extract entities using spaCy NER
            entities = self._extract_entities(article)
            
            # Step 2: Extract contact information using regex
            contacts = self._extract_contact_info(article)
            
            # Step 3: Extract companies and organizations
            companies = self._extract_companies(article, entities)
            
            # Step 4: Use LLM to structure and enhance data
            if self.llm and companies:
                enhanced_data = self._enhance_with_llm(article, companies, contacts)
            else:
                enhanced_data = self._create_basic_lead_data(article, companies, contacts)
            
            # Step 5: Create Lead objects
            for data in enhanced_data:
                lead = self._create_lead_from_enhanced_data(data, article)
                if lead:
                    leads.append(lead)
            
        except Exception as e:
            logger.error(f"Error in enhanced extraction for article {article.title}: {e}")
        
        return leads
    
    def _extract_entities(self, article: NewsArticle) -> Dict[str, List[str]]:
        """Extract named entities using spaCy NER"""
        entities = {
            'organizations': [],
            'people': [],
            'locations': [],
            'misc': []
        }
        
        if not self.nlp:
            return entities
        
        try:
            doc = self.nlp(article.content[:5000])  # Limit content for performance
            
            for ent in doc.ents:
                if ent.label_ in ['ORG', 'GPE', 'NORP']:
                    entities['organizations'].append(ent.text.strip())
                elif ent.label_ in ['PERSON']:
                    entities['people'].append(ent.text.strip())
                elif ent.label_ in ['GPE', 'LOC']:
                    entities['locations'].append(ent.text.strip())
                else:
                    entities['misc'].append(ent.text.strip())
        
        except Exception as e:
            logger.error(f"Error in NER extraction: {e}")
        
        return entities
    
    def _extract_contact_info(self, article: NewsArticle) -> Dict[str, List[str]]:
        """Extract contact information using regex patterns"""
        contacts = {
            'emails': [],
            'phones': [],
            'websites': []
        }
        
        try:
            text = normalize_whitespace(article.title + " " + article.content)
            
            # Extract emails
            emails = self.email_pattern.findall(text)
            valid_emails = [email for email in emails if validate_email(email)]
            contacts['emails'] = list(set(valid_emails))
            
            # Extract phone numbers
            phones = self.phone_pattern.findall(text)
            valid_phones = [format_phone_number(''.join(phone)) for phone in phones if validate_phone(''.join(phone))]
            contacts['phones'] = list(set(valid_phones))
            
            # Extract websites
            websites = self.website_pattern.findall(text)
            valid_websites = [website for website in websites if validate_url(website)]
            contacts['websites'] = list(set(valid_websites))
            
        except Exception as e:
            log_error_with_context(e, "contact_info_extraction")
        
        return contacts
    
    def _extract_companies(self, article: NewsArticle, entities: Dict[str, List[str]]) -> List[str]:
        """Extract potential company names from entities and text"""
        companies = []
        
        try:
            # Add organizations from NER
            for org in entities['organizations']:
                sanitized = sanitize_company_name(org)
                if sanitized and len(sanitized) > 2:
                    companies.append(sanitized)
            
            # Look for company indicators in text
            text = normalize_whitespace(article.title + " " + article.content)
            company_indicators = [
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:Inc|LLC|Corp|Corporation|Ltd|Limited|Company|Co\.)',
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:announced|launched|raised|funded|acquired)',
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:startup|company|firm|organization)'
            ]
            
            for pattern in company_indicators:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    company_name = match[0] if isinstance(match, tuple) else match
                    sanitized = sanitize_company_name(company_name)
                    if sanitized and len(sanitized) > 2:
                        companies.append(sanitized)
            
            # Remove duplicates and clean up
            companies = list(set([comp for comp in companies if comp and len(comp) > 2]))
            
        except Exception as e:
            log_error_with_context(e, "company_extraction")
        
        return companies
    
    def _enhance_with_llm(self, article: NewsArticle, companies: List[str], contacts: Dict[str, List[str]]) -> List[Dict[str, Any]]:
        """Use LLM to enhance and structure lead data"""
        enhanced_data = []
        
        try:
            prompt = PromptTemplate(
                input_variables=["article_title", "article_content", "companies", "contacts"],
                template="""
                Analyze this news article and extract structured lead information for the mentioned companies.
                
                Article Title: {article_title}
                Article Content: {article_content[:2000]}
                Potential Companies: {companies}
                Contact Info Found: {contacts}
                
                For each company mentioned, extract:
                1. Company name (standardized)
                2. Industry/sector
                3. Contact email (if available)
                4. Contact phone (if available)
                5. Website (if available)
                6. Key people mentioned
                7. Recent news/funding context
                8. AI/business opportunity
                9. Confidence score (0.0-1.0)
                
                Return as JSON array with this structure:
                [
                    {{
                        "company": "Company Name",
                        "industry": "Industry/Sector",
                        "contact_email": "email@company.com",
                        "contact_phone": "+1234567890",
                        "website": "https://company.com",
                        "key_people": ["Person 1", "Person 2"],
                        "recent_news": "Brief description of recent news",
                        "ai_opportunity": "Specific AI/business opportunity",
                        "confidence_score": 0.85
                    }}
                ]
                
                If no suitable companies found, return empty array [].
                """
            )
            
            formatted_prompt = prompt.format(
                article_title=article.title,
                article_content=article.content,
                companies=companies,
                contacts=contacts
            )
            
            response = self.llm.invoke([HumanMessage(content=formatted_prompt)])
            
            # Parse JSON response
            try:
                enhanced_data = json.loads(response.content)
                if not isinstance(enhanced_data, list):
                    enhanced_data = []
            except json.JSONDecodeError:
                logger.error("Failed to parse LLM response as JSON")
                enhanced_data = []
        
        except Exception as e:
            logger.error(f"Error in LLM enhancement: {e}")
            enhanced_data = self._create_basic_lead_data(article, companies, contacts)
        
        return enhanced_data
    
    def _create_basic_lead_data(self, article: NewsArticle, companies: List[str], contacts: Dict[str, List[str]]) -> List[Dict[str, Any]]:
        """Create basic lead data without LLM enhancement"""
        leads_data = []
        
        for company in companies[:3]:  # Limit to top 3 companies
            # Calculate basic confidence score
            confidence = self._calculate_basic_confidence(article, company, contacts)
            
            # Determine industry based on keywords
            industry = self._determine_industry(article.content)
            
            lead_data = {
                "company": company,
                "industry": industry,
                "contact_email": contacts['emails'][0] if contacts['emails'] else "",
                "contact_phone": contacts['phones'][0] if contacts['phones'] else "",
                "website": contacts['websites'][0] if contacts['websites'] else "",
                "key_people": [],
                "recent_news": article.title,
                "ai_opportunity": self._extract_ai_opportunity(article.content),
                "confidence_score": confidence
            }
            
            leads_data.append(lead_data)
        
        return leads_data
    
    def _calculate_basic_confidence(self, article: NewsArticle, company: str, contacts: Dict[str, List[str]]) -> float:
        """Calculate basic confidence score for a lead"""
        confidence = 0.5  # Base confidence
        
        # Increase confidence based on article relevance
        if article.relevance_score:
            confidence += (article.relevance_score - 5) * 0.05
        
        # Increase confidence if contact info is available
        if contacts['emails']:
            confidence += 0.2
        if contacts['phones']:
            confidence += 0.1
        if contacts['websites']:
            confidence += 0.1
        
        # Increase confidence for tech/business keywords
        content_lower = article.content.lower()
        tech_matches = sum(1 for keyword in self.tech_keywords if keyword in content_lower)
        business_matches = sum(1 for keyword in self.business_keywords if keyword in content_lower)
        
        confidence += min(tech_matches * 0.05, 0.2)
        confidence += min(business_matches * 0.03, 0.1)
        
        return min(confidence, 1.0)
    
    def _determine_industry(self, content: str) -> str:
        """Determine industry based on content keywords"""
        content_lower = content.lower()
        
        industry_keywords = {
            'Technology': ['software', 'tech', 'ai', 'artificial intelligence', 'machine learning', 'data', 'cloud'],
            'Fintech': ['fintech', 'financial', 'banking', 'payment', 'fintech', 'cryptocurrency', 'blockchain'],
            'Healthcare': ['healthcare', 'medical', 'health', 'pharmaceutical', 'biotech', 'clinical'],
            'E-commerce': ['ecommerce', 'e-commerce', 'retail', 'shopping', 'marketplace', 'online store'],
            'Manufacturing': ['manufacturing', 'production', 'industrial', 'factory', 'supply chain'],
            'SaaS': ['saas', 'software as a service', 'platform', 'subscription', 'api']
        }
        
        for industry, keywords in industry_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                return industry
        
        return 'Technology'  # Default to technology
    
    def _extract_ai_opportunity(self, content: str) -> str:
        """Extract AI/business opportunity from content"""
        content_lower = content.lower()
        
        ai_opportunities = [
            'automation', 'machine learning', 'artificial intelligence', 'data analytics',
            'digital transformation', 'process optimization', 'predictive analytics',
            'chatbot', 'recommendation engine', 'computer vision', 'nlp'
        ]
        
        found_opportunities = [opp for opp in ai_opportunities if opp in content_lower]
        
        if found_opportunities:
            return f"Potential for {', '.join(found_opportunities[:3])} solutions"
        else:
            return "General business optimization and digital transformation"
    
    def _create_lead_from_enhanced_data(self, data: Dict[str, Any], article: NewsArticle) -> Optional[Lead]:
        """Create Lead object from enhanced data"""
        try:
            # Validate and sanitize company name
            company_name = sanitize_company_name(safe_get(data, 'company', ''))
            if not company_name:
                return None
            
            # Determine industry type
            industry_str = validate_industry(safe_get(data, 'industry', 'Technology'))
            industry = IndustryType.TECHNOLOGY  # Default
            
            for industry_type in IndustryType:
                if industry_type.value.lower() in industry_str.lower():
                    industry = industry_type
                    break
            
            # Create contact info with validation
            key_people = []
            for person in safe_get(data, 'key_people', []):
                if person and isinstance(person, str):
                    contact = ContactInfo(
                        name=sanitize_text(person, 100),
                        title="",
                        company=company_name,
                        email=safe_get(data, 'contact_email', '') if validate_email(safe_get(data, 'contact_email', '')) else '',
                        phone=format_phone_number(safe_get(data, 'contact_phone', '')) if validate_phone(safe_get(data, 'contact_phone', '')) else ''
                    )
                    key_people.append(contact)
            
            # Validate scores
            confidence_score = validate_confidence_score(safe_get(data, 'confidence_score', 0.5))
            relevance_score = validate_relevance_score(safe_get(data, 'relevance_score', 5))
            
            # Create contact hints with validation
            email = safe_get(data, 'contact_email', '')
            phone = safe_get(data, 'contact_phone', '')
            website = safe_get(data, 'website', '')
            
            contact_hints = clean_contact_info(
                f"Email: {email if validate_email(email) else 'N/A'}, "
                f"Phone: {format_phone_number(phone) if validate_phone(phone) else 'N/A'}, "
                f"Website: {website if validate_url(website) else 'N/A'}"
            )
            
            # Create lead
            lead = Lead(
                company=company_name,
                industry=industry,
                key_people=key_people,
                funding_or_news=sanitize_text(safe_get(data, 'recent_news', ''), 500),
                contact_hints=contact_hints,
                relevance_score=relevance_score,
                ai_opportunity=sanitize_text(safe_get(data, 'ai_opportunity', ''), 500),
                source_article=article.url,
                confidence_score=confidence_score,
                tags=self._extract_tags_from_content(article.content)
            )
            
            return lead
            
        except Exception as e:
            log_error_with_context(e, "lead_creation")
            return None
    
    def _extract_tags_from_content(self, content: str) -> List[str]:
        """Extract relevant tags from content"""
        content_lower = content.lower()
        tags = []
        
        # Add tech keywords as tags
        for keyword in self.tech_keywords:
            if keyword in content_lower:
                tags.append(keyword)
        
        # Add business keywords as tags
        for keyword in self.business_keywords:
            if keyword in content_lower:
                tags.append(keyword)
        
        return list(set(tags))
    
    def _generate_processing_summary(self, leads: List[Lead]) -> Dict[str, Any]:
        """Generate processing summary"""
        if not leads:
            return {"message": "No leads found"}
        
        # Industry distribution
        industry_counts = {}
        for lead in leads:
            industry = lead.industry.value
            industry_counts[industry] = industry_counts.get(industry, 0) + 1
        
        # Confidence distribution
        high_confidence = len([l for l in leads if l.confidence_score >= 0.8])
        medium_confidence = len([l for l in leads if 0.6 <= l.confidence_score < 0.8])
        low_confidence = len([l for l in leads if l.confidence_score < 0.6])
        
        return {
            "total_leads": len(leads),
            "industry_distribution": industry_counts,
            "confidence_distribution": {
                "high": high_confidence,
                "medium": medium_confidence,
                "low": low_confidence
            },
            "top_companies": [lead.company for lead in leads[:5]],
            "average_confidence_score": sum(lead.confidence_score for lead in leads) / len(leads),
            "leads_with_contact_info": len([l for l in leads if l.contact_hints and 'N/A' not in l.contact_hints])
        }
    
    def filter_high_value_leads(self, leads: List[Lead], min_confidence: float = 0.7, min_relevance: int = 7) -> List[Lead]:
        """Filter leads to only high-value prospects"""
        return [
            lead for lead in leads 
            if lead.confidence_score >= min_confidence and lead.relevance_score >= min_relevance
        ]
    
    def export_leads_to_csv(self, leads: List[Lead], filename: str = None) -> str:
        """Export leads to CSV file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"leads_{timestamp}.csv"
        
        # Convert leads to DataFrame
        data = []
        for lead in leads:
            row = {
                'Company': lead.company,
                'Industry': lead.industry.value,
                'Relevance_Score': lead.relevance_score,
                'Confidence_Score': lead.confidence_score,
                'AI_Opportunity': lead.ai_opportunity,
                'Recent_News': lead.funding_or_news,
                'Contact_Hints': lead.contact_hints,
                'Key_People': '; '.join([f"{p.name} ({p.title})" for p in lead.key_people]),
                'Tags': '; '.join(lead.tags),
                'Source_Article': lead.source_article,
                'Extraction_Date': lead.extraction_date
            }
            data.append(row)
        
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        
        logger.info(f"Exported {len(leads)} leads to {filename}")
        return filename
    
    def export_leads_to_excel(self, leads: List[Lead], filename: str = None) -> str:
        """Export leads to Excel file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"leads_{timestamp}.xlsx"
        
        # Convert leads to DataFrame
        data = []
        for lead in leads:
            row = {
                'Company': lead.company,
                'Industry': lead.industry.value,
                'Relevance_Score': lead.relevance_score,
                'Confidence_Score': lead.confidence_score,
                'AI_Opportunity': lead.ai_opportunity,
                'Recent_News': lead.funding_or_news,
                'Contact_Hints': lead.contact_hints,
                'Key_People': '; '.join([f"{p.name} ({p.title})" for p in lead.key_people]),
                'Tags': '; '.join(lead.tags),
                'Source_Article': lead.source_article,
                'Extraction_Date': lead.extraction_date
            }
            data.append(row)
        
        df = pd.DataFrame(data)
        df.to_excel(filename, index=False, engine='openpyxl')
        
        logger.info(f"Exported {len(leads)} leads to {filename}")
        return filename


