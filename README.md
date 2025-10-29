# Capterra SAP Analytics Cloud Review Scraper

This project scrapes reviews from Capterra's SAP Analytics Cloud page using Playwright for browser automation, AgentQL for AI-powered data extraction, and Airtable for data storage.

## Features

- **Human-like browsing**: Uses Playwright to simulate realistic user behavior with scrolling and timing
- **AI-powered extraction**: Leverages AgentQL to automatically extract structured review data
- **Automatic data storage**: Stores extracted reviews directly into Airtable
- **Filter support**: Automatically clicks on "Most Recent" filter to get the latest reviews

## Setup

### Prerequisites

- Python 3.12+
- AgentQL API key
- Airtable API token

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd new_scraper
```

2. Create and activate a virtual environment:
```bash
python3.12 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install Playwright browsers:
```bash
playwright install chromium
```

5. Set up environment variables in `.env` file:
```env
AGENTQL_API_KEY=your_agentql_api_key
AIRTABLE_BASE_ID=your_airtable_base_id
AIRTABLE_TABLE_ID=your_airtable_table_id
AIRTABLE_API_TOKEN=your_airtable_api_token
```

## Usage

Run the scraper:
```bash
python scraping.py
```

The script will:
1. Launch a browser and navigate to the Capterra reviews page
2. Click on the "Filter" button and select "Most Recent"
3. Scroll through the page like a human user
4. Extract all reviews using AgentQL
5. Store the data in your Airtable base

## Extracted Data

Each review includes:
- Author first and last name
- Review posted date
- Job title
- Company sector
- Usage duration
- Review title
- Rating (out of 5)
- Review text
- Pros text
- Cons text

## Airtable Configuration

Ensure your Airtable table has the following fields:
- Author First Name (Single line text)
- Author Last Name (Single line text)
- Review Posted On Date (Single line text)
- Job Title (Single line text)
- Company Sector (Single line text)
- Used Software For (Single line text)
- Review Title (Single line text)
- Review Rating (Out of 5) (Number)
- Review Text (Long text)
- Pros Text (Long text)
- Cons Text (Long text)

## Notes

- The script runs with `headless=False` by default so you can see the browser. Set to `True` for production.
- There's a small delay between Airtable inserts to respect rate limits (0.5 seconds)
- The script handles errors gracefully and will continue even if some elements aren't found

## License

MIT

