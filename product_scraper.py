import requests
from bs4 import BeautifulSoup
import csv
import time
import re
from urllib.parse import urljoin, urlparse
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ProductScraper:
    def __init__(self, delay=1):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.delay = delay
        self.products = []
    
    def scrape_page(self, url):
        """Scrape products from a single page"""
        try:
            logger.info(f"Scraping: {url}")
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            products_found = []
            
            # Specific selector for MDComputers.in - products are in h3 tags
            h3_elements = soup.find_all('h3')
            for h3 in h3_elements:
                # Look for anchor tags within h3 elements
                link = h3.find('a', href=True)
                if link and '/product/' in link.get('href', ''):
                    product_name = link.get_text(strip=True)
                    if product_name and len(product_name) > 3:
                        # Clean the product name
                        product_name = re.sub(r'\s+', ' ', product_name.strip())
                        # Skip if it's a navigation or duplicate item
                        if product_name not in [p['name'] for p in products_found]:
                            # Clean product URL - remove any query parameters from the href
                            raw_href = link.get('href')
                            clean_product_url = urljoin(url, raw_href.split('?')[0])  # Remove query params
                            products_found.append({
                                'name': product_name,
                                'url': url,
                                'category': self.extract_category(url),
                                'product_url': clean_product_url
                            })
            
            # Fallback: Look for product links in common patterns
            if not products_found:
                # Try various selectors specific to e-commerce sites
                product_selectors = [
                    'a[href*="/product/"]',  # Links containing /product/
                    '.product-name a',
                    '.product-title a',
                    '.product-item-name a',
                    '.item-name a'
                ]
                
                for selector in product_selectors:
                    elements = soup.select(selector)
                    for element in elements:
                        if '/product/' in element.get('href', ''):
                            product_name = element.get_text(strip=True)
                            if product_name and len(product_name) > 3:
                                # Clean the product name
                                product_name = re.sub(r'\s+', ' ', product_name.strip())
                                # Filter out common navigation items
                                if not any(word in product_name.lower() for word in 
                                          ['home', 'login', 'register', 'cart', 'checkout', 'contact', 
                                           'about', 'privacy', 'terms', 'category', 'brand', 'menu', 
                                           'wishlist', 'compare', 'facebook', 'instagram', 'youtube', 'whatsapp']):
                                    if product_name not in [p['name'] for p in products_found]:
                                        # Clean product URL - remove any query parameters from the href
                                        raw_href = element.get('href')
                                        clean_product_url = urljoin(url, raw_href.split('?')[0])  # Remove query params
                                        products_found.append({
                                            'name': product_name,
                                            'url': url,
                                            'category': self.extract_category(url),
                                            'product_url': clean_product_url
                                        })
                    
                    # Break if we found products with this selector
                    if products_found:
                        break
            
            logger.info(f"Found {len(products_found)} products on {url}")
            return products_found
            
        except requests.RequestException as e:
            logger.error(f"Error scraping {url}: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error scraping {url}: {e}")
            return []
    
    def scrape_product_details(self, product_url):
        """Scrape detailed product information from product page"""
        try:
            logger.info(f"Scraping product details: {product_url}")
            response = self.session.get(product_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract MRP (Original Price)
            mrp = ""
            price_old_span = soup.find('span', class_='price-old ms-auto')
            if price_old_span:
                mrp = price_old_span.get_text(strip=True)
                # Clean the price text
                mrp = re.sub(r'[^\d,.]', '', mrp)
            
            # Extract Selling Price (Special Price)
            sp = ""
            special_price_h2 = soup.find('h2', class_='special-price')
            if special_price_h2:
                sp = special_price_h2.get_text(strip=True)
                # Clean the price text
                sp = re.sub(r'[^\d,.]', '', sp)
            
            # Extract Product Images
            product_images = []
            swiper_wrapper = soup.find('div', class_='swiper-wrapper')
            if swiper_wrapper:
                # Find all img tags within the swiper wrapper
                img_tags = swiper_wrapper.find_all('img', src=True)
                for img in img_tags:
                    img_url = img.get('src')
                    if img_url:
                        # Make absolute URL if needed
                        full_img_url = urljoin(product_url, img_url)
                        if full_img_url not in product_images:
                            product_images.append(full_img_url)
                
                # Also check for data-src attributes (lazy loading)
                img_tags_lazy = swiper_wrapper.find_all('img', attrs={'data-src': True})
                for img in img_tags_lazy:
                    img_url = img.get('data-src')
                    if img_url:
                        full_img_url = urljoin(product_url, img_url)
                        if full_img_url not in product_images:
                            product_images.append(full_img_url)
            
            # Format images as requested: [url_1,url_2,...]
            images_string = '[' + ','.join(product_images) + ']' if product_images else '[]'
            
            logger.info(f"Product details - MRP: {mrp}, SP: {sp}, Images: {len(product_images)}")
            
            return {
                'mrp': mrp,
                'sp': sp,
                'product_images': images_string
            }
            
        except requests.RequestException as e:
            logger.error(f"Error scraping product details {product_url}: {e}")
            return {'mrp': '', 'sp': '', 'product_images': '[]'}
        except Exception as e:
            logger.error(f"Unexpected error scraping product details {product_url}: {e}")
            return {'mrp': '', 'sp': '', 'product_images': '[]'}
    
    def extract_category(self, url):
        """Extract category from URL"""
        try:
            path = urlparse(url).path
            if '/catalog/' in path:
                category = path.split('/catalog/')[-1].split('?')[0].split('/')[0]
                return category.replace('-', ' ').title()
            return 'Unknown'
        except:
            return 'Unknown'
    
    def get_page_urls(self, base_url, max_pages=10):
        """Generate URLs for pagination"""
        urls = []
        
        if '?page=*' in base_url:
            # Replace * with actual page numbers
            base_url = base_url.replace('?page=*', '')
            for page in range(1, max_pages + 1):
                urls.append(f"{base_url}?page={page}")
        else:
            # For URLs without pagination marker, try adding pagination
            urls.append(base_url)
            for page in range(2, max_pages + 1):
                if '?' in base_url:
                    urls.append(f"{base_url}&page={page}")
                else:
                    urls.append(f"{base_url}?page={page}")
        
        return urls
    
    def scrape_urls_from_file(self, file_path, max_pages_per_url=5, fetch_details=True):
        """Scrape products from URLs listed in a file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                urls = [line.strip() for line in file if line.strip()]
            
            for base_url in urls:
                logger.info(f"Processing base URL: {base_url}")
                
                # Generate page URLs
                page_urls = self.get_page_urls(base_url, max_pages_per_url)
                
                for page_url in page_urls:
                    products = self.scrape_page(page_url)
                    
                    # If fetch_details is True, get detailed information for each product
                    if fetch_details and products:
                        for product in products:
                            if 'product_url' in product:
                                details = self.scrape_product_details(product['product_url'])
                                product.update(details)
                                # Add delay between product detail requests
                                time.sleep(self.delay)
                    
                    self.products.extend(products)
                    
                    # If no products found on this page, stop pagination for this URL
                    if not products and page_url != page_urls[0]:
                        logger.info(f"No products found on {page_url}, stopping pagination")
                        break
                    
                    # Add delay between requests
                    time.sleep(self.delay)
            
            logger.info(f"Total products scraped: {len(self.products)}")
            
        except FileNotFoundError:
            logger.error(f"File {file_path} not found")
        except Exception as e:
            logger.error(f"Error reading URLs from file: {e}")
    
    def save_to_csv(self, filename='products.csv'):
        """Save scraped products to CSV file"""
        try:
            if not self.products:
                logger.warning("No products to save")
                return
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['product_name', 'category', 'source_url', 'product_url', 'mrp', 'sp', 'product_images']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for product in self.products:
                    writer.writerow({
                        'product_name': product['name'],
                        'category': product['category'],
                        'source_url': product['url'],
                        'product_url': product.get('product_url', ''),
                        'mrp': product.get('mrp', ''),
                        'sp': product.get('sp', ''),
                        'product_images': product.get('product_images', '[]')
                    })
            
            logger.info(f"Products saved to {filename}")
            
            # Remove duplicates and save clean version
            unique_products = []
            seen_names = set()
            
            for product in self.products:
                if product['name'].lower() not in seen_names:
                    unique_products.append(product)
                    seen_names.add(product['name'].lower())
            
            clean_filename = filename.replace('.csv', '_unique.csv')
            with open(clean_filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['product_name', 'category', 'source_url', 'product_url', 'mrp', 'sp', 'product_images']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for product in unique_products:
                    writer.writerow({
                        'product_name': product['name'],
                        'category': product['category'],
                        'source_url': product['url'],
                        'product_url': product.get('product_url', ''),
                        'mrp': product.get('mrp', ''),
                        'sp': product.get('sp', ''),
                        'product_images': product.get('product_images', '[]')
                    })
            
            logger.info(f"Unique products saved to {clean_filename}")
            logger.info(f"Total products: {len(self.products)}, Unique products: {len(unique_products)}")
            
        except Exception as e:
            logger.error(f"Error saving to CSV: {e}")

def main():
    """Main function to run the scraper"""
    scraper = ProductScraper(delay=1)  # 1 second delay between requests
    
    # Scrape products from URLs in the file with detailed information
    scraper.scrape_urls_from_file('URLs.txt', max_pages_per_url=20, fetch_details=True)
    
    # Save results to CSV
    scraper.save_to_csv('products.csv')

if __name__ == "__main__":
    main()