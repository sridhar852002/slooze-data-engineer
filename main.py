"""
Main execution script for B2B Marketplace Data Engineering Challenge
Runs the complete pipeline: scraping -> cleaning -> analysis
"""

import os
import sys
import logging
from datetime import datetime

# Add project directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'scraper'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'data_processing'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'analysis'))

from scraper.simple_indiamart_scraper import SimpleIndiaMARTScraper
from data_processing.data_cleaner import DataCleaner
from analysis.eda_analysis import EDAAnalyzer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_engineering_challenge.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    """Main execution function"""
    logger.info("="*60)
    logger.info("B2B MARKETPLACE DATA ENGINEERING CHALLENGE")
    logger.info("="*60)
    logger.info(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # Step 1: Data Collection
        logger.info("\n" + "="*40)
        logger.info("STEP 1: DATA COLLECTION")
        logger.info("="*40)
        
        scraper = SimpleIndiaMARTScraper()
        scraped_data = scraper.run_scraper()
        
        if not scraped_data:
            logger.error("No data was scraped. Exiting...")
            return
        
        logger.info(f"Successfully scraped {len(scraped_data)} products")
        
        # Step 2: Data Processing
        logger.info("\n" + "="*40)
        logger.info("STEP 2: DATA PROCESSING")
        logger.info("="*40)
        
        cleaner = DataCleaner()
        df = cleaner.load_data('real_indiamart_data.json')
        
        if df.empty:
            logger.error("No data found for processing. Exiting...")
            return
        
        processed_df = cleaner.process_data(df)
        cleaner.save_cleaned_data('cleaned_indiamart_data.csv')
        
        # Get data summary
        summary = cleaner.get_data_summary()
        logger.info(f"Data processing completed:")
        logger.info(f"  - Total records: {summary.get('total_records', 0)}")
        logger.info(f"  - Categories found: {len(summary.get('category_distribution', {}))}")
        logger.info(f"  - Average completeness: {summary.get('quality_metrics', {}).get('avg_completeness', 0):.2f}")
        
        # Step 3: Exploratory Data Analysis
        logger.info("\n" + "="*40)
        logger.info("STEP 3: EXPLORATORY DATA ANALYSIS")
        logger.info("="*40)
        
        analyzer = EDAAnalyzer('cleaned_indiamart_data.csv')
        insights = analyzer.run_complete_analysis()
        
        if insights:
            logger.info("EDA analysis completed successfully!")
            logger.info(f"  - Key findings: {len(insights.get('key_findings', []))}")
            logger.info(f"  - Recommendations: {len(insights.get('recommendations', []))}")
        
        # Final Summary
        logger.info("\n" + "="*60)
        logger.info("CHALLENGE COMPLETED SUCCESSFULLY!")
        logger.info("="*60)
        logger.info("Generated Files:")
        logger.info("  - indiamart_data.json (raw scraped data)")
        logger.info("  - indiamart_data.csv (raw scraped data)")
        logger.info("  - cleaned_indiamart_data.csv (processed data)")
        logger.info("  - eda_insights.json (analysis insights)")
        logger.info("  - *.png files (visualizations)")
        logger.info("  - data_engineering_challenge.log (execution log)")
        
        logger.info(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
    except Exception as e:
        logger.error(f"Error in main execution: {str(e)}")
        logger.error("Please check the logs for more details")
        raise

if __name__ == "__main__":
    main()
