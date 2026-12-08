"""
Checks the level of scraping protection a webpage has.

Usage: ``python3 initial_scraper_test.py``

Sources:

- https://www.scrapingbee.com/blog/web-scraping-without-getting-blocked/

- https://www.useragents.me/
"""

import json
import requests
from bs4 import BeautifulSoup
from pathlib import Path

timeout = 5  # Timeout in seconds

headers = {
    'user-agent': "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
}

if __name__ == '__main__':
    json_path = './scraper_test_sites.json'

    with open(json_path) as json_file:
        site_urls = json.load(json_file)

    for site_name, site_url in site_urls.items():
        print("Parsing", site_name, site_url)

        # Check cache
        cache_path = Path(f'../cache/{site_name}.html')
        if cache_path.exists():
            print("Cached version exists")
            continue

        # Fetch URL
        try:
            # GET request with user agent
            response = requests.get(site_url, headers=headers, timeout=timeout)
        except requests.exceptions.ConnectionError:
            print("Could not resolve URL")  # No internet or invalid URL
            continue
        except requests.exceptions.Timeout:
            print("Request timed out")  # Timed out
            continue

        # Check status code
        if response.status_code == 200:
            # Save to cache
            with cache_path.open('w') as f:
                f.write(response.text)
            print(f"Cached page at {cache_path}")
        else:
            print(f"Response returned code {response.status_code}")
            continue

        # Parse the page
        parser = BeautifulSoup(response.content, 'html.parser')  # Parse the raw bytes
        print(f"Fetched page {parser.title.string}")
