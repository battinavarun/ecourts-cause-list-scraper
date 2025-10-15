import requests
from bs4 import BeautifulSoup
import json
import os
import re
from datetime import datetime
from urllib.parse import urljoin
import sys

class DelhiCourtsScraper:
    def __init__(self):
        self.base_url = "https://newdelhi.dcourts.gov.in"
        # Using a simpler URL that should work
        self.cause_list_url = "https://newdelhi.dcourts.gov.in/"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        self.console_output = []
    
    def log(self, message):
        """Log message to console"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_message = f"[{timestamp}] {message}"
        print(log_message)
        self.console_output.append(log_message)
    
    def save_results(self, results, selected_date):
        """Save results to JSON and text files"""
        try:
            # Create directories
            os.makedirs("downloads", exist_ok=True)
            os.makedirs("results", exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            base_filename = f"cause_list_results_{selected_date}_{timestamp}"
            
            # Save as JSON
            json_filename = f"results/{base_filename}.json"
            with open(json_filename, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            
            # Save as text
            txt_filename = f"results/{base_filename}.txt"
            with open(txt_filename, 'w', encoding='utf-8') as f:
                f.write("DELHI COURTS CAUSE LIST SCRAPER RESULTS\n")
                f.write("=" * 50 + "\n")
                f.write(f"Search Date: {selected_date}\n")
                f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Status: {results.get('status', 'unknown')}\n")
                f.write(f"Message: {results.get('message', '')}\n\n")
                
                # Console output
                f.write("EXECUTION LOG:\n")
                f.write("-" * 30 + "\n")
                for log_line in self.console_output:
                    f.write(log_line + "\n")
                f.write("\n")
                
                # Found links
                if results.get('found_links'):
                    f.write(f"FOUND LINKS ({len(results['found_links'])}):\n")
                    f.write("-" * 30 + "\n")
                    for link in results['found_links']:
                        f.write(f"Text: {link.get('text', 'N/A')}\n")
                        f.write(f"URL: {link.get('url', 'N/A')}\n")
                        f.write(f"Type: {link.get('type', 'N/A')}\n")
                        f.write("-" * 20 + "\n")
                    f.write("\n")
                
                # Downloaded files
                if results.get('downloaded_files'):
                    f.write(f"DOWNLOADED FILES ({len(results['downloaded_files'])}):\n")
                    f.write("-" * 30 + "\n")
                    for file in results['downloaded_files']:
                        f.write(f"Name: {file.get('name', 'N/A')}\n")
                        f.write(f"Filename: {file.get('filename', 'N/A')}\n")
                        f.write(f"Size: {file.get('size', 0)} bytes\n")
                        f.write(f"Status: {file.get('status', 'N/A')}\n")
                        f.write(f"URL: {file.get('url', 'N/A')}\n")
                        f.write("-" * 20 + "\n")
                
                # Summary
                f.write("\nSUMMARY:\n")
                f.write("-" * 30 + "\n")
                f.write(f"Total Links Found: {len(results.get('found_links', []))}\n")
                f.write(f"Pages Explored: {results.get('explored_pages', 0)}\n")
                f.write(f"Files Downloaded: {len([f for f in results.get('downloaded_files', []) if f.get('status') == 'downloaded'])}\n")
                f.write(f"Total Files: {len(results.get('downloaded_files', []))}\n")
            
            self.log(f"Results saved to: {json_filename}")
            self.log(f"Results saved to: {txt_filename}")
            
            return {
                'json_file': json_filename,
                'text_file': txt_filename
            }
            
        except Exception as e:
            self.log(f"Error saving results: {e}")
            return None
    
    def get_cause_list_links(self):
        """Get all cause list links from the main page"""
        try:
            self.log("Fetching Delhi Courts main page...")
            response = self.session.get(self.cause_list_url, timeout=30)
            
            if response.status_code != 200:
                self.log(f"Website returned status code: {response.status_code}")
                # Try alternative URLs
                alternative_urls = [
                    "https://newdelhi.dcourts.gov.in/cause-list",
                    "https://newdelhi.dcourts.gov.in/daily-cause-list",
                    "https://newdelhi.dcourts.gov.in/causelist"
                ]
                
                for alt_url in alternative_urls:
                    self.log(f"Trying alternative URL: {alt_url}")
                    response = self.session.get(alt_url, timeout=30)
                    if response.status_code == 200:
                        self.cause_list_url = alt_url
                        break
                else:
                    self.log("All alternative URLs failed")
                    return []
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all links that might be cause lists
            cause_list_links = []
            
            # Look for links containing keywords related to cause lists
            keywords = ['cause', 'list', 'daily', 'board', 'causelist', 'order', 'judgment']
            
            # First, look for PDF links
            for link in soup.find_all('a', href=True):
                href = link['href']
                text = link.get_text(strip=True).lower()
                
                # Check if it's a PDF link
                if '.pdf' in href.lower():
                    full_url = urljoin(self.base_url, href)
                    cause_list_links.append({
                        'url': full_url,
                        'text': link.get_text(strip=True) or 'PDF Document',
                        'type': 'pdf'
                    })
                
                # Check for text that indicates cause lists
                elif any(keyword in text for keyword in keywords):
                    full_url = urljoin(self.base_url, href)
                    cause_list_links.append({
                        'url': full_url,
                        'text': link.get_text(strip=True),
                        'type': 'page'
                    })
            
            # Also look for any links in navigation or content areas
            nav_areas = soup.find_all(['nav', 'div', 'section'], 
                                    class_=re.compile(r'(menu|nav|content|main|sidebar)', re.I))
            
            for area in nav_areas:
                links = area.find_all('a', href=True)
                for link in links:
                    href = link['href']
                    text = link.get_text(strip=True)
                    if text and len(text) > 5:  # Avoid very short links
                        full_url = urljoin(self.base_url, href)
                        if full_url not in [l['url'] for l in cause_list_links]:
                            cause_list_links.append({
                                'url': full_url,
                                'text': text,
                                'type': 'navigation'
                            })
            
            # Remove duplicates
            unique_links = []
            seen_urls = set()
            for link in cause_list_links:
                if link['url'] not in seen_urls:
                    unique_links.append(link)
                    seen_urls.add(link['url'])
            
            self.log(f"Found {len(unique_links)} potential links")
            return unique_links
            
        except Exception as e:
            self.log(f"Error getting links: {e}")
            return []
    
    def explore_page_for_pdfs(self, url):
        """Explore a page to find PDF links"""
        try:
            self.log(f"Exploring page: {url}")
            response = self.session.get(url, timeout=30)
            if response.status_code != 200:
                return []
            
            soup = BeautifulSoup(response.content, 'html.parser')
            pdf_links = []
            
            # Find PDF links on this page
            for link in soup.find_all('a', href=True):
                href = link['href']
                if '.pdf' in href.lower():
                    full_url = urljoin(url, href)
                    pdf_links.append({
                        'url': full_url,
                        'text': link.get_text(strip=True) or 'PDF Document',
                        'source_page': url,
                        'type': 'pdf'
                    })
            
            return pdf_links
            
        except Exception as e:
            self.log(f"Error exploring page {url}: {e}")
            return []
    
    def download_pdf(self, pdf_url, download_dir, selected_date):
        """Download a PDF file"""
        try:
            # Create filename
            filename = f"cause_list_{selected_date}_{hash(pdf_url) % 10000}.pdf"
            filepath = os.path.join(download_dir, filename)
            
            # Skip if already downloaded
            if os.path.exists(filepath):
                self.log(f"File already exists: {filename}")
                return {
                    'filename': filename,
                    'filepath': filepath,
                    'url': pdf_url,
                    'name': 'Cause List PDF',
                    'size': os.path.getsize(filepath),
                    'status': 'exists'
                }
            
            self.log(f"Downloading: {pdf_url}")
            response = self.session.get(pdf_url, stream=True, timeout=30)
            
            if response.status_code != 200:
                self.log(f"Failed to download: HTTP {response.status_code}")
                return None
            
            # Check content type
            content_type = response.headers.get('content-type', '')
            if 'pdf' not in content_type.lower():
                # Check first bytes for PDF signature
                first_bytes = response.content[:4]
                if first_bytes != b'%PDF':
                    self.log("Not a valid PDF file")
                    return None
            
            # Download the file
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            file_size = os.path.getsize(filepath)
            
            # Verify it's a valid PDF
            if file_size < 100:  # Too small to be a real PDF
                os.remove(filepath)
                self.log(f"File too small, likely not a valid PDF: {filename}")
                return None
            
            self.log(f"Successfully downloaded: {filename} ({file_size} bytes)")
            
            return {
                'filename': filename,
                'filepath': filepath,
                'url': pdf_url,
                'name': 'Cause List PDF',
                'size': file_size,
                'status': 'downloaded'
            }
            
        except Exception as e:
            self.log(f"Error downloading {pdf_url}: {e}")
            return None
    
    def search_cause_lists(self, selected_date):
        """Main function to search for and download cause lists"""
        try:
            # Reset console output for this search
            self.console_output = []
            
            self.log("Starting cause list search...")
            self.log(f"Target date: {selected_date}")
            self.log(f"Website: {self.cause_list_url}")
            
            download_dir = "downloads"
            os.makedirs(download_dir, exist_ok=True)
            
            results = {
                "status": "success",
                "message": "",
                "downloaded_files": [],
                "found_links": [],
                "explored_pages": 0,
                "search_date": selected_date,
                "timestamp": datetime.now().isoformat(),
                "console_output": self.console_output.copy()
            }
            
            # Step 1: Get all links from main page
            self.log("Step 1: Finding links on main page...")
            all_links = self.get_cause_list_links()
            results["found_links"] = all_links
            
            if not all_links:
                results["status"] = "info"
                results["message"] = "No links found on the main page"
                self.log("No links found on main page")
                # Save results even if no links found
                self.save_results(results, selected_date)
                return results
            
            # Step 2: Explore pages to find PDFs
            self.log("Step 2: Exploring pages for PDF files...")
            all_pdf_links = []
            
            # First, collect direct PDF links
            direct_pdfs = [link for link in all_links if link['type'] == 'pdf']
            all_pdf_links.extend(direct_pdfs)
            
            # Then explore other pages for PDFs
            other_pages = [link for link in all_links if link['type'] != 'pdf']
            
            for page_link in other_pages[:3]:  # Limit to 3 pages to avoid timeout
                pdfs_on_page = self.explore_page_for_pdfs(page_link['url'])
                all_pdf_links.extend(pdfs_on_page)
                results["explored_pages"] += 1
            
            # Remove duplicate PDF links
            unique_pdfs = []
            seen_pdf_urls = set()
            for pdf in all_pdf_links:
                if pdf['url'] not in seen_pdf_urls:
                    unique_pdfs.append(pdf)
                    seen_pdf_urls.add(pdf['url'])
            
            self.log(f"Found {len(unique_pdfs)} unique PDF links")
            
            if not unique_pdfs:
                results["status"] = "info"
                results["message"] = "Found website pages but no PDF files"
                self.log("No PDF files found")
                # Save results even if no PDFs found
                self.save_results(results, selected_date)
                return results
            
            # Step 3: Download PDFs
            self.log("Step 3: Downloading PDF files...")
            downloaded_count = 0
            
            for pdf_info in unique_pdfs[:3]:  # Limit to 3 PDFs
                result = self.download_pdf(pdf_info['url'], download_dir, selected_date)
                if result:
                    results["downloaded_files"].append(result)
                    if result['status'] == 'downloaded':
                        downloaded_count += 1
            
            if downloaded_count > 0:
                results["message"] = f"Successfully downloaded {downloaded_count} new PDF files"
                self.log(f"Downloaded {downloaded_count} new files")
            elif results["downloaded_files"]:
                results["message"] = f"Found {len(results['downloaded_files'])} existing PDF files"
                self.log(f"Found {len(results['downloaded_files'])} existing files")
            else:
                results["status"] = "info"
                results["message"] = "Found PDF links but couldn't download them"
                self.log("Could not download PDF files")
            
            # Update console output in results
            results["console_output"] = self.console_output.copy()
            
            # Step 4: Save results to files
            self.log("Step 4: Saving results to files...")
            saved_files = self.save_results(results, selected_date)
            if saved_files:
                results["saved_files"] = saved_files
            
            self.log("Search completed successfully")
            return results
            
        except Exception as e:
            error_msg = f"Search error: {str(e)}"
            self.log(error_msg)
            results = {
                "status": "error",
                "message": error_msg,
                "console_output": self.console_output.copy(),
                "search_date": selected_date,
                "timestamp": datetime.now().isoformat()
            }
            # Save error results
            self.save_results(results, selected_date)
            return results

def main():
    print("=" * 60)
    print("DELHI COURTS CAUSE LIST SCRAPER - COMMAND LINE VERSION")
    print("=" * 60)
    print("This script will:")
    print("1. Search for cause lists on Delhi Courts website")
    print("2. Download available PDF files")
    print("3. Save results as JSON and text files")
    print("4. Show progress in console")
    print("=" * 60)
    
    # Get date from user or use today's date
    selected_date = input("Enter date (YYYY-MM-DD) or press Enter for today: ").strip()
    if not selected_date:
        selected_date = datetime.now().strftime('%Y-%m-%d')
    
    # Validate date format
    try:
        datetime.strptime(selected_date, '%Y-%m-%d')
    except ValueError:
        print("Invalid date format. Please use YYYY-MM-DD format.")
        return
    
    print(f"\nStarting search for date: {selected_date}")
    print("-" * 40)
    
    # Create and run scraper
    scraper = DelhiCourtsScraper()
    results = scraper.search_cause_lists(selected_date)
    
    print("\n" + "=" * 60)
    print("SEARCH COMPLETED")
    print("=" * 60)
    print(f"Status: {results['status']}")
    print(f"Message: {results['message']}")
    print(f"Links Found: {len(results.get('found_links', []))}")
    print(f"Pages Explored: {results.get('explored_pages', 0)}")
    print(f"Files Downloaded: {len([f for f in results.get('downloaded_files', []) if f.get('status') == 'downloaded'])}")
    
    if results.get('saved_files'):
        print(f"\nResults saved to:")
        print(f"JSON: {results['saved_files']['json_file']}")
        print(f"Text: {results['saved_files']['text_file']}")
    
    print("\nCheck the 'downloads' folder for PDF files")
    print("Check the 'results' folder for result files")
    print("=" * 60)

if __name__ == '__main__':
    main()