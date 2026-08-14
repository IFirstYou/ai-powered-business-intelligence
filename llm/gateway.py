"""
LLM application for generating business insights.
Uses OpenAI GPT models for intelligent analysis and recommendations.
"""

import logging
from typing import Dict, List, Any, Optional
import json
import os
from datetime import datetime

try:
    import openai
    from openai import OpenAI
except ImportError:
    logging.warning("OpenAI library not installed. LLM features will be limited.")

logger = logging.getLogger(__name__)


class InsightGenerator:
    """
    A class to generate AI-powered business insights using LLM.
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        """
        Initialize the InsightGenerator.
        
        Args:
            api_key (str, optional): OpenAI API key
            model (str): OpenAI model to use
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.model = model
        self.client = None
        
        if self.api_key:
            try:
                self.client = OpenAI(api_key=self.api_key)
                logger.info("OpenAI client initialized successfully")
            except Exception as e:
                logger.error(f"Error initializing OpenAI client: {str(e)}")
        else:
            logger.warning("No OpenAI API key provided. LLM features will be limited.")
    
    def generate_sales_insights(self, sales_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate insights from sales data analysis.
        
        Args:
            sales_data (Dict[str, Any]): Sales analysis results
            
        Returns:
            Dict[str, Any]: Generated insights
        """
        if not self.client:
            return self._generate_fallback_insights(sales_data)
        
        try:
            # Prepare context for the LLM
            context = self._prepare_sales_context(sales_data)
            
            prompt = f"""
            As a business intelligence analyst, analyze the following sales data and provide actionable insights:
            
            {context}
            
            Please provide:
            1. Key findings and trends
            2. Business opportunities
            3. Potential risks or concerns
            4. Strategic recommendations
            5. Next steps for improvement
            
            Format your response as a structured business report.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert business intelligence analyst with deep knowledge of sales analytics and business strategy."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            insights = {
                'generated_at': datetime.now().isoformat(),
                'model_used': self.model,
                'insights': response.choices[0].message.content,
                'metadata': {
                    'prompt_tokens': response.usage.prompt_tokens,
                    'completion_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                }
            }
            
            logger.info("Generated AI insights successfully")
            return insights
            
        except Exception as e:
            logger.error(f"Error generating insights: {str(e)}")
            return self._generate_fallback_insights(sales_data)
    
    def generate_document_insights(self, document_context: str, query: str) -> Dict[str, Any]:
        """
        Generate insights based on document context and query.
        
        Args:
            document_context (str): Relevant document content
            query (str): User query or question
            
        Returns:
            Dict[str, Any]: Generated insights
        """
        if not self.client:
            return self._generate_fallback_document_insights(document_context, query)
        
        try:
            prompt = f"""
            Based on the following document content, answer the user's question and provide additional insights:
            
            Document Content:
            {document_context}
            
            User Question: {query}
            
            Please provide:
            1. Direct answer to the question
            2. Additional relevant insights from the document
            3. Key takeaways
            4. Related recommendations
            
            Be specific and cite relevant information from the document.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert document analyst who can extract insights and answer questions based on document content."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.5
            )
            
            insights = {
                'generated_at': datetime.now().isoformat(),
                'model_used': self.model,
                'query': query,
                'response': response.choices[0].message.content,
                'metadata': {
                    'prompt_tokens': response.usage.prompt_tokens,
                    'completion_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                }
            }
            
            logger.info("Generated document insights successfully")
            return insights
            
        except Exception as e:
            logger.error(f"Error generating document insights: {str(e)}")
            return self._generate_fallback_document_insights(document_context, query)
    
    def generate_business_recommendations(self, analysis_results: Dict[str, Any]) -> List[str]:
        """
        Generate business recommendations based on analysis results.
        
        Args:
            analysis_results (Dict[str, Any]): Analysis results from various modules
            
        Returns:
            List[str]: List of business recommendations
        """
        if not self.client:
            return self._generate_fallback_recommendations(analysis_results)
        
        try:
            context = self._prepare_recommendation_context(analysis_results)
            
            prompt = f"""
            Based on the following business analysis results, provide 5-7 specific, actionable recommendations:
            
            {context}
            
            Focus on:
            - Revenue optimization opportunities
            - Cost reduction strategies
            - Customer experience improvements
            - Operational efficiency gains
            - Risk mitigation strategies
            
            Make recommendations specific and measurable.
            """
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a senior business consultant specializing in data-driven recommendations and strategic planning."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=600,
                temperature=0.6
            )
            
            # Parse recommendations from response
            recommendations = self._parse_recommendations(response.choices[0].message.content)
            
            logger.info(f"Generated {len(recommendations)} business recommendations")
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {str(e)}")
            return self._generate_fallback_recommendations(analysis_results)
    
    def _prepare_sales_context(self, sales_data: Dict[str, Any]) -> str:
        """Prepare sales data context for LLM."""
        context_parts = []
        
        if 'sales_trends' in sales_data:
            trends = sales_data['sales_trends']
            context_parts.append(f"Sales Trends: Total sales ${trends.get('total_sales', 0):,.2f}, Growth rate {trends.get('sales_growth_rate', 0):.2f}%")
        
        if 'product_performance' in sales_data:
            perf = sales_data['product_performance']
            context_parts.append(f"Product Performance: {perf.get('total_products', 0)} products analyzed")
        
        if 'customer_behavior' in sales_data:
            behavior = sales_data['customer_behavior']
            context_parts.append(f"Customer Analysis: {behavior.get('total_customers', 0)} customers, {behavior.get('high_value_customers', 0)} high-value customers")
        
        return "\n".join(context_parts)
    
    def _prepare_recommendation_context(self, analysis_results: Dict[str, Any]) -> str:
        """Prepare context for recommendation generation."""
        context_parts = []
        
        for analysis_type, results in analysis_results.items():
            if isinstance(results, dict):
                context_parts.append(f"{analysis_type.replace('_', ' ').title()}: {json.dumps(results, default=str)[:200]}...")
        
        return "\n".join(context_parts)
    
    def _parse_recommendations(self, response: str) -> List[str]:
        """Parse recommendations from LLM response."""
        recommendations = []
        lines = response.split('\n')
        
        for line in lines:
            line = line.strip()
            if line and (line.startswith('-') or line.startswith('•') or line.startswith('1.') or line.startswith('2.') or line.startswith('3.') or line.startswith('4.') or line.startswith('5.')):
                # Clean up the recommendation
                rec = line.lstrip('-•123456789. ').strip()
                if rec:
                    recommendations.append(rec)
        
        return recommendations[:7]  # Limit to 7 recommendations
    
    def _generate_fallback_insights(self, sales_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate fallback insights without LLM."""
        insights = {
            'generated_at': datetime.now().isoformat(),
            'model_used': 'fallback',
            'insights': 'AI insights generation requires OpenAI API key. Please configure your API key to enable advanced insights.',
            'metadata': {'fallback': True}
        }
        return insights
    
    def _generate_fallback_document_insights(self, document_context: str, query: str) -> Dict[str, Any]:
        """Generate fallback document insights."""
        return {
            'generated_at': datetime.now().isoformat(),
            'model_used': 'fallback',
            'query': query,
            'response': f'Document analysis requires OpenAI API key. Query: "{query}" | Context length: {len(document_context)} characters',
            'metadata': {'fallback': True}
        }
    
    def _generate_fallback_recommendations(self, analysis_results: Dict[str, Any]) -> List[str]:
        """Generate fallback recommendations."""
        return [
            "Configure OpenAI API key for AI-powered recommendations",
            "Review data quality and completeness",
            "Consider implementing automated reporting",
            "Explore advanced analytics techniques",
            "Focus on data-driven decision making"
        ]
