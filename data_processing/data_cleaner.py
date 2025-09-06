"""
Data Cleaning and Processing Pipeline
Cleans and structures scraped data from B2B marketplaces
"""

import pandas as pd
import numpy as np
import json
import re
import logging
from typing import Dict, List, Any
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataCleaner:
    def __init__(self):
        self.cleaned_data = None
        
    def load_data(self, json_file: str = 'real_indiamart_data.json') -> pd.DataFrame:
        """Load scraped data from JSON file"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            df = pd.DataFrame(data)
            logger.info(f"Loaded {len(df)} records from {json_file}")
            return df
            
        except FileNotFoundError:
            logger.error(f"File {json_file} not found")
            return pd.DataFrame()
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            return pd.DataFrame()
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text data"""
        if pd.isna(text) or text == '':
            return ''
            
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', str(text)).strip()
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\,\-\$₹]', '', text)
        
        return text
    
    def extract_price_numeric(self, price_text: str) -> float:
        """Extract numeric price from price text"""
        if pd.isna(price_text) or price_text == '':
            return np.nan
            
        # Remove currency symbols and extract numbers
        price_clean = re.sub(r'[^\d\.\,]', '', str(price_text))
        
        # Handle comma-separated thousands
        price_clean = price_clean.replace(',', '')
        
        try:
            return float(price_clean)
        except:
            return np.nan
    
    def extract_location_info(self, location: str) -> Dict[str, str]:
        """Extract city, state, and country from location string"""
        if pd.isna(location) or location == '':
            return {'city': '', 'state': '', 'country': 'India'}
            
        location_clean = self.clean_text(location)
        
        # Common Indian states
        indian_states = [
            'Maharashtra', 'Karnataka', 'Tamil Nadu', 'Gujarat', 'Rajasthan',
            'Uttar Pradesh', 'West Bengal', 'Madhya Pradesh', 'Andhra Pradesh',
            'Telangana', 'Kerala', 'Haryana', 'Punjab', 'Delhi', 'Bihar',
            'Odisha', 'Assam', 'Jharkhand', 'Chhattisgarh', 'Himachal Pradesh',
            'Uttarakhand', 'Goa', 'Manipur', 'Meghalaya', 'Mizoram',
            'Nagaland', 'Sikkim', 'Tripura', 'Arunachal Pradesh'
        ]
        
        # Common Indian cities
        indian_cities = [
            'Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Ahmedabad',
            'Chennai', 'Kolkata', 'Surat', 'Pune', 'Jaipur', 'Lucknow',
            'Kanpur', 'Nagpur', 'Indore', 'Thane', 'Bhopal', 'Visakhapatnam',
            'Pimpri-Chinchwad', 'Patna', 'Vadodara', 'Ghaziabad', 'Ludhiana',
            'Agra', 'Nashik', 'Faridabad', 'Meerut', 'Rajkot', 'Kalyan-Dombivali',
            'Vasai-Virar', 'Varanasi', 'Srinagar', 'Aurangabad', 'Navi Mumbai',
            'Solapur', 'Vijayawada', 'Kolhapur', 'Amritsar', 'Nashik', 'Sangli'
        ]
        
        city = ''
        state = ''
        country = 'India'
        
        # Check for state
        for state_name in indian_states:
            if state_name.lower() in location_clean.lower():
                state = state_name
                break
        
        # Check for city
        for city_name in indian_cities:
            if city_name.lower() in location_clean.lower():
                city = city_name
                break
        
        return {'city': city, 'state': state, 'country': country}
    
    def categorize_products(self, title: str, description: str) -> str:
        """Categorize products based on title and description"""
        if pd.isna(title):
            title = ''
        if pd.isna(description):
            description = ''
            
        text = (title + ' ' + description).lower()
        
        # Define categories and keywords
        categories = {
            'CNC Machines': ['cnc', 'computer numerical control', 'machining center', 'lathe', 'milling'],
            'Packaging Machinery': ['packaging', 'packing', 'wrapper', 'sealer', 'filler', 'labeling'],
            'Textile Machinery': ['textile', 'spinning', 'weaving', 'knitting', 'dyeing', 'finishing'],
            'Food Processing': ['food', 'processing', 'beverage', 'dairy', 'bakery', 'packaging'],
            'Construction Equipment': ['construction', 'excavator', 'crane', 'bulldozer', 'concrete'],
            'Industrial Machinery': ['industrial', 'machine', 'equipment', 'automation', 'manufacturing'],
            'Electronics': ['electronic', 'circuit', 'pcb', 'sensor', 'controller', 'automation'],
            'Medical Equipment': ['medical', 'healthcare', 'hospital', 'diagnostic', 'surgical'],
            'Agricultural Machinery': ['agricultural', 'farming', 'tractor', 'harvester', 'irrigation']
        }
        
        # Find best matching category
        category_scores = {}
        for category, keywords in categories.items():
            score = sum(1 for keyword in keywords if keyword in text)
            if score > 0:
                category_scores[category] = score
        
        if category_scores:
            return max(category_scores, key=category_scores.get)
        else:
            return 'Other'
    
    def clean_specifications(self, specs_dict: Dict) -> Dict[str, str]:
        """Clean and standardize specifications"""
        if not isinstance(specs_dict, dict):
            return {}
            
        cleaned_specs = {}
        for key, value in specs_dict.items():
            if pd.notna(key) and pd.notna(value):
                clean_key = self.clean_text(str(key))
                clean_value = self.clean_text(str(value))
                if clean_key and clean_value:
                    cleaned_specs[clean_key] = clean_value
                    
        return cleaned_specs
    
    def process_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Main data processing pipeline"""
        logger.info("Starting data cleaning and processing...")
        
        # Create a copy to avoid modifying original
        processed_df = df.copy()
        
        # Clean text fields
        text_columns = ['title', 'description', 'company_name', 'location']
        for col in text_columns:
            if col in processed_df.columns:
                processed_df[col] = processed_df[col].apply(self.clean_text)
        
        # Extract numeric price
        if 'price' in processed_df.columns:
            processed_df['price_numeric'] = processed_df['price'].apply(self.extract_price_numeric)
        
        # Extract location information
        if 'location' in processed_df.columns:
            location_info = processed_df['location'].apply(self.extract_location_info)
            processed_df['city'] = location_info.apply(lambda x: x['city'])
            processed_df['state'] = location_info.apply(lambda x: x['state'])
            processed_df['country'] = location_info.apply(lambda x: x['country'])
        
        # Categorize products
        processed_df['category'] = processed_df.apply(
            lambda row: self.categorize_products(row.get('title', ''), row.get('description', '')), 
            axis=1
        )
        
        # Clean specifications
        if 'specifications' in processed_df.columns:
            processed_df['specifications_cleaned'] = processed_df['specifications'].apply(self.clean_specifications)
        
        # Add data quality metrics
        processed_df['has_title'] = processed_df['title'].notna() & (processed_df['title'] != '')
        processed_df['has_price'] = processed_df['price_numeric'].notna()
        processed_df['has_description'] = processed_df['description'].notna() & (processed_df['description'] != '')
        processed_df['has_company'] = processed_df['company_name'].notna() & (processed_df['company_name'] != '')
        processed_df['has_location'] = processed_df['location'].notna() & (processed_df['location'] != '')
        
        # Calculate completeness score
        quality_columns = ['has_title', 'has_price', 'has_description', 'has_company', 'has_location']
        processed_df['completeness_score'] = processed_df[quality_columns].sum(axis=1) / len(quality_columns)
        
        # Add word count for description
        processed_df['description_word_count'] = processed_df['description'].apply(
            lambda x: len(str(x).split()) if pd.notna(x) and x != '' else 0
        )
        
        # Add image count
        if 'images' in processed_df.columns:
            processed_df['image_count'] = processed_df['images'].apply(
                lambda x: len(x) if isinstance(x, list) else 0
            )
        
        logger.info(f"Data processing completed. Processed {len(processed_df)} records")
        
        self.cleaned_data = processed_df
        return processed_df
    
    def save_cleaned_data(self, filename: str = 'cleaned_indiamart_data.csv'):
        """Save cleaned data to CSV"""
        if self.cleaned_data is not None:
            self.cleaned_data.to_csv(filename, index=False, encoding='utf-8')
            logger.info(f"Cleaned data saved to {filename}")
        else:
            logger.warning("No cleaned data to save")
    
    def get_data_summary(self) -> Dict[str, Any]:
        """Get summary statistics of cleaned data"""
        if self.cleaned_data is None:
            return {}
            
        summary = {
            'total_records': len(self.cleaned_data),
            'columns': list(self.cleaned_data.columns),
            'missing_data': self.cleaned_data.isnull().sum().to_dict(),
            'data_types': self.cleaned_data.dtypes.to_dict(),
            'price_stats': {},
            'category_distribution': {},
            'location_distribution': {},
            'quality_metrics': {}
        }
        
        # Price statistics
        if 'price_numeric' in self.cleaned_data.columns:
            price_data = self.cleaned_data['price_numeric'].dropna()
            if len(price_data) > 0:
                summary['price_stats'] = {
                    'count': len(price_data),
                    'mean': price_data.mean(),
                    'median': price_data.median(),
                    'min': price_data.min(),
                    'max': price_data.max(),
                    'std': price_data.std()
                }
        
        # Category distribution
        if 'category' in self.cleaned_data.columns:
            summary['category_distribution'] = self.cleaned_data['category'].value_counts().to_dict()
        
        # Location distribution
        if 'state' in self.cleaned_data.columns:
            summary['location_distribution'] = self.cleaned_data['state'].value_counts().to_dict()
        
        # Quality metrics
        if 'completeness_score' in self.cleaned_data.columns:
            summary['quality_metrics'] = {
                'avg_completeness': self.cleaned_data['completeness_score'].mean(),
                'high_quality_records': (self.cleaned_data['completeness_score'] >= 0.8).sum(),
                'low_quality_records': (self.cleaned_data['completeness_score'] < 0.5).sum()
            }
        
        return summary

if __name__ == "__main__":
    cleaner = DataCleaner()
    
    # Load and process data
    df = cleaner.load_data()
    if not df.empty:
        processed_df = cleaner.process_data(df)
        cleaner.save_cleaned_data()
        
        # Print summary
        summary = cleaner.get_data_summary()
        print(f"Data Summary:")
        print(f"Total records: {summary.get('total_records', 0)}")
        print(f"Average completeness: {summary.get('quality_metrics', {}).get('avg_completeness', 0):.2f}")
        print(f"Categories found: {len(summary.get('category_distribution', {}))}")
    else:
        print("No data found to process")
