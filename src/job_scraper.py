"""
Automated web scraper for fake job postings.

Usage: ``python3 job_scraper.py``

Sources:

- https://realpython.com/beautiful-soup-web-scraper-python/

- https://www.scrapingbee.com/blog/python-web-scraping-beautiful-soup/

"""

import csv
import requests
from bs4 import BeautifulSoup
from datetime import date as date_t
from pathlib import Path


# https://realpython.github.io/fake-jobs/
# #ResultsContainer card-content >
#   .media
#       .title
#       .subtitle.company
#   .content
#       .location
#       p > time
#   .card-footer
#       a (Learn)
#       a (Apply)
#
# https://realpython.github.io/fake-jobs/jobs/<job_name>[.html]
# .content > p

class Posting:
    def __init__(self, title: str, company: str, location: str, date: str, apply_url: str):
        self.title = title
        self.company = company
        self.location = location
        self.date = date_t.fromisoformat(date)  # YYYY-MM-DD
        self.apply_url = apply_url

    def __str__(self) -> str:
        return f'{self.title}\n- {self.company}\n- {self.location}\n- {self.date}\n- {self.apply_url}'


def get_text(element) -> str:
    return element.text.strip()


def get_posting(card) -> Posting:
    title = get_text(card.find(class_='title'))
    company = get_text(card.find(class_='subtitle'))
    location = get_text(card.find(class_='location'))
    date = card.find('time')['datetime']
    apply_url = card.find_all('a')[1]['href']  # Find the second anchor tag
    return Posting(title, company, location, date, apply_url)


def export_postings(results: list[Posting], keyword: str):
    if keyword == '':
        filename = 'all'
    else:
        filename = keyword.lower()

    csv_path = f'../out/{filename}.csv'
    with open(csv_path, 'w', newline='') as csv_file:
        fields = ['title', 'company', 'location', 'date', 'apply_url']
        writer = csv.DictWriter(csv_file, delimiter=',', quotechar='\"', fieldnames=fields)
        writer.writeheader()
        for posting in results:
            writer.writerow(posting.__dict__)

    print("Saved postings to", csv_path)


def filter_postings(keyword: str) -> list[Posting]:
    if keyword != '':
        print(f"Listing all postings for \"{keyword}\":\n")
        # Find titles and get their ancestor card-contents
        contains_ignore_case = lambda text: keyword.lower() in text.lower()
        titles = container.find_all(class_='title', string=contains_ignore_case)
        cards = [title_elem.parent.parent.parent for title_elem in titles]
    else:
        print("Listing all postings:")
        # Get all cards
        cards = container.find_all(class_='card-content')  # Get elements by class

    # Create postings
    results = [get_posting(card) for card in cards]
    for posting in results:
        print(posting, "\n")

    if len(results) == 0:
        print("No postings found")
    else:
        print(f"Found {len(results)} postings")
    return results


if __name__ == '__main__':
    path = 'fake-jobs'
    url = f'https://realpython.github.io/{path}/'
    print("Parsing URL", url)

    # Check cache
    cache_path = Path(f'../cache/{path}.html')
    content = None
    if cache_path.exists():
        use_cache = input("Use cached entry? [Y/n] ")
        if use_cache == '' or use_cache.lower() == 'y':
            # Use cache
            with cache_path.open('r') as f:
                content = f.read()
        else:
            # Clear cache
            print("Cleared cache")
            cache_path.unlink(missing_ok=True)

    # Fetch URL
    if content is None:
        try:
            response = requests.get(url)  # GET request
        except requests.exceptions.ConnectionError:
            print("Could not resolve URL")  # No internet or invalid URL
            exit(1)

        # Check status code
        if response.status_code == 200:
            content = response.content

            # Save to cache
            with cache_path.open('w') as f:
                f.write(response.text)
            print(f"Cached page at {cache_path}")
        else:
            print("Response returned an error")
            exit(1)

    # Parse the page
    parser = BeautifulSoup(content, 'html.parser')  # Parse the raw bytes
    print(f"Fetched page {parser.title.string}")
    container = parser.find(id='ResultsContainer')  # Get element by id
    if container is None:
        print("No content found")
        exit(1)

    filter_keywords = input('Filter jobs by title (comma-separated): ').split(",")
    # filter_keywords = ['Python']

    for keyword in filter_keywords:
        filter_keyword = keyword.strip()
        postings = filter_postings(filter_keyword)
        export_postings(postings, filter_keyword)
