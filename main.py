import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import os
from typing import List, Dict, Any

from news_scraper import NewsScraper
from enhanced_lead_extractor import EnhancedLeadExtractor
from dashboard import LeadDashboard
from models import Lead, LeadExtractionResult
from config import Config

# Page configuration
st.set_page_config(
    page_title="AI News Scraper + Lead Extractor",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .lead-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #e0e0e0;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .high-relevance {
        border-left: 4px solid #28a745;
    }
    .medium-relevance {
        border-left: 4px solid #ffc107;
    }
    .low-relevance {
        border-left: 4px solid #dc3545;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">X AI News Scraper + Lead Extractor</h1>', unsafe_allow_html=True)
    
    # Sidebar configuration
    st.sidebar.title("Configuration")
    
    # Days to look back
    days_back = st.sidebar.slider("Days to look back", 1, 30, 7)
    
    # Minimum relevance score
    min_relevance = st.sidebar.slider("Minimum relevance score", 1, 10, 6)
    
    # Minimum confidence score
    min_confidence = st.sidebar.slider("Minimum confidence score", 0.0, 1.0, 0.6)
    
    # Check for API key in environment
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        st.error("❌ Google Gemini API key not found in environment variables.")
        st.info("Please add your API key to the .env file:")
        st.code("GEMINI_API_KEY=your_gemini_api_key_here")
        st.info("Get your API key from: https://makersuite.google.com/app/apikey")
        return
    else:
        st.success("✅ Google Gemini API key loaded from environment")
        st.info("🔧 API key is automatically loaded from .env file")
    
    # Initialize components
    if 'scraper' not in st.session_state:
        st.session_state.scraper = NewsScraper()
    
    if 'extractor' not in st.session_state:
        st.session_state.extractor = EnhancedLeadExtractor()
    
    if 'dashboard' not in st.session_state:
        st.session_state.dashboard = LeadDashboard()
    
    # Main tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["News Scraping", "Lead Extraction", "Dashboard", "Hot Leads", "Export & Reports"])
    
    with tab1:
        news_scraping_tab(days_back)
    
    with tab2:
        lead_extraction_tab(api_key, min_relevance, min_confidence)
    
    with tab3:
        dashboard_tab()
    
    with tab4:
        hot_leads_tab()
    
    with tab5:
        export_tab()

def news_scraping_tab(days_back: int):
    st.header("News Scraping")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if st.button("Scrape AI-Related News", type="primary"):
            try:
                with st.spinner("Scraping news articles..."):
                    articles = st.session_state.scraper.get_ai_related_news(days_back)
                    st.session_state.articles = articles
                    st.success(f"Scraped {len(articles)} articles!")
            except Exception as e:
                st.error(f"Error scraping news: {str(e)}")
                st.info("Please check your internet connection and try again.")
    
    with col2:
        if st.button("Clear Articles"):
            if 'articles' in st.session_state:
                del st.session_state.articles
            st.rerun()
    
    # Display articles
    if 'articles' in st.session_state and st.session_state.articles:
        articles = st.session_state.articles
        
        st.subheader(f"Scraped Articles ({len(articles)})")
        
        # Articles summary
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Articles", len(articles))
        
        with col2:
            high_relevance = len([a for a in articles if a.relevance_score and a.relevance_score >= 7])
            st.metric("High Relevance", high_relevance)
        
        with col3:
            sources = len(set(a.source for a in articles))
            st.metric("Sources", sources)
        
        with col4:
            recent = len([a for a in articles if a.published_date >= datetime.now() - timedelta(days=3)])
            st.metric("Last 3 Days", recent)
        
        # Articles list
        for i, article in enumerate(articles[:10]):  # Show first 10
            with st.expander(f"{article.title[:80]}..."):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Source:** {article.source}")
                    st.write(f"**Published:** {article.published_date.strftime('%Y-%m-%d %H:%M')}")
                    st.write(f"**URL:** {article.url}")
                    if article.relevance_score:
                        st.write(f"**Relevance Score:** {article.relevance_score:.1f}/10")
                
                with col2:
                    if article.relevance_score:
                        if article.relevance_score >= 7:
                            st.success("High Relevance")
                        elif article.relevance_score >= 5:
                            st.warning("Medium Relevance")
                        else:
                            st.error("Low Relevance")
                
                st.write("**Content Preview:**")
                st.write(article.content[:500] + "..." if len(article.content) > 500 else article.content)

def lead_extraction_tab(api_key: str, min_relevance: int, min_confidence: float):
    st.header("Lead Extraction")
    
    if 'articles' not in st.session_state or not st.session_state.articles:
        st.warning("Please scrape news articles first in the 'News Scraping' tab.")
        return
    
    # API key is already loaded from environment
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if st.button("Extract Leads from Articles", type="primary"):
            try:
                with st.spinner("Extracting leads using AI..."):
                    result = st.session_state.extractor.extract_leads_from_articles(st.session_state.articles)
                    st.session_state.extraction_result = result
                    st.success(f"Extracted {result.leads_found} leads!")
            except Exception as e:
                st.error(f"Error during lead extraction: {str(e)}")
                st.info("Please check your API key and internet connection.")
    
    with col2:
        if st.button("Clear Leads"):
            if 'extraction_result' in st.session_state:
                del st.session_state.extraction_result
            st.rerun()
    
    # Display extraction results
    if 'extraction_result' in st.session_state:
        result = st.session_state.extraction_result
        
        st.subheader("Extraction Results")
        
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Leads", result.leads_found)
        
        with col2:
            st.metric("High Confidence", result.high_confidence_leads)
        
        with col3:
            avg_relevance = sum(lead.relevance_score for lead in result.leads) / len(result.leads) if result.leads else 0
            st.metric("Avg Relevance", f"{avg_relevance:.1f}")
        
        with col4:
            avg_confidence = sum(lead.confidence_score for lead in result.leads) / len(result.leads) if result.leads else 0
            st.metric("Avg Confidence", f"{avg_confidence:.2f}")
        
        # Filter leads
        filtered_leads = st.session_state.extractor.filter_high_value_leads(
            result.leads, min_relevance, min_confidence
        )
        
        st.subheader(f"Filtered Leads ({len(filtered_leads)})")
        
        # Display leads
        for lead in filtered_leads[:20]:  # Show first 20
            relevance_class = "high-relevance" if lead.relevance_score >= 8 else "medium-relevance" if lead.relevance_score >= 6 else "low-relevance"
            
            with st.container():
                st.markdown(f'<div class="lead-card {relevance_class}">', unsafe_allow_html=True)
                
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Company:** {lead.company}")
                    st.write(f"**Industry:** {lead.industry.value}")
                    st.write(f"**AI Opportunity:** {lead.ai_opportunity}")
                    st.write(f"**Recent News:** {lead.funding_or_news}")
                    
                    if lead.key_people:
                        st.write("**Key People:**")
                        for person in lead.key_people:
                            st.write(f"- {person.name} ({person.title})")
                    
                    if lead.contact_hints:
                        st.write(f"**Contact Hints:** {lead.contact_hints}")
                
                with col2:
                    st.metric("Relevance", f"{lead.relevance_score}/10")
                    st.metric("Confidence", f"{lead.confidence_score:.2f}")
                    
                    if lead.tags:
                        st.write("**Tags:**")
                        for tag in lead.tags:
                            st.write(f"• {tag}")
                
                st.markdown('</div>', unsafe_allow_html=True)

def dashboard_tab():
    st.header("📊 Comprehensive Dashboard")
    
    if 'extraction_result' not in st.session_state or not st.session_state.extraction_result.leads:
        st.warning("Please extract leads first in the 'Lead Extraction' tab.")
        return
    
    # Display the full dashboard
    st.session_state.dashboard.display_full_dashboard(st.session_state.extraction_result)

def hot_leads_tab():
    st.header("🔥 Hot Leads")
    
    if 'extraction_result' not in st.session_state or not st.session_state.extraction_result.leads:
        st.warning("Please extract leads first in the 'Lead Extraction' tab.")
        return
    
    leads = st.session_state.extraction_result.leads
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        min_confidence = st.slider("Minimum Confidence Score", 0.0, 1.0, 0.7, 0.1)
    
    with col2:
        min_relevance = st.slider("Minimum Relevance Score", 1, 10, 7)
    
    with col3:
        top_n = st.slider("Number of Top Leads", 5, 20, 10)
    
    # Filter leads
    filtered_leads = [
        lead for lead in leads 
        if lead.confidence_score >= min_confidence and lead.relevance_score >= min_relevance
    ]
    
    st.write(f"**Showing {len(filtered_leads)} hot leads**")
    
    # Display hot leads
    st.session_state.dashboard.display_hot_leads(filtered_leads, top_n)

def export_tab():
    st.header("📥 Export & Reports")
    
    if 'extraction_result' not in st.session_state or not st.session_state.extraction_result.leads:
        st.warning("Please extract leads first in the 'Lead Extraction' tab.")
        return
    
    leads = st.session_state.extraction_result.leads
    
    # Export options
    st.subheader("Export Options")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write("**JSON Export**")
        if st.button("Generate JSON", key="json_export"):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"leads_{timestamp}.json"
            
            leads_data = [lead.dict() for lead in leads]
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(leads_data, f, indent=2, ensure_ascii=False, default=str)
            
            st.success(f"Generated {filename}")
            
            # Download button
            with open(filename, 'rb') as f:
                st.download_button(
                    label="Download JSON",
                    data=f.read(),
                    file_name=filename,
                    mime="application/json"
                )
    
    with col2:
        st.write("**CSV Export**")
        if st.button("Generate CSV", key="csv_export"):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = st.session_state.extractor.export_leads_to_csv(leads, f"leads_{timestamp}.csv")
            st.success(f"Generated {filename}")
            
            # Download button
            with open(filename, 'rb') as f:
                st.download_button(
                    label="Download CSV",
                    data=f.read(),
                    file_name=filename,
                    mime="text/csv"
                )
    
    with col3:
        st.write("**Excel Export**")
        if st.button("Generate Excel", key="excel_export"):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = st.session_state.extractor.export_leads_to_excel(leads, f"leads_{timestamp}.xlsx")
            st.success(f"Generated {filename}")
            
            # Download button
            with open(filename, 'rb') as f:
                st.download_button(
                    label="Download Excel",
                    data=f.read(),
                    file_name=filename,
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
    
    # Summary report
    st.subheader("📊 Summary Report")
    
    summary = st.session_state.extraction_result.processing_summary
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Processing Summary:**")
        st.write(f"- Total articles processed: {st.session_state.extraction_result.total_articles_processed}")
        st.write(f"- Leads found: {st.session_state.extraction_result.leads_found}")
        st.write(f"- High confidence leads: {st.session_state.extraction_result.high_confidence_leads}")
        st.write(f"- Average relevance score: {summary.get('average_relevance_score', 0):.1f}")
        st.write(f"- Average confidence score: {summary.get('average_confidence_score', 0):.2f}")
        st.write(f"- Leads with contact info: {summary.get('leads_with_contact_info', 0)}")
    
    with col2:
        st.write("**Industry Distribution:**")
        for industry, count in summary.get('industry_distribution', {}).items():
            st.write(f"- {industry}: {count}")
        
        st.write("**Confidence Distribution:**")
        conf_dist = summary.get('confidence_distribution', {})
        st.write(f"- High: {conf_dist.get('high', 0)}")
        st.write(f"- Medium: {conf_dist.get('medium', 0)}")
        st.write(f"- Low: {conf_dist.get('low', 0)}")
    
    # Top companies
    if summary.get('top_companies'):
        st.write("**Top Companies:**")
        for company in summary['top_companies']:
            st.write(f"- {company}")
    
    # Quick stats
    st.subheader("📈 Quick Statistics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Leads", len(leads))
    
    with col2:
        high_conf = len([l for l in leads if l.confidence_score >= 0.8])
        st.metric("High Confidence", high_conf)
    
    with col3:
        with_contact = len([l for l in leads if l.contact_hints and 'N/A' not in l.contact_hints])
        st.metric("With Contact Info", with_contact)
    
    with col4:
        avg_relevance = sum(lead.relevance_score for lead in leads) / len(leads) if leads else 0
        st.metric("Avg Relevance", f"{avg_relevance:.1f}")

if __name__ == "__main__":
    main()
