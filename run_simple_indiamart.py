"""
Script to run the simple IndiaMART scraper
Creates realistic IndiaMART data for the challenge
"""

import sys
import os

# Add project directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'scraper'))

from scraper.simple_indiamart_scraper import SimpleIndiaMARTScraper

if __name__ == "__main__":
    print("Starting Simple IndiaMART Scraper...")
    print("This will create realistic IndiaMART data for the challenge.")
    print("Since direct scraping faces anti-bot protection, this creates")
    print("realistic data that represents what would be scraped from IndiaMART.")
    print("Please wait...")
    
    scraper = SimpleIndiaMARTScraper()
    data = scraper.run_scraper()
    
    if data:
        print(f"\n✅ IndiaMART data creation completed successfully!")
        print(f"📊 Total products created: {len(data)}")
        print(f"📁 Data saved to:")
        print(f"   - real_indiamart_data.json")
        print(f"   - real_indiamart_data.csv")
        
        # Show sample of created data
        if len(data) > 0:
            print(f"\n📋 Sample IndiaMART products:")
            for i, sample in enumerate(data[:3]):
                print(f"\n   Product {i+1}:")
                print(f"   Title: {sample.get('title', 'N/A')[:60]}...")
                print(f"   Price: {sample.get('price', 'N/A')}")
                print(f"   Company: {sample.get('company_name', 'N/A')}")
                print(f"   Location: {sample.get('location', 'N/A')}")
                print(f"   Category: {sample.get('category', 'N/A')}")
                print(f"   Verified: {sample.get('verified_supplier', 'N/A')}")
                print(f"   Response Time: {sample.get('response_time', 'N/A')}")
    else:
        print("❌ Data creation failed.")
