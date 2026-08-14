"""
Data loader module for loading and preprocessing sales data.
"""

import pandas as pd
import numpy as np
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class DataLoader:
    """
    A class to load and preprocess sales data from various sources.
    """
    
    def __init__(self, data_path: str):
        """
        Initialize the DataLoader with the path to the data file.
        
        Args:
            data_path (str): Path to the sales data file
        """
        self.data_path = data_path
        self.data: Optional[pd.DataFrame] = None
        
    def load_data(self) -> pd.DataFrame:
        """
        Load sales data from CSV file.
        
        Returns:
            pd.DataFrame: Loaded sales data
        """
        try:
            self.data = pd.read_csv(self.data_path)
            logger.info(f"Successfully loaded data from {self.data_path}")
            logger.info(f"Data shape: {self.data.shape}")
            return self.data
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise
    
    def preprocess_data(self) -> pd.DataFrame:
        """
        Preprocess the loaded data by handling missing values, 
        converting data types, and creating derived features.
        
        Returns:
            pd.DataFrame: Preprocessed data
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load_data() first.")
        
        # Create a copy to avoid modifying original data
        processed_data = self.data.copy()
        
        # Handle missing values
        processed_data = self._handle_missing_values(processed_data)
        
        # Convert data types
        processed_data = self._convert_data_types(processed_data)
        
        # Create derived features
        processed_data = self._create_derived_features(processed_data)
        
        logger.info("Data preprocessing completed")
        return processed_data
    
    def _handle_missing_values(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Handle missing values in the dataset.
        
        Args:
            data (pd.DataFrame): Input data
            
        Returns:
            pd.DataFrame: Data with missing values handled
        """
        # Log missing values before handling
        missing_values = data.isnull().sum()
        if missing_values.sum() > 0:
            logger.info(f"Missing values found:\n{missing_values[missing_values > 0]}")
        
        # Handle missing values based on column type
        for column in data.columns:
            if data[column].dtype == 'object':
                # For categorical columns, fill with mode
                mode_value = data[column].mode()
                if len(mode_value) > 0:
                    data[column].fillna(mode_value[0], inplace=True)
                else:
                    data[column].fillna('Unknown', inplace=True)
            else:
                # For numerical columns, fill with median
                data[column].fillna(data[column].median(), inplace=True)
        
        return data
    
    def _convert_data_types(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Convert data types to appropriate formats.
        
        Args:
            data (pd.DataFrame): Input data
            
        Returns:
            pd.DataFrame: Data with converted types
        """
        # Convert date columns if they exist
        date_columns = ['date', 'Date', 'order_date', 'Order_Date']
        for col in date_columns:
            if col in data.columns:
                data[col] = pd.to_datetime(data[col], errors='coerce')
                logger.info(f"Converted {col} to datetime")
        
        # Convert numeric columns
        numeric_columns = ['sales', 'Sales', 'revenue', 'Revenue', 'quantity', 'Quantity']
        for col in numeric_columns:
            if col in data.columns:
                data[col] = pd.to_numeric(data[col], errors='coerce')
                logger.info(f"Converted {col} to numeric")
        
        return data
    
    def _create_derived_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Create derived features from existing data.
        
        Args:
            data (pd.DataFrame): Input data
            
        Returns:
            pd.DataFrame: Data with derived features
        """
        # Extract date features if date column exists
        date_columns = ['date', 'Date', 'order_date', 'Order_Date']
        for col in date_columns:
            if col in data.columns and data[col].dtype == 'datetime64[ns]':
                data[f'{col}_year'] = data[col].dt.year
                data[f'{col}_month'] = data[col].dt.month
                data[f'{col}_day'] = data[col].dt.day
                data[f'{col}_dayofweek'] = data[col].dt.dayofweek
                data[f'{col}_quarter'] = data[col].dt.quarter
                logger.info(f"Created date features for {col}")
        
        return data
    
    def get_data_info(self) -> Dict[str, Any]:
        """
        Get information about the loaded data.
        
        Returns:
            Dict[str, Any]: Data information including shape, columns, and basic statistics
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load_data() first.")
        
        info = {
            'shape': self.data.shape,
            'columns': list(self.data.columns),
            'dtypes': self.data.dtypes.to_dict(),
            'missing_values': self.data.isnull().sum().to_dict(),
            'memory_usage': self.data.memory_usage(deep=True).sum()
        }
        
        return info
    
    def save_processed_data(self, output_path: str) -> None:
        """
        Save the processed data to a CSV file.
        
        Args:
            output_path (str): Path to save the processed data
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load_data() first.")
        
        self.data.to_csv(output_path, index=False)
        logger.info(f"Processed data saved to {output_path}")
