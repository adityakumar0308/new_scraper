"""
Capterra SAP Analytics Cloud Review Scraper
Uses AgentQL for AI-powered extraction, Playwright for browser automation,
and Airtable for data storage.
"""

import os
import time
import json
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, Page
from agentql import wrap
from pyairtable import Table
from typing import List, Dict, Any

# Load environment variables
load_dotenv()

# Configuration
AGENTQL_API_KEY = os.getenv("AGENTQL_API_KEY")
AIRTABLE_API_TOKEN = os.getenv("AIRTABLE_API_TOKEN")
AIRTABLE_BASE_ID = os.getenv("AIRTABLE_BASE_ID")
AIRTABLE_TABLE_ID = os.getenv("AIRTABLE_TABLE_ID")

# Capterra URL
CAPTERRA_URL = "https://www.capterra.com/p/249571/SAP-Analytics-Cloud/reviews/"

# AgentQL query for extracting reviews
REVIEW_QUERY = """
{
    user_reviews[] {
        author_first_name
        author_last_name
        review_posted_on_date
        job_title
        author_company_sector
        used_software_for
        review_title
        review_rating_out_of_five
        review_text
        pros_text
        cons_text
    }
}
"""


def human_like_scroll(page: Page, scroll_pause: float = 2.0):
    """Simulate human-like scrolling behavior."""
    page_height = page.evaluate("document.body.scrollHeight")
    scroll_step = 300
    current_position = 0
    
    while current_position < page_height:
        current_position += scroll_step
        page.evaluate(f"window.scrollTo(0, {current_position})")
        time.sleep(0.5)  # Random pause between scrolls
    
    # Scroll to top
    page.evaluate("window.scrollTo(0, 0)")
    time.sleep(1)


def extract_reviews_with_agentql(page: Page) -> List[Dict[str, Any]]:
    """Use AgentQL to extract review data from the page."""
    try:
        # Wrap the Playwright page with AgentQL
        agentql_page = wrap(page)
        
        # Set API key
        os.environ["AGENTQL_API_KEY"] = AGENTQL_API_KEY
        
        # Execute the query
        result = agentql_page.query(REVIEW_QUERY)
        
        return result.get("user_reviews", [])
    except Exception as e:
        print(f"Error in AgentQL extraction: {e}")
        return []


def scrape_capterra_reviews():
    """Main scraping function that orchestrates the entire process."""
    
    with sync_playwright() as p:
        # Launch browser with stealth options
        browser = p.chromium.launch(
            headless=False,  # Set to True for production
            args=['--start-maximized', '--disable-blink-features=AutomationControlled']
        )
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        
        # Set longer default timeout for page operations
        page.set_default_timeout(60000)
        
        print("Navigating to Capterra...")
        try:
            # Try with load event (waits for all resources)
            page.goto(CAPTERRA_URL, wait_until="load", timeout=90000)
            print("Page loaded successfully")
            time.sleep(5)  # Wait for any dynamic content
        except Exception as e:
            print(f"Warning: Page navigation timeout: {e}")
            print("Attempting to continue anyway...")
            time.sleep(10)
        
        # Click on filter and select "Most Recent"
        try:
            print("Clicking filter button...")
            # Wait for the filter button to be visible
            page.wait_for_selector('button[data-testid="filter-button"], button:has-text("Filter"), .filter-button', timeout=10000)
            
            # Try different selectors for the filter button
            filter_selectors = [
                'button[data-testid="filter-button"]',
                'button:has-text("Filter")',
                '.filter-button',
                '[data-testid="sort-dropdown"]'
            ]
            
            filter_clicked = False
            for selector in filter_selectors:
                try:
                    filter_button = page.query_selector(selector)
                    if filter_button:
                        filter_button.click()
                        time.sleep(2)
                        filter_clicked = True
                        print(f"Filter button clicked using: {selector}")
                        break
                except:
                    continue
            
            if not filter_clicked:
                print("Warning: Could not find filter button. Continuing without filter...")
            
            # Select "Most Recent" option
            time.sleep(2)
            most_recent_selectors = [
                'button:has-text("Most Recent")',
                '[data-value="most_recent"]',
                'text="Most Recent"',
                '.option:has-text("Most Recent")'
            ]
            
            for selector in most_recent_selectors:
                try:
                    most_recent = page.query_selector(selector)
                    if most_recent:
                        most_recent.click()
                        print("Selected 'Most Recent' filter")
                        time.sleep(3)
                        break
                except:
                    continue
            
        except Exception as e:
            print(f"Error clicking filter: {e}. Continuing without filter...")
        
        # Human-like scrolling
        print("Scrolling the page...")
        human_like_scroll(page)
        
        # Wait for content to load
        time.sleep(3)
        
        # Extract reviews using AgentQL
        print("Extracting reviews with AgentQL...")
        reviews = extract_reviews_with_agentql(page)
        
        print(f"Extracted {len(reviews)} reviews")
        
        # Close browser
        browser.close()
        
        return reviews


def store_in_airtable(reviews: List[Dict[str, Any]]):
    """Store extracted reviews in Airtable."""
    try:
        table = Table(AIRTABLE_API_TOKEN, AIRTABLE_BASE_ID, AIRTABLE_TABLE_ID)
        
        for review in reviews:
            # Prepare the record for Airtable
            record = {
                "Author First Name": review.get("author_first_name", ""),
                "Author Last Name": review.get("author_last_name", ""),
                "Review Posted On Date": review.get("review_posted_on_date", ""),
                "Job Title": review.get("job_title", ""),
                "Company Sector": review.get("author_company_sector", ""),
                "Used Software For": review.get("used_software_for", ""),
                "Review Title": review.get("review_title", ""),
                "Review Rating (Out of 5)": review.get("review_rating_out_of_five", ""),
                "Review Text": review.get("review_text", ""),
                "Pros Text": review.get("pros_text", ""),
                "Cons Text": review.get("cons_text", ""),
            }
            
            # Insert record into Airtable
            table.create(record)
            print(f"Stored review by {record['Author First Name']} {record['Author Last Name']}")
            
            # Small delay between inserts to respect rate limits
            time.sleep(0.5)
        
        print(f"Successfully stored {len(reviews)} reviews in Airtable")
        
    except Exception as e:
        print(f"Error storing data in Airtable: {e}")


def main():
    """Main execution function."""
    print("Starting Capterra review scraper...")
    print(f"AgentQL API Key: {AGENTQL_API_KEY[:20]}...")
    print(f"Airtable Base ID: {AIRTABLE_BASE_ID}")
    
    # Scrape reviews
    reviews = scrape_capterra_reviews()
    
    # Store in Airtable
    if reviews:
        store_in_airtable(reviews)
    else:
        print("No reviews extracted. Please check the scraping logic.")
    
    print("Scraping completed!")


if __name__ == "__main__":
    main()
