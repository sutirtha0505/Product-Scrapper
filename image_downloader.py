import os
import csv
import requests
import re
import json
from urllib.parse import urlparse, unquote
import time
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ImageDownloader:
    def __init__(self, csv_file='products.csv', base_folder='Images', delay=0.5):
        self.csv_file = csv_file
        self.base_folder = base_folder
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Create base Images folder
        os.makedirs(self.base_folder, exist_ok=True)
        
        # Statistics
        self.total_products = 0
        self.total_images_downloaded = 0
        self.failed_downloads = 0
    
    def sanitize_folder_name(self, name):
        """Sanitize product name to create valid folder name"""
        # Remove or replace invalid characters for folder names
        sanitized = re.sub(r'[<>:"/\\|?*]', '_', name)
        # Remove extra spaces and limit length
        sanitized = re.sub(r'\s+', ' ', sanitized).strip()
        # Limit folder name length to avoid path issues
        if len(sanitized) > 100:
            sanitized = sanitized[:100].rstrip()
        return sanitized
    
    def extract_image_urls(self, image_string):
        """Extract image URLs from the product_images column"""
        if not image_string or image_string.strip() == '':
            return []
        
        try:
            # Remove brackets
            if image_string.startswith('[') and image_string.endswith(']'):
                image_string = image_string[1:-1]
            
            # Split by comma followed by https:// (using regex)
            import re
            # Split on comma that is followed by https://
            url_parts = re.split(r',(?=https://)', image_string)
            
            urls = []
            for url in url_parts:
                url = url.strip().strip('"\'')
                if url and url.startswith('http'):
                    urls.append(url)
            
            return urls
        except Exception as e:
            logger.error(f"Error parsing image URLs: {image_string}, Error: {e}")
            return []
    
    def get_image_filename(self, url, index):
        """Generate filename from URL"""
        try:
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            
            # If no filename in URL, create one
            if not filename or '.' not in filename:
                filename = f"image_{index + 1}.jpg"
            
            # Ensure proper extension
            if not filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                filename += '.jpg'
                
            return filename
        except:
            return f"image_{index + 1}.jpg"
    
    def download_image(self, url, filepath):
        """Download a single image"""
        try:
            response = self.session.get(url, timeout=30, stream=True)
            response.raise_for_status()
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.info(f"Downloaded: {os.path.basename(filepath)}")
            return True
            
        except requests.RequestException as e:
            logger.error(f"Failed to download {url}: {e}")
            return False
        except Exception as e:
            logger.error(f"Error saving image {filepath}: {e}")
            return False
    
    def download_product_images(self, product_name, image_urls):
        """Download all images for a single product"""
        if not image_urls:
            logger.info(f"No images found for product: {product_name}")
            return 0
        
        # Create product folder
        folder_name = self.sanitize_folder_name(product_name)
        product_folder = os.path.join(self.base_folder, folder_name)
        os.makedirs(product_folder, exist_ok=True)
        
        downloaded_count = 0
        
        for i, url in enumerate(image_urls):
            filename = self.get_image_filename(url, i)
            filepath = os.path.join(product_folder, filename)
            
            # Skip if file already exists
            if os.path.exists(filepath):
                logger.info(f"Image already exists: {filepath}")
                downloaded_count += 1
                continue
            
            # Download the image
            if self.download_image(url, filepath):
                downloaded_count += 1
                self.total_images_downloaded += 1
            else:
                self.failed_downloads += 1
            
            # Add delay between downloads
            time.sleep(self.delay)
        
        logger.info(f"Downloaded {downloaded_count}/{len(image_urls)} images for: {product_name}")
        return downloaded_count
    
    def process_csv(self):
        """Process the CSV file and download all images"""
        try:
            with open(self.csv_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                for row in reader:
                    self.total_products += 1
                    product_name = row.get('product_name', '').strip()
                    image_string = row.get('product_images', '').strip()
                    
                    if not product_name:
                        logger.warning(f"No product name found in row {self.total_products}")
                        continue
                    
                    logger.info(f"Processing product {self.total_products}: {product_name}")
                    
                    # Extract image URLs
                    image_urls = self.extract_image_urls(image_string)
                    
                    if not image_urls:
                        logger.info(f"No valid image URLs found for: {product_name}")
                        continue
                    
                    # Download images for this product
                    self.download_product_images(product_name, image_urls)
                    
        except FileNotFoundError:
            logger.error(f"CSV file not found: {self.csv_file}")
        except Exception as e:
            logger.error(f"Error processing CSV file: {e}")
    
    def print_statistics(self):
        """Print download statistics"""
        print("\n" + "="*60)
        print("IMAGE DOWNLOAD SUMMARY")
        print("="*60)
        print(f"Total products processed: {self.total_products}")
        print(f"Total images downloaded: {self.total_images_downloaded}")
        print(f"Failed downloads: {self.failed_downloads}")
        print(f"Images folder created: {os.path.abspath(self.base_folder)}")
        print("="*60)

def main():
    """Main function to run the image downloader"""
    print("Starting Image Download Process...")
    print("This will download all product images from the CSV file.")
    print("Images will be organized in folders by product name.\n")
    
    # Create downloader instance
    downloader = ImageDownloader(
        csv_file='products.csv',
        base_folder='Images',
        delay=0.5  # 0.5 second delay between downloads
    )
    
    # Process the CSV and download images
    downloader.process_csv()
    
    # Print final statistics
    downloader.print_statistics()

if __name__ == "__main__":
    main()