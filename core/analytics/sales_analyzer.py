"""
Sales analyzer module for analyzing sales data and generating insights.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class SalesAnalyzer:
    """
    A class to analyze sales data and generate business insights.
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        Initialize the SalesAnalyzer with sales data.
        
        Args:
            data (pd.DataFrame): Preprocessed sales data
        """
        self.data = data
        self.analysis_results: Dict[str, Any] = {}
        
    def analyze_sales_trends(self) -> Dict[str, Any]:
        """
        Analyze sales trends over time.
        
        Returns:
            Dict[str, Any]: Sales trend analysis results
        """
        logger.info("Analyzing sales trends...")
        
        # Find date and sales columns
        date_col = self._find_date_column()
        sales_col = self._find_sales_column()
        
        if date_col is None or sales_col is None:
            logger.warning("Could not find date or sales columns for trend analysis")
            return {}
        
        # Group by date and calculate daily sales
        daily_sales = self.data.groupby(date_col)[sales_col].sum().reset_index()
        daily_sales = daily_sales.sort_values(date_col)
        
        # Calculate trend metrics
        total_sales = daily_sales[sales_col].sum()
        avg_daily_sales = daily_sales[sales_col].mean()
        sales_growth = self._calculate_growth_rate(daily_sales[sales_col])
        
        # Find peak and low sales periods
        peak_sales = daily_sales.loc[daily_sales[sales_col].idxmax()]
        low_sales = daily_sales.loc[daily_sales[sales_col].idxmin()]
        
        trends = {
            'total_sales': total_sales,
            'avg_daily_sales': avg_daily_sales,
            'sales_growth_rate': sales_growth,
            'peak_sales': {
                'date': peak_sales[date_col],
                'amount': peak_sales[sales_col]
            },
            'low_sales': {
                'date': low_sales[date_col],
                'amount': low_sales[sales_col]
            },
            'daily_sales_data': daily_sales
        }
        
        self.analysis_results['sales_trends'] = trends
        logger.info("Sales trend analysis completed")
        return trends
    
    def analyze_seasonal_patterns(self) -> Dict[str, Any]:
        """
        Analyze seasonal patterns in sales data.
        
        Returns:
            Dict[str, Any]: Seasonal pattern analysis results
        """
        logger.info("Analyzing seasonal patterns...")
        
        date_col = self._find_date_column()
        sales_col = self._find_sales_column()
        
        if date_col is None or sales_col is None:
            logger.warning("Could not find date or sales columns for seasonal analysis")
            return {}
        
        # Extract month and quarter from date
        self.data['month'] = pd.to_datetime(self.data[date_col]).dt.month
        self.data['quarter'] = pd.to_datetime(self.data[date_col]).dt.quarter
        
        # Monthly analysis
        monthly_sales = self.data.groupby('month')[sales_col].agg(['sum', 'mean', 'count']).reset_index()
        monthly_sales.columns = ['month', 'total_sales', 'avg_sales', 'transaction_count']
        
        # Quarterly analysis
        quarterly_sales = self.data.groupby('quarter')[sales_col].agg(['sum', 'mean', 'count']).reset_index()
        quarterly_sales.columns = ['quarter', 'total_sales', 'avg_sales', 'transaction_count']
        
        # Find best and worst performing months/quarters
        best_month = monthly_sales.loc[monthly_sales['total_sales'].idxmax()]
        worst_month = monthly_sales.loc[monthly_sales['total_sales'].idxmin()]
        
        best_quarter = quarterly_sales.loc[quarterly_sales['total_sales'].idxmax()]
        worst_quarter = quarterly_sales.loc[quarterly_sales['total_sales'].idxmin()]
        
        seasonal_patterns = {
            'monthly_analysis': monthly_sales.to_dict('records'),
            'quarterly_analysis': quarterly_sales.to_dict('records'),
            'best_month': {
                'month': best_month['month'],
                'total_sales': best_month['total_sales']
            },
            'worst_month': {
                'month': worst_month['month'],
                'total_sales': worst_month['total_sales']
            },
            'best_quarter': {
                'quarter': best_quarter['quarter'],
                'total_sales': best_quarter['total_sales']
            },
            'worst_quarter': {
                'quarter': worst_quarter['quarter'],
                'total_sales': worst_quarter['total_sales']
            }
        }
        
        self.analysis_results['seasonal_patterns'] = seasonal_patterns
        logger.info("Seasonal pattern analysis completed")
        return seasonal_patterns
    
    def analyze_product_performance(self) -> Dict[str, Any]:
        """
        Analyze product performance and identify top/bottom performers.
        
        Returns:
            Dict[str, Any]: Product performance analysis results
        """
        logger.info("Analyzing product performance...")
        
        # Find product and sales columns
        product_col = self._find_product_column()
        sales_col = self._find_sales_column()
        
        if product_col is None or sales_col is None:
            logger.warning("Could not find product or sales columns for performance analysis")
            return {}
        
        # Product performance metrics
        product_performance = self.data.groupby(product_col)[sales_col].agg([
            'sum', 'mean', 'count', 'std'
        ]).reset_index()
        product_performance.columns = [
            'product', 'total_sales', 'avg_sales', 'transaction_count', 'sales_std'
        ]
        
        # Calculate sales contribution percentage
        total_sales = product_performance['total_sales'].sum()
        product_performance['sales_contribution_pct'] = (
            product_performance['total_sales'] / total_sales * 100
        )
        
        # Sort by total sales
        product_performance = product_performance.sort_values('total_sales', ascending=False)
        
        # Top and bottom performers
        top_products = product_performance.head(10)
        bottom_products = product_performance.tail(10)
        
        performance_analysis = {
            'product_performance': product_performance.to_dict('records'),
            'top_products': top_products.to_dict('records'),
            'bottom_products': bottom_products.to_dict('records'),
            'total_products': len(product_performance),
            'total_sales': total_sales
        }
        
        self.analysis_results['product_performance'] = performance_analysis
        logger.info("Product performance analysis completed")
        return performance_analysis
    
    def analyze_customer_behavior(self) -> Dict[str, Any]:
        """
        Analyze customer behavior patterns.
        
        Returns:
            Dict[str, Any]: Customer behavior analysis results
        """
        logger.info("Analyzing customer behavior...")
        
        # Find customer and sales columns
        customer_col = self._find_customer_column()
        sales_col = self._find_sales_column()
        
        if customer_col is None or sales_col is None:
            logger.warning("Could not find customer or sales columns for behavior analysis")
            return {}
        
        # Customer metrics
        customer_metrics = self.data.groupby(customer_col)[sales_col].agg([
            'sum', 'mean', 'count'
        ]).reset_index()
        customer_metrics.columns = ['customer', 'total_spent', 'avg_transaction', 'transaction_count']
        
        # Customer segmentation
        customer_metrics['customer_segment'] = pd.cut(
            customer_metrics['total_spent'],
            bins=[0, customer_metrics['total_spent'].quantile(0.25),
                  customer_metrics['total_spent'].quantile(0.75),
                  customer_metrics['total_spent'].max()],
            labels=['Low Value', 'Medium Value', 'High Value']
        )
        
        # Segment analysis
        segment_analysis = customer_metrics.groupby('customer_segment').agg({
            'total_spent': ['sum', 'mean', 'count'],
            'avg_transaction': 'mean',
            'transaction_count': 'mean'
        }).round(2)
        
        behavior_analysis = {
            'customer_metrics': customer_metrics.to_dict('records'),
            'segment_analysis': segment_analysis.to_dict(),
            'total_customers': len(customer_metrics),
            'high_value_customers': len(customer_metrics[customer_metrics['customer_segment'] == 'High Value'])
        }
        
        self.analysis_results['customer_behavior'] = behavior_analysis
        logger.info("Customer behavior analysis completed")
        return behavior_analysis
    
    def generate_summary_report(self) -> Dict[str, Any]:
        """
        Generate a comprehensive summary report of all analyses.
        
        Returns:
            Dict[str, Any]: Summary report with key insights
        """
        logger.info("Generating summary report...")
        
        summary = {
            'data_overview': {
                'total_records': len(self.data),
                'date_range': self._get_date_range(),
                'columns': list(self.data.columns)
            },
            'key_metrics': self._calculate_key_metrics(),
            'insights': self._generate_insights()
        }
        
        self.analysis_results['summary_report'] = summary
        logger.info("Summary report generated")
        return summary
    
    def _find_date_column(self) -> Optional[str]:
        """Find the date column in the dataset."""
        date_columns = ['date', 'Date', 'order_date', 'Order_Date', 'transaction_date']
        for col in date_columns:
            if col in self.data.columns:
                return col
        return None
    
    def _find_sales_column(self) -> Optional[str]:
        """Find the sales column in the dataset."""
        sales_columns = ['sales', 'Sales', 'revenue', 'Revenue', 'amount', 'Amount']
        for col in sales_columns:
            if col in self.data.columns:
                return col
        return None
    
    def _find_product_column(self) -> Optional[str]:
        """Find the product column in the dataset."""
        product_columns = ['product', 'Product', 'item', 'Item', 'product_name']
        for col in product_columns:
            if col in self.data.columns:
                return col
        return None
    
    def _find_customer_column(self) -> Optional[str]:
        """Find the customer column in the dataset."""
        customer_columns = ['customer', 'Customer', 'customer_id', 'Customer_ID', 'client']
        for col in customer_columns:
            if col in self.data.columns:
                return col
        return None
    
    def _calculate_growth_rate(self, series: pd.Series) -> float:
        """Calculate growth rate for a time series."""
        if len(series) < 2:
            return 0.0
        
        first_value = series.iloc[0]
        last_value = series.iloc[-1]
        
        if first_value == 0:
            return 0.0
        
        return ((last_value - first_value) / first_value) * 100
    
    def _get_date_range(self) -> Dict[str, Any]:
        """Get the date range of the data."""
        date_col = self._find_date_column()
        if date_col is None:
            return {}
        
        date_series = pd.to_datetime(self.data[date_col])
        return {
            'start_date': date_series.min().strftime('%Y-%m-%d'),
            'end_date': date_series.max().strftime('%Y-%m-%d'),
            'duration_days': (date_series.max() - date_series.min()).days
        }
    
    def _calculate_key_metrics(self) -> Dict[str, Any]:
        """Calculate key business metrics."""
        sales_col = self._find_sales_column()
        if sales_col is None:
            return {}
        
        sales_data = self.data[sales_col]
        return {
            'total_sales': sales_data.sum(),
            'average_sales': sales_data.mean(),
            'median_sales': sales_data.median(),
            'max_sales': sales_data.max(),
            'min_sales': sales_data.min(),
            'sales_std': sales_data.std()
        }
    
    def _generate_insights(self) -> List[str]:
        """Generate business insights from the analysis."""
        insights = []
        
        # Add insights based on available analysis results
        if 'sales_trends' in self.analysis_results:
            trends = self.analysis_results['sales_trends']
            if trends.get('sales_growth_rate', 0) > 0:
                insights.append(f"Sales are growing at {trends['sales_growth_rate']:.2f}%")
            else:
                insights.append(f"Sales are declining at {abs(trends['sales_growth_rate']):.2f}%")
        
        if 'product_performance' in self.analysis_results:
            perf = self.analysis_results['product_performance']
            insights.append(f"Top product contributes {perf['top_products'][0]['sales_contribution_pct']:.2f}% of total sales")
        
        return insights
