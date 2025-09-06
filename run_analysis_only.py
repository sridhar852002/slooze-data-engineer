"""
Script to run only the EDA analysis
Useful when you already have cleaned data
"""

import sys
import os

# Add project directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'analysis'))

from analysis.eda_analysis import EDAAnalyzer

if __name__ == "__main__":
    print("Starting EDA Analysis...")
    analyzer = EDAAnalyzer('cleaned_indiamart_data.csv')
    insights = analyzer.run_complete_analysis()
    
    if insights:
        print("Analysis completed successfully!")
        print(f"Key findings: {len(insights.get('key_findings', []))}")
        print(f"Recommendations: {len(insights.get('recommendations', []))}")
    else:
        print("No insights generated. Please check if data file exists.")
