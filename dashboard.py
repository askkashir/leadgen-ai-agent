import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Dict, Any
from datetime import datetime, timedelta
from models import Lead, LeadExtractionResult
import numpy as np

class LeadDashboard:
    def __init__(self):
        self.setup_plotting_style()
    
    def setup_plotting_style(self):
        """Setup consistent plotting style"""
        plt.style.use('seaborn-v0_8')
        sns.set_palette("husl")
    
    def display_overview_metrics(self, result: LeadExtractionResult):
        """Display overview metrics cards"""
        st.subheader("📊 Pipeline Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Articles Processed",
                value=result.total_articles_processed,
                delta=None
            )
        
        with col2:
            st.metric(
                label="Leads Found",
                value=result.leads_found,
                delta=f"{result.high_confidence_leads} high confidence"
            )
        
        with col3:
            avg_confidence = np.mean([lead.confidence_score for lead in result.leads]) if result.leads else 0
            st.metric(
                label="Avg Confidence Score",
                value=f"{avg_confidence:.2f}",
                delta=None
            )
        
        with col4:
            success_rate = (result.leads_found / result.total_articles_processed * 100) if result.total_articles_processed > 0 else 0
            st.metric(
                label="Success Rate",
                value=f"{success_rate:.1f}%",
                delta=None
            )
    
    def display_industry_analysis(self, leads: List[Lead]):
        """Display industry distribution and analysis"""
        if not leads:
            st.warning("No leads available for industry analysis")
            return
        
        st.subheader("🏭 Industry Analysis")
        
        # Industry distribution
        industry_data = {}
        for lead in leads:
            industry = lead.industry.value
            if industry not in industry_data:
                industry_data[industry] = {
                    'count': 0,
                    'avg_confidence': 0,
                    'total_confidence': 0
                }
            industry_data[industry]['count'] += 1
            industry_data[industry]['total_confidence'] += lead.confidence_score
        
        # Calculate average confidence
        for industry in industry_data:
            industry_data[industry]['avg_confidence'] = (
                industry_data[industry]['total_confidence'] / industry_data[industry]['count']
            )
        
        # Create charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Pie chart
            fig_pie = px.pie(
                values=list(industry_data.values()),
                names=list(industry_data.keys()),
                title="Leads by Industry",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            # Bar chart with confidence scores
            industries = list(industry_data.keys())
            counts = [industry_data[industry]['count'] for industry in industries]
            confidences = [industry_data[industry]['avg_confidence'] for industry in industries]
            
            fig_bar = go.Figure()
            fig_bar.add_trace(go.Bar(
                x=industries,
                y=counts,
                name='Lead Count',
                marker_color='lightblue'
            ))
            
            # Add confidence scores as secondary y-axis
            fig_bar.add_trace(go.Scatter(
                x=industries,
                y=confidences,
                mode='lines+markers',
                name='Avg Confidence',
                yaxis='y2',
                line=dict(color='red', width=3)
            ))
            
            fig_bar.update_layout(
                title="Leads by Industry with Confidence Scores",
                xaxis_title="Industry",
                yaxis_title="Lead Count",
                yaxis2=dict(title="Average Confidence Score", overlaying="y", side="right"),
                hovermode='x unified'
            )
            
            st.plotly_chart(fig_bar, use_container_width=True)
    
    def display_confidence_analysis(self, leads: List[Lead]):
        """Display confidence score analysis"""
        if not leads:
            st.warning("No leads available for confidence analysis")
            return
        
        st.subheader("🎯 Confidence Score Analysis")
        
        confidence_scores = [lead.confidence_score for lead in leads]
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Histogram
            fig_hist = px.histogram(
                x=confidence_scores,
                nbins=20,
                title="Distribution of Confidence Scores",
                labels={'x': 'Confidence Score', 'y': 'Number of Leads'},
                color_discrete_sequence=['lightcoral']
            )
            fig_hist.add_vline(x=np.mean(confidence_scores), line_dash="dash", line_color="red", 
                             annotation_text=f"Mean: {np.mean(confidence_scores):.2f}")
            st.plotly_chart(fig_hist, use_container_width=True)
        
        with col2:
            # Box plot
            fig_box = px.box(
                y=confidence_scores,
                title="Confidence Score Distribution",
                labels={'y': 'Confidence Score'}
            )
            st.plotly_chart(fig_box, use_container_width=True)
        
        # Confidence categories
        high_conf = len([l for l in leads if l.confidence_score >= 0.8])
        medium_conf = len([l for l in leads if 0.6 <= l.confidence_score < 0.8])
        low_conf = len([l for l in leads if l.confidence_score < 0.6])
        
        st.write("**Confidence Categories:**")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("High Confidence (≥0.8)", high_conf, f"{high_conf/len(leads)*100:.1f}%")
        with col2:
            st.metric("Medium Confidence (0.6-0.8)", medium_conf, f"{medium_conf/len(leads)*100:.1f}%")
        with col3:
            st.metric("Low Confidence (<0.6)", low_conf, f"{low_conf/len(leads)*100:.1f}%")
    
    def display_hot_leads(self, leads: List[Lead], top_n: int = 5):
        """Display top hot leads"""
        if not leads:
            st.warning("No leads available")
            return
        
        st.subheader(f"🔥 Top {top_n} Hot Leads")
        
        # Sort by confidence score and relevance
        hot_leads = sorted(leads, key=lambda x: (x.confidence_score, x.relevance_score), reverse=True)[:top_n]
        
        for i, lead in enumerate(hot_leads, 1):
            with st.container():
                st.markdown(f"### {i}. {lead.company}")
                
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.write(f"**Industry:** {lead.industry.value}")
                    st.write(f"**AI Opportunity:** {lead.ai_opportunity}")
                    st.write(f"**Recent News:** {lead.funding_or_news}")
                    
                    if lead.key_people:
                        st.write("**Key People:**")
                        for person in lead.key_people:
                            st.write(f"- {person.name} ({person.title})")
                
                with col2:
                    st.metric("Confidence", f"{lead.confidence_score:.2f}")
                    st.metric("Relevance", f"{lead.relevance_score}/10")
                
                with col3:
                    if lead.contact_hints and 'N/A' not in lead.contact_hints:
                        st.success("✅ Contact Info Available")
                    else:
                        st.warning("⚠️ Limited Contact Info")
                    
                    if st.button(f"View Article", key=f"article_{i}"):
                        st.markdown(f"[Open Article]({lead.source_article})")
                
                st.divider()
    
    def display_contact_analysis(self, leads: List[Lead]):
        """Display contact information analysis"""
        if not leads:
            st.warning("No leads available for contact analysis")
            return
        
        st.subheader("📞 Contact Information Analysis")
        
        # Analyze contact completeness
        contact_stats = {
            'total_leads': len(leads),
            'with_email': 0,
            'with_phone': 0,
            'with_website': 0,
            'complete_contact': 0
        }
        
        for lead in leads:
            contact_hints = lead.contact_hints.lower()
            has_email = 'email:' in contact_hints and 'n/a' not in contact_hints
            has_phone = 'phone:' in contact_hints and 'n/a' not in contact_hints
            has_website = 'website:' in contact_hints and 'n/a' not in contact_hints
            
            if has_email:
                contact_stats['with_email'] += 1
            if has_phone:
                contact_stats['with_phone'] += 1
            if has_website:
                contact_stats['with_website'] += 1
            if has_email and has_phone and has_website:
                contact_stats['complete_contact'] += 1
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("With Email", contact_stats['with_email'], 
                     f"{contact_stats['with_email']/contact_stats['total_leads']*100:.1f}%")
        with col2:
            st.metric("With Phone", contact_stats['with_phone'], 
                     f"{contact_stats['with_phone']/contact_stats['total_leads']*100:.1f}%")
        with col3:
            st.metric("With Website", contact_stats['with_website'], 
                     f"{contact_stats['with_website']/contact_stats['total_leads']*100:.1f}%")
        with col4:
            st.metric("Complete Contact", contact_stats['complete_contact'], 
                     f"{contact_stats['complete_contact']/contact_stats['total_leads']*100:.1f}%")
        
        # Contact completeness chart
        contact_data = {
            'Email': contact_stats['with_email'],
            'Phone': contact_stats['with_phone'],
            'Website': contact_stats['with_website'],
            'Complete': contact_stats['complete_contact']
        }
        
        fig = px.bar(
            x=list(contact_data.keys()),
            y=list(contact_data.values()),
            title="Contact Information Completeness",
            labels={'x': 'Contact Type', 'y': 'Number of Leads'},
            color=list(contact_data.values()),
            color_continuous_scale='viridis'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    def display_trend_analysis(self, leads: List[Lead]):
        """Display trend analysis over time"""
        if not leads:
            st.warning("No leads available for trend analysis")
            return
        
        st.subheader("📈 Trend Analysis")
        
        # Group leads by extraction date
        leads_by_date = {}
        for lead in leads:
            date = lead.extraction_date.date()
            if date not in leads_by_date:
                leads_by_date[date] = []
            leads_by_date[date].append(lead)
        
        # Create trend data
        dates = sorted(leads_by_date.keys())
        lead_counts = [len(leads_by_date[date]) for date in dates]
        avg_confidence = [np.mean([lead.confidence_score for lead in leads_by_date[date]]) for date in dates]
        
        # Create trend chart
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Scatter(x=dates, y=lead_counts, name="Lead Count", line=dict(color='blue')),
            secondary_y=False,
        )
        
        fig.add_trace(
            go.Scatter(x=dates, y=avg_confidence, name="Avg Confidence", line=dict(color='red')),
            secondary_y=True,
        )
        
        fig.update_xaxes(title_text="Date")
        fig.update_yaxes(title_text="Lead Count", secondary_y=False)
        fig.update_yaxes(title_text="Average Confidence Score", secondary_y=True)
        fig.update_layout(title_text="Lead Discovery Trends Over Time")
        
        st.plotly_chart(fig, use_container_width=True)
    
    def display_export_options(self, leads: List[Lead]):
        """Display export options and download buttons"""
        if not leads:
            st.warning("No leads available for export")
            return
        
        st.subheader("📥 Export Options")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**CSV Export**")
            if st.button("Generate CSV", key="csv_export"):
                # Convert leads to CSV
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
                csv = df.to_csv(index=False)
                
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"leads_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        
        with col2:
            st.write("**Excel Export**")
            if st.button("Generate Excel", key="excel_export"):
                # Convert leads to Excel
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
                
                # Create Excel file in memory
                from io import BytesIO
                output = BytesIO()
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    df.to_excel(writer, index=False, sheet_name='Leads')
                
                st.download_button(
                    label="Download Excel",
                    data=output.getvalue(),
                    file_name=f"leads_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
    
    def display_full_dashboard(self, result: LeadExtractionResult):
        """Display the complete dashboard"""
        if not result.leads:
            st.warning("No leads found. Please run the lead extraction process first.")
            return
        
        # Overview metrics
        self.display_overview_metrics(result)
        
        st.divider()
        
        # Industry analysis
        self.display_industry_analysis(result.leads)
        
        st.divider()
        
        # Confidence analysis
        self.display_confidence_analysis(result.leads)
        
        st.divider()
        
        # Hot leads
        self.display_hot_leads(result.leads)
        
        st.divider()
        
        # Contact analysis
        self.display_contact_analysis(result.leads)
        
        st.divider()
        
        # Trend analysis
        self.display_trend_analysis(result.leads)
        
        st.divider()
        
        # Export options
        self.display_export_options(result.leads)



