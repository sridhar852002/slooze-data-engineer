"""
Exploratory Data Analysis (EDA) for B2B Marketplace Data
Comprehensive analysis of scraped industrial machinery data
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import logging
from typing import Dict, List, Any, Tuple
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Set style for matplotlib
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class EDAAnalyzer:
    def __init__(self, data_file: str = 'cleaned_indiamart_data.csv'):
        self.data_file = data_file
        self.df = None
        self.insights = {}
        
    def load_data(self) -> pd.DataFrame:
        """Load cleaned data"""
        try:
            self.df = pd.read_csv(self.data_file)
            logger.info(f"Loaded {len(self.df)} records for analysis")
            return self.df
        except FileNotFoundError:
            logger.error(f"File {self.data_file} not found")
            return pd.DataFrame()
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            return pd.DataFrame()
    
    def basic_statistics(self) -> Dict[str, Any]:
        """Generate basic statistics and data overview"""
        logger.info("Generating basic statistics...")
        
        stats = {
            'total_records': len(self.df),
            'total_columns': len(self.df.columns),
            'missing_data_percentage': (self.df.isnull().sum() / len(self.df) * 100).to_dict(),
            'data_types': self.df.dtypes.to_dict(),
            'memory_usage': self.df.memory_usage(deep=True).sum() / 1024**2,  # MB
        }
        
        # Numeric columns statistics
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            stats['numeric_summary'] = self.df[numeric_cols].describe().to_dict()
        
        # Categorical columns statistics
        categorical_cols = self.df.select_dtypes(include=['object']).columns
        if len(categorical_cols) > 0:
            stats['categorical_summary'] = {}
            for col in categorical_cols:
                stats['categorical_summary'][col] = {
                    'unique_values': self.df[col].nunique(),
                    'most_common': self.df[col].value_counts().head(5).to_dict()
                }
        
        self.insights['basic_statistics'] = stats
        return stats
    
    def price_analysis(self) -> Dict[str, Any]:
        """Analyze price distribution and patterns"""
        logger.info("Analyzing price patterns...")
        
        if 'price_numeric' not in self.df.columns:
            return {'error': 'Price data not available'}
        
        price_data = self.df['price_numeric'].dropna()
        
        if len(price_data) == 0:
            return {'error': 'No valid price data found'}
        
        # Remove outliers using IQR method
        Q1 = price_data.quantile(0.25)
        Q3 = price_data.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        price_clean = price_data[(price_data >= lower_bound) & (price_data <= upper_bound)]
        
        analysis = {
            'total_products_with_price': len(price_data),
            'products_after_outlier_removal': len(price_clean),
            'price_statistics': {
                'mean': price_clean.mean(),
                'median': price_clean.median(),
                'std': price_clean.std(),
                'min': price_clean.min(),
                'max': price_clean.max(),
                'q25': price_clean.quantile(0.25),
                'q75': price_clean.quantile(0.75)
            },
            'price_ranges': {
                'under_1_lakh': (price_clean < 100000).sum(),
                '1_5_lakh': ((price_clean >= 100000) & (price_clean < 500000)).sum(),
                '5_10_lakh': ((price_clean >= 500000) & (price_clean < 1000000)).sum(),
                '10_50_lakh': ((price_clean >= 1000000) & (price_clean < 5000000)).sum(),
                'above_50_lakh': (price_clean >= 5000000).sum()
            },
            'outliers_removed': len(price_data) - len(price_clean)
        }
        
        self.insights['price_analysis'] = analysis
        return analysis
    
    def category_analysis(self) -> Dict[str, Any]:
        """Analyze product categories and distribution"""
        logger.info("Analyzing product categories...")
        
        if 'category' not in self.df.columns:
            return {'error': 'Category data not available'}
        
        category_counts = self.df['category'].value_counts()
        
        analysis = {
            'total_categories': len(category_counts),
            'category_distribution': category_counts.to_dict(),
            'category_percentages': (category_counts / len(self.df) * 100).to_dict(),
            'top_5_categories': category_counts.head(5).to_dict(),
            'category_diversity': len(category_counts) / len(self.df)  # Diversity index
        }
        
        # Category-wise price analysis
        if 'price_numeric' in self.df.columns:
            category_prices = self.df.groupby('category')['price_numeric'].agg([
                'count', 'mean', 'median', 'std'
            ]).round(2)
            analysis['category_price_stats'] = category_prices.to_dict()
        
        self.insights['category_analysis'] = analysis
        return analysis
    
    def location_analysis(self) -> Dict[str, Any]:
        """Analyze geographical distribution of suppliers"""
        logger.info("Analyzing geographical distribution...")
        
        location_analysis = {}
        
        if 'state' in self.df.columns:
            state_counts = self.df['state'].value_counts()
            location_analysis['state_distribution'] = state_counts.to_dict()
            location_analysis['top_5_states'] = state_counts.head(5).to_dict()
            location_analysis['state_diversity'] = len(state_counts)
        
        if 'city' in self.df.columns:
            city_counts = self.df['city'].value_counts()
            location_analysis['city_distribution'] = city_counts.to_dict()
            location_analysis['top_5_cities'] = city_counts.head(5).to_dict()
            location_analysis['city_diversity'] = len(city_counts)
        
        # Regional analysis
        if 'state' in self.df.columns:
            # Define regions
            regions = {
                'North': ['Delhi', 'Haryana', 'Punjab', 'Himachal Pradesh', 'Uttarakhand', 'Uttar Pradesh', 'Rajasthan'],
                'South': ['Karnataka', 'Tamil Nadu', 'Kerala', 'Andhra Pradesh', 'Telangana'],
                'West': ['Maharashtra', 'Gujarat', 'Goa'],
                'East': ['West Bengal', 'Bihar', 'Odisha', 'Jharkhand', 'Assam'],
                'Central': ['Madhya Pradesh', 'Chhattisgarh']
            }
            
            region_counts = {}
            for region, states in regions.items():
                region_count = self.df[self.df['state'].isin(states)].shape[0]
                region_counts[region] = region_count
            
            location_analysis['regional_distribution'] = region_counts
        
        self.insights['location_analysis'] = location_analysis
        return location_analysis
    
    def company_analysis(self) -> Dict[str, Any]:
        """Analyze company/supplier patterns"""
        logger.info("Analyzing company patterns...")
        
        if 'company_name' not in self.df.columns:
            return {'error': 'Company data not available'}
        
        company_counts = self.df['company_name'].value_counts()
        
        analysis = {
            'total_companies': len(company_counts),
            'companies_with_multiple_products': (company_counts > 1).sum(),
            'top_10_companies': company_counts.head(10).to_dict(),
            'company_concentration': {
                'top_5_share': company_counts.head(5).sum() / len(self.df) * 100,
                'top_10_share': company_counts.head(10).sum() / len(self.df) * 100
            },
            'products_per_company': {
                'mean': company_counts.mean(),
                'median': company_counts.median(),
                'max': company_counts.max()
            }
        }
        
        self.insights['company_analysis'] = analysis
        return analysis
    
    def data_quality_analysis(self) -> Dict[str, Any]:
        """Analyze data quality and completeness"""
        logger.info("Analyzing data quality...")
        
        quality_metrics = {}
        
        # Completeness analysis
        if 'completeness_score' in self.df.columns:
            quality_metrics['completeness'] = {
                'mean_score': self.df['completeness_score'].mean(),
                'high_quality_records': (self.df['completeness_score'] >= 0.8).sum(),
                'medium_quality_records': ((self.df['completeness_score'] >= 0.5) & 
                                         (self.df['completeness_score'] < 0.8)).sum(),
                'low_quality_records': (self.df['completeness_score'] < 0.5).sum()
            }
        
        # Field-wise completeness
        key_fields = ['title', 'price', 'description', 'company_name', 'location']
        field_completeness = {}
        for field in key_fields:
            if field in self.df.columns:
                completeness = (self.df[field].notna() & (self.df[field] != '')).sum() / len(self.df) * 100
                field_completeness[field] = completeness
        
        quality_metrics['field_completeness'] = field_completeness
        
        # Description quality
        if 'description_word_count' in self.df.columns:
            desc_stats = self.df['description_word_count'].describe()
            quality_metrics['description_quality'] = {
                'mean_words': desc_stats['mean'],
                'median_words': desc_stats['50%'],
                'products_with_detailed_description': (self.df['description_word_count'] >= 50).sum()
            }
        
        self.insights['data_quality'] = quality_metrics
        return quality_metrics
    
    def create_visualizations(self) -> None:
        """Create comprehensive visualizations"""
        logger.info("Creating visualizations...")
        
        # Set up the plotting style
        plt.rcParams['figure.figsize'] = (12, 8)
        plt.rcParams['font.size'] = 10
        
        # 1. Price Distribution
        if 'price_numeric' in self.df.columns:
            price_data = self.df['price_numeric'].dropna()
            if len(price_data) > 0:
                fig, axes = plt.subplots(2, 2, figsize=(15, 12))
                fig.suptitle('Price Analysis', fontsize=16, fontweight='bold')
                
                # Price histogram
                axes[0, 0].hist(price_data, bins=30, alpha=0.7, color='skyblue', edgecolor='black')
                axes[0, 0].set_title('Price Distribution')
                axes[0, 0].set_xlabel('Price (₹)')
                axes[0, 0].set_ylabel('Frequency')
                axes[0, 0].ticklabel_format(style='scientific', axis='x', scilimits=(0,0))
                
                # Log price histogram
                log_price = np.log10(price_data[price_data > 0])
                axes[0, 1].hist(log_price, bins=30, alpha=0.7, color='lightgreen', edgecolor='black')
                axes[0, 1].set_title('Log Price Distribution')
                axes[0, 1].set_xlabel('Log10(Price)')
                axes[0, 1].set_ylabel('Frequency')
                
                # Price box plot
                axes[1, 0].boxplot(price_data, vert=True)
                axes[1, 0].set_title('Price Box Plot')
                axes[1, 0].set_ylabel('Price (₹)')
                axes[1, 0].ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
                
                # Price ranges pie chart
                price_ranges = [
                    (price_data < 100000).sum(),
                    ((price_data >= 100000) & (price_data < 500000)).sum(),
                    ((price_data >= 500000) & (price_data < 1000000)).sum(),
                    ((price_data >= 1000000) & (price_data < 5000000)).sum(),
                    (price_data >= 5000000).sum()
                ]
                labels = ['<1L', '1L-5L', '5L-10L', '10L-50L', '>50L']
                axes[1, 1].pie(price_ranges, labels=labels, autopct='%1.1f%%', startangle=90)
                axes[1, 1].set_title('Price Range Distribution')
                
                plt.tight_layout()
                plt.savefig('price_analysis.png', dpi=300, bbox_inches='tight')
                plt.show()
        
        # 2. Category Analysis
        if 'category' in self.df.columns:
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle('Category Analysis', fontsize=16, fontweight='bold')
            
            category_counts = self.df['category'].value_counts()
            
            # Category bar chart
            category_counts.head(10).plot(kind='bar', ax=axes[0, 0], color='coral')
            axes[0, 0].set_title('Top 10 Product Categories')
            axes[0, 0].set_xlabel('Category')
            axes[0, 0].set_ylabel('Number of Products')
            axes[0, 0].tick_params(axis='x', rotation=45)
            
            # Category pie chart
            top_5 = category_counts.head(5)
            others = category_counts.iloc[5:].sum()
            pie_data = list(top_5.values) + [others]
            pie_labels = list(top_5.index) + ['Others']
            axes[0, 1].pie(pie_data, labels=pie_labels, autopct='%1.1f%%', startangle=90)
            axes[0, 1].set_title('Category Distribution (Top 5 + Others)')
            
            # Category vs Price (if available)
            if 'price_numeric' in self.df.columns:
                category_price = self.df.groupby('category')['price_numeric'].mean().sort_values(ascending=False)
                category_price.head(10).plot(kind='bar', ax=axes[1, 0], color='lightblue')
                axes[1, 0].set_title('Average Price by Category')
                axes[1, 0].set_xlabel('Category')
                axes[1, 0].set_ylabel('Average Price (₹)')
                axes[1, 0].tick_params(axis='x', rotation=45)
                axes[1, 0].ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
            
            # Category completeness
            if 'completeness_score' in self.df.columns:
                category_completeness = self.df.groupby('category')['completeness_score'].mean().sort_values(ascending=False)
                category_completeness.head(10).plot(kind='bar', ax=axes[1, 1], color='lightgreen')
                axes[1, 1].set_title('Data Completeness by Category')
                axes[1, 1].set_xlabel('Category')
                axes[1, 1].set_ylabel('Average Completeness Score')
                axes[1, 1].tick_params(axis='x', rotation=45)
            
            plt.tight_layout()
            plt.savefig('category_analysis.png', dpi=300, bbox_inches='tight')
            plt.show()
        
        # 3. Location Analysis
        if 'state' in self.df.columns:
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle('Geographical Analysis', fontsize=16, fontweight='bold')
            
            state_counts = self.df['state'].value_counts()
            
            # State distribution
            state_counts.head(10).plot(kind='bar', ax=axes[0, 0], color='gold')
            axes[0, 0].set_title('Top 10 States by Product Count')
            axes[0, 0].set_xlabel('State')
            axes[0, 0].set_ylabel('Number of Products')
            axes[0, 0].tick_params(axis='x', rotation=45)
            
            # Regional distribution
            regions = {
                'North': ['Delhi', 'Haryana', 'Punjab', 'Himachal Pradesh', 'Uttarakhand', 'Uttar Pradesh', 'Rajasthan'],
                'South': ['Karnataka', 'Tamil Nadu', 'Kerala', 'Andhra Pradesh', 'Telangana'],
                'West': ['Maharashtra', 'Gujarat', 'Goa'],
                'East': ['West Bengal', 'Bihar', 'Odisha', 'Jharkhand', 'Assam'],
                'Central': ['Madhya Pradesh', 'Chhattisgarh']
            }
            
            region_counts = {}
            for region, states in regions.items():
                region_count = self.df[self.df['state'].isin(states)].shape[0]
                region_counts[region] = region_count
            
            axes[0, 1].pie(region_counts.values(), labels=region_counts.keys(), autopct='%1.1f%%', startangle=90)
            axes[0, 1].set_title('Regional Distribution')
            
            # City analysis (if available)
            if 'city' in self.df.columns:
                city_counts = self.df['city'].value_counts()
                city_counts.head(10).plot(kind='bar', ax=axes[1, 0], color='lightcoral')
                axes[1, 0].set_title('Top 10 Cities by Product Count')
                axes[1, 0].set_xlabel('City')
                axes[1, 0].set_ylabel('Number of Products')
                axes[1, 0].tick_params(axis='x', rotation=45)
            
            # State vs Price (if available)
            if 'price_numeric' in self.df.columns:
                state_price = self.df.groupby('state')['price_numeric'].mean().sort_values(ascending=False)
                state_price.head(10).plot(kind='bar', ax=axes[1, 1], color='lightsteelblue')
                axes[1, 1].set_title('Average Price by State')
                axes[1, 1].set_xlabel('State')
                axes[1, 1].set_ylabel('Average Price (₹)')
                axes[1, 1].tick_params(axis='x', rotation=45)
                axes[1, 1].ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
            
            plt.tight_layout()
            plt.savefig('location_analysis.png', dpi=300, bbox_inches='tight')
            plt.show()
        
        # 4. Data Quality Analysis
        if 'completeness_score' in self.df.columns:
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle('Data Quality Analysis', fontsize=16, fontweight='bold')
            
            # Completeness score distribution
            axes[0, 0].hist(self.df['completeness_score'], bins=20, alpha=0.7, color='lightblue', edgecolor='black')
            axes[0, 0].set_title('Data Completeness Score Distribution')
            axes[0, 0].set_xlabel('Completeness Score')
            axes[0, 0].set_ylabel('Frequency')
            
            # Field completeness
            key_fields = ['title', 'price', 'description', 'company_name', 'location']
            field_completeness = []
            field_names = []
            for field in key_fields:
                if field in self.df.columns:
                    completeness = (self.df[field].notna() & (self.df[field] != '')).sum() / len(self.df) * 100
                    field_completeness.append(completeness)
                    field_names.append(field)
            
            axes[0, 1].bar(field_names, field_completeness, color='lightgreen')
            axes[0, 1].set_title('Field Completeness Percentage')
            axes[0, 1].set_xlabel('Field')
            axes[0, 1].set_ylabel('Completeness (%)')
            axes[0, 1].tick_params(axis='x', rotation=45)
            
            # Quality categories
            high_quality = (self.df['completeness_score'] >= 0.8).sum()
            medium_quality = ((self.df['completeness_score'] >= 0.5) & (self.df['completeness_score'] < 0.8)).sum()
            low_quality = (self.df['completeness_score'] < 0.5).sum()
            
            quality_data = [high_quality, medium_quality, low_quality]
            quality_labels = ['High Quality\n(≥80%)', 'Medium Quality\n(50-80%)', 'Low Quality\n(<50%)']
            colors = ['lightgreen', 'orange', 'lightcoral']
            
            axes[1, 0].pie(quality_data, labels=quality_labels, autopct='%1.1f%%', startangle=90, colors=colors)
            axes[1, 0].set_title('Data Quality Distribution')
            
            # Description word count (if available)
            if 'description_word_count' in self.df.columns:
                desc_data = self.df['description_word_count'][self.df['description_word_count'] > 0]
                if len(desc_data) > 0:
                    axes[1, 1].hist(desc_data, bins=30, alpha=0.7, color='lightpink', edgecolor='black')
                    axes[1, 1].set_title('Description Word Count Distribution')
                    axes[1, 1].set_xlabel('Word Count')
                    axes[1, 1].set_ylabel('Frequency')
            
            plt.tight_layout()
            plt.savefig('data_quality_analysis.png', dpi=300, bbox_inches='tight')
            plt.show()
        
        logger.info("Visualizations created and saved")
    
    def generate_insights_report(self) -> Dict[str, Any]:
        """Generate comprehensive insights report"""
        logger.info("Generating insights report...")
        
        insights = {
            'executive_summary': {},
            'key_findings': [],
            'recommendations': [],
            'data_quality_assessment': {},
            'market_insights': {}
        }
        
        # Executive Summary
        insights['executive_summary'] = {
            'total_products_analyzed': len(self.df),
            'data_collection_period': 'Recent scrape from IndiaMART',
            'primary_categories': list(self.df['category'].value_counts().head(3).index) if 'category' in self.df.columns else [],
            'geographical_coverage': len(self.df['state'].unique()) if 'state' in self.df.columns else 0,
            'average_data_completeness': self.df['completeness_score'].mean() if 'completeness_score' in self.df.columns else 0
        }
        
        # Key Findings
        if 'price_numeric' in self.df.columns:
            price_data = self.df['price_numeric'].dropna()
            if len(price_data) > 0:
                insights['key_findings'].append(
                    f"Price range spans from ₹{price_data.min():,.0f} to ₹{price_data.max():,.0f} with median price of ₹{price_data.median():,.0f}"
                )
        
        if 'category' in self.df.columns:
            top_category = self.df['category'].value_counts().index[0]
            top_count = self.df['category'].value_counts().iloc[0]
            insights['key_findings'].append(
                f"'{top_category}' is the most popular category with {top_count} products ({top_count/len(self.df)*100:.1f}% of total)"
            )
        
        if 'state' in self.df.columns:
            top_state = self.df['state'].value_counts().index[0]
            top_state_count = self.df['state'].value_counts().iloc[0]
            insights['key_findings'].append(
                f"'{top_state}' leads in supplier concentration with {top_state_count} products"
            )
        
        # Market Insights
        if 'price_numeric' in self.df.columns and 'category' in self.df.columns:
            category_prices = self.df.groupby('category')['price_numeric'].mean().sort_values(ascending=False)
            insights['market_insights']['highest_priced_category'] = {
                'category': category_prices.index[0],
                'average_price': category_prices.iloc[0]
            }
            insights['market_insights']['lowest_priced_category'] = {
                'category': category_prices.index[-1],
                'average_price': category_prices.iloc[-1]
            }
        
        # Recommendations
        insights['recommendations'] = [
            "Focus data collection on high-value categories to maximize ROI",
            "Implement data validation rules to improve data quality",
            "Expand geographical coverage to include more states",
            "Develop automated price monitoring for competitive analysis",
            "Create supplier verification process for better data reliability"
        ]
        
        # Data Quality Assessment
        if 'completeness_score' in self.df.columns:
            insights['data_quality_assessment'] = {
                'overall_quality': 'Good' if self.df['completeness_score'].mean() >= 0.7 else 'Needs Improvement',
                'completeness_score': self.df['completeness_score'].mean(),
                'high_quality_records': (self.df['completeness_score'] >= 0.8).sum(),
                'improvement_areas': ['price standardization', 'location normalization', 'category refinement']
            }
        
        self.insights['final_report'] = insights
        return insights
    
    def save_insights(self, filename: str = 'eda_insights.json'):
        """Save insights to JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.insights, f, indent=2, ensure_ascii=False, default=str)
            logger.info(f"Insights saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving insights: {str(e)}")
    
    def run_complete_analysis(self) -> Dict[str, Any]:
        """Run complete EDA analysis"""
        logger.info("Starting complete EDA analysis...")
        
        # Load data
        if self.df is None:
            self.load_data()
        
        if self.df.empty:
            logger.error("No data available for analysis")
            return {}
        
        # Run all analyses
        self.basic_statistics()
        self.price_analysis()
        self.category_analysis()
        self.location_analysis()
        self.company_analysis()
        self.data_quality_analysis()
        
        # Generate visualizations
        self.create_visualizations()
        
        # Generate final insights
        final_insights = self.generate_insights_report()
        
        # Save insights
        self.save_insights()
        
        logger.info("EDA analysis completed successfully!")
        return final_insights

if __name__ == "__main__":
    analyzer = EDAAnalyzer()
    insights = analyzer.run_complete_analysis()
    
    print("\n" + "="*50)
    print("EDA ANALYSIS COMPLETED")
    print("="*50)
    print(f"Total products analyzed: {insights.get('executive_summary', {}).get('total_products_analyzed', 0)}")
    print(f"Average data completeness: {insights.get('executive_summary', {}).get('average_data_completeness', 0):.2f}")
    print(f"Key findings: {len(insights.get('key_findings', []))}")
    print(f"Recommendations: {len(insights.get('recommendations', []))}")
    print("\nCheck the generated visualizations and insights file for detailed analysis!")
