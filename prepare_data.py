import asyncio
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import os
import time

def is_valid(url, base_url):
    """Checks if a URL is valid and within the same domain."""
    parsed_url = urlparse(url)
    return bool(parsed_url.scheme) and bool(parsed_url.netloc) and urlparse(base_url).netloc == parsed_url.netloc

async def scrape_website_dynamic(start_url, output_file="knowledge_base.txt"):
    """Crawls a website using Playwright to handle dynamic content."""
    visited_urls = set()
    urls_to_visit = {start_url}
    scraped_data = ""

    print(f"Starting to crawl from {start_url} using Playwright...")

    if os.path.exists(output_file):
        os.remove(output_file)
        print(f"Removed existing {output_file} to start fresh.")

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()

        while urls_to_visit:
            current_url = urls_to_visit.pop()

            if current_url in visited_urls:
                continue

            visited_urls.add(current_url)
            print(f"Scraping: {current_url}")

            try:
                await page.goto(current_url, wait_until='domcontentloaded', timeout=120000)
                html_content = await page.content()
                
                soup = BeautifulSoup(html_content, 'html.parser')
                text_content = soup.get_text(separator='\n', strip=True)
                scraped_data += f"--- Page: {current_url} ---\n{text_content}\n\n"

                for link in soup.find_all('a', href=True):
                    absolute_url = urljoin(start_url, link['href'])
                    if is_valid(absolute_url, start_url) and absolute_url not in visited_urls:
                        urls_to_visit.add(absolute_url)

            except Exception as e:
                print(f"  Error scraping {current_url}: {e}")
                continue
            
            # Add a small delay
            await page.wait_for_timeout(1000)

        await browser.close()

    with open(output_file, "w", encoding="utf-8") as file:
        file.write(scraped_data)
        print(f"\nSuccessfully scraped {len(visited_urls)} pages and saved to {output_file}")

if __name__ == "__main__":
    # Example URL for a dynamic site
    # This site relies on JS to load content, so you need a headless browser
    college_url = "https://www.srit.org/" 
    # Use this line to run the dynamic scraper
    # asyncio.run(scrape_website_dynamic(dynamic_site_url))
    
    # You can also use this for static sites; it just takes longer
    asyncio.run(scrape_website_dynamic(college_url))