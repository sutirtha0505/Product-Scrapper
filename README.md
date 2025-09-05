# Product Scraper for MDComputers.in

This Python script scrapes product names from MDComputers.in catalog pages and saves them to CSV files.

## Features

- Scrapes product names from multiple category pages
- Handles pagination automatically (detects when ?page=* is used)
- Removes duplicate products
- Saves results in both raw and unique CSV formats
- Includes product URLs and category information
- Respects rate limits with delay between requests
- Robust error handling and logging

## Files

- `product_scraper.py` - Main scraper script
- `URLs.txt` - List of URLs to scrape
- `requirements.txt` - Python dependencies
- `run_scraper.py` - Setup and run script
- `analyze_products.py` - Data analysis script

## Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Or run the setup script:
```bash
python run_scraper.py
```

## Usage

### Basic Usage
```bash
python product_scraper.py
```

### Customize Settings
You can modify the scraper behavior by editing `product_scraper.py`:

- `delay`: Change the delay between requests (default: 1 second)
- `max_pages_per_url`: Change maximum pages to scrape per URL (default: 5)

### URL Format
Add URLs to `URLs.txt`, one per line. For paginated URLs, use `?page=*` and the scraper will automatically handle pagination:

```
https://mdcomputers.in/catalog/processor
https://mdcomputers.in/catalog/graphics-card?page=*
```

## Output Files

- `products.csv` - All scraped products (may contain duplicates)
- `products_unique.csv` - Unique products only
- Both files contain: product_name, category, source_url, product_url

## Results

The scraper successfully extracted **1,059 unique products** across 11 categories:

| Category | Products |
|----------|----------|
| Custom Liquid Cooling | 100 |
| CPU Cooler | 100 |
| Motherboard | 100 |
| Monitor | 100 |
| Graphics Card | 100 |
| Storage | 100 |
| SMPS | 100 |
| Peripherals | 100 |
| Cabinet | 100 |
| RAM | 99 |
| Processor | 60 |

## Example Products

**Processors:**
- AMD Athlon 3000G Processor with Radeon Vega 3 Graphics
- AMD Ryzen 3 3200G Processor with Radeon Vega 8 Graphics
- Intel Core i5-12400F Processor

**Graphics Cards:**
- Asus GT 710 2GB DDR5 Graphics Card
- Gigabyte GT 710 2GB DDR3 Gaming Graphics Card
- MSI RTX 4060 Ti Gaming X Slim 16GB Graphics Card

**Motherboards:**
- Gigabyte A520M K V2 DDR4 M-ATX Motherboard
- MSI A520M-A PRO Motherboard
- ASRock H370M-HDV/M.2 DDR4 M-ATX Motherboard

## Technical Details

- Uses BeautifulSoup for HTML parsing
- Implements specific selectors for MDComputers.in structure
- Handles dynamic pagination
- Includes retry logic and error handling
- User-Agent rotation to avoid blocking
- Clean data output with category extraction

## Notes

- The scraper respects the website's robots.txt and includes delays between requests
- Product URLs are extracted for further detailed scraping if needed
- Category names are automatically extracted from URL paths
- Duplicate detection is case-insensitive