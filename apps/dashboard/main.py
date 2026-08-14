"""
AI-Powered Business Intelligence Dashboard
Main Streamlit application for the BI dashboard.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from core.analytics import DataLoader, SalesAnalyzer

st.set_page_config(
    page_title="AI-Powered Business Intelligence Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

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
    .insight-box {
        background-color: #e8f4fd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


def main():
    """Main dashboard application."""
    
    st.markdown('<h1 class="main-header">📊 AI-Powered Business Intelligence Dashboard</h1>', unsafe_allow_html=True)
    
    with st.sidebar:
        st.header("🔧 Dashboard Controls")
        
        st.subheader("📁 Data Source")
        data_source = st.selectbox(
            "Select Data Source",
            ["Sales Data", "Upload Custom Data"],
            help="Choose your data source for analysis"
        )
        
        st.subheader("📈 Analysis Type")
        analysis_type = st.multiselect(
            "Select Analysis Types",
            ["Sales Trends", "Product Performance", "Customer Behavior", "Seasonal Patterns"],
            default=["Sales Trends", "Product Performance"],
            help="Choose which analyses to perform"
        )
        
        st.subheader("📅 Date Range")
        date_range = st.date_input(
            "Select Date Range",
            value=(datetime.now() - timedelta(days=365), datetime.now()),
            help="Filter data by date range"
        )
    
    if data_source == "Sales Data":
        try:
            data_path = os.path.join(project_root, "data", "raw", "sales_data.csv")
            
            if os.path.exists(data_path):
                loader = DataLoader(data_path)
                raw_data = loader.load_data()
                processed_data = loader.preprocess_data()
                
                analyzer = SalesAnalyzer(processed_data)
                
                st.header("📊 Data Overview")
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Total Records", f"{len(processed_data):,}")
                
                with col2:
                    st.metric("Date Range", f"{processed_data.iloc[0, 0]} to {processed_data.iloc[-1, 0]}")
                
                with col3:
                    st.metric("Unique Products", f"{processed_data['Product'].nunique() if 'Product' in processed_data.columns else 'N/A'}")
                
                with col4:
                    st.metric("Total Sales", f"${processed_data['Sales'].sum():,.2f}" if 'Sales' in processed_data.columns else "N/A")
                
                if "Sales Trends" in analysis_type:
                    display_sales_trends(analyzer)
                
                if "Product Performance" in analysis_type:
                    display_product_performance(analyzer)
                
                if "Customer Behavior" in analysis_type:
                    display_customer_behavior(analyzer)
                
                if "Seasonal Patterns" in analysis_type:
                    display_seasonal_patterns(analyzer)
                
                display_ai_insights(analyzer)
                
            else:
                st.error("Sales data file not found. Please ensure sales_data.csv is in the data/raw directory.")
                st.info("You can upload your own data using the 'Upload Custom Data' option.")
                
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
            st.info("Please check your data file format and try again.")
    
    elif data_source == "Upload Custom Data":
        st.header("📤 Upload Your Data")
        
        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type="csv",
            help="Upload your sales data in CSV format"
        )
        
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                st.success(f"Successfully loaded {len(df)} records")
                
                st.subheader("📋 Data Preview")
                st.dataframe(df.head(10))
                
                st.subheader("📊 Data Information")
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Data Shape:**", df.shape)
                    st.write("**Columns:**", list(df.columns))
                
                with col2:
                    st.write("**Missing Values:**")
                    missing_data = df.isnull().sum()
                    st.write(missing_data[missing_data > 0])
                
            except Exception as e:
                st.error(f"Error processing uploaded file: {str(e)}")


def display_sales_trends(analyzer):
    """Display sales trends analysis."""
    st.header("📈 Sales Trends Analysis")
    
    try:
        trends = analyzer.analyze_sales_trends()
        
        if trends:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric(
                    "Total Sales",
                    f"${trends['total_sales']:,.2f}",
                    delta=f"{trends['sales_growth_rate']:.2f}%"
                )
            
            with col2:
                st.metric(
                    "Average Daily Sales",
                    f"${trends['avg_daily_sales']:,.2f}"
                )
            
            with col3:
                st.metric(
                    "Growth Rate",
                    f"{trends['sales_growth_rate']:.2f}%"
                )
            
            if 'daily_sales_data' in trends:
                fig = px.line(
                    trends['daily_sales_data'],
                    x=trends['daily_sales_data'].columns[0],
                    y=trends['daily_sales_data'].columns[1],
                    title="Daily Sales Trend",
                    labels={'x': 'Date', 'y': 'Sales Amount'}
                )
                st.plotly_chart(fig, use_container_width=True)
        
    except Exception as e:
        st.error(f"Error analyzing sales trends: {str(e)}")


def display_product_performance(analyzer):
    """Display product performance analysis."""
    st.header("🏆 Product Performance Analysis")
    
    try:
        performance = analyzer.analyze_product_performance()
        
        if performance:
            st.subheader("🥇 Top Performing Products")
            top_products = performance.get('top_products', [])
            if top_products:
                df_top = pd.DataFrame(top_products)
                st.dataframe(df_top, use_container_width=True)
                
                fig = px.bar(
                    df_top.head(10),
                    x='product',
                    y='total_sales',
                    title="Top 10 Products by Sales",
                    labels={'product': 'Product', 'total_sales': 'Total Sales'}
                )
                fig.update_layout(xaxis_tickangle=45)
                st.plotly_chart(fig, use_container_width=True)
        
    except Exception as e:
        st.error(f"Error analyzing product performance: {str(e)}")


def display_customer_behavior(analyzer):
    """Display customer behavior analysis."""
    st.header("👥 Customer Behavior Analysis")
    
    try:
        behavior = analyzer.analyze_customer_behavior()
        
        if behavior:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Customers", behavior.get('total_customers', 0))
            
            with col2:
                st.metric("High Value Customers", behavior.get('high_value_customers', 0))
            
            with col3:
                st.metric("Customer Segments", len(behavior.get('segment_analysis', {})))
            
            if 'customer_metrics' in behavior:
                df_customers = pd.DataFrame(behavior['customer_metrics'])
                st.subheader("Customer Segmentation")
                st.dataframe(df_customers.head(10), use_container_width=True)
        
    except Exception as e:
        st.error(f"Error analyzing customer behavior: {str(e)}")


def display_seasonal_patterns(analyzer):
    """Display seasonal patterns analysis."""
    st.header("📅 Seasonal Patterns Analysis")
    
    try:
        seasonal = analyzer.analyze_seasonal_patterns()
        
        if seasonal:
            if 'monthly_analysis' in seasonal:
                st.subheader("📊 Monthly Sales Analysis")
                df_monthly = pd.DataFrame(seasonal['monthly_analysis'])
                
                fig = px.bar(
                    df_monthly,
                    x='month',
                    y='total_sales',
                    title="Monthly Sales Distribution",
                    labels={'month': 'Month', 'total_sales': 'Total Sales'}
                )
                st.plotly_chart(fig, use_container_width=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🥇 Best Month")
                best_month = seasonal.get('best_month', {})
                if best_month:
                    st.metric(
                        f"Month {best_month.get('month', 'N/A')}",
                        f"${best_month.get('total_sales', 0):,.2f}"
                    )
            
            with col2:
                st.subheader("📉 Worst Month")
                worst_month = seasonal.get('worst_month', {})
                if worst_month:
                    st.metric(
                        f"Month {worst_month.get('month', 'N/A')}",
                        f"${worst_month.get('total_sales', 0):,.2f}"
                    )
        
    except Exception as e:
        st.error(f"Error analyzing seasonal patterns: {str(e)}")


def display_ai_insights(analyzer):
    """Display AI-generated insights."""
    st.header("🤖 AI-Powered Insights")
    
    try:
        summary = analyzer.generate_summary_report()
        
        if summary and 'insights' in summary:
            insights = summary['insights']
            
            for insight in insights:
                st.markdown(f"""
                <div class="insight-box">
                    <strong>💡 Insight:</strong> {insight}
                </div>
                """, unsafe_allow_html=True)
        
        if 'key_metrics' in summary:
            st.subheader("📊 Key Business Metrics")
            metrics = summary['key_metrics']
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Sales", f"${metrics.get('total_sales', 0):,.2f}")
            
            with col2:
                st.metric("Average Sales", f"${metrics.get('average_sales', 0):,.2f}")
            
            with col3:
                st.metric("Max Sales", f"${metrics.get('max_sales', 0):,.2f}")
            
            with col4:
                st.metric("Sales Std Dev", f"${metrics.get('sales_std', 0):,.2f}")
    
    except Exception as e:
        st.error(f"Error generating AI insights: {str(e)}")


if __name__ == "__main__":
    main()
