"""
Checks the level of scraping protection a webpage has.
"""

import json
import requests
from bs4 import BeautifulSoup
from pathlib import Path

if __name__ == '__main__':
    json_path = './scraper_test_sites.json'

    with open(json_path) as json_file:
        site_urls = json.load(json_file)
        print(site_urls)

    for site_name, site_url in site_urls.items():
        print("Parsing", site_name, site_url)

        # Check cache
        cache_path = Path(f'../cache/{site_name}.html')
        if cache_path.exists():
            print("Cached version exists")
            continue

        # Fetch URL
        try:
            response = requests.get(site_url)  # GET request
        except requests.exceptions.ConnectionError:
            print("Could not resolve URL")  # No internet or invalid URL
            continue

        # Check status code
        if response.status_code == 200:

            # Save to cache
            with cache_path.open('w') as f:
                f.write(response.text)
            print(f"Cached page at {cache_path}")
        else:
            print(f"Response returned error {response.status_code}")
            continue

        # Parse the page
        parser = BeautifulSoup(response.content, 'html.parser')  # Parse the raw bytes
        print(f"Fetched page {parser.title.string}")
