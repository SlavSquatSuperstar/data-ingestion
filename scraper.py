"""
Automated web scraper for fake job postings.

Sources:

- https://realpython.com/beautiful-soup-web-scraper-python/

- https://www.scrapingbee.com/blog/python-web-scraping-beautiful-soup/

"""

import csv
import requests
from bs4 import BeautifulSoup
from datetime import date as date_t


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


if __name__ == '__main__':
    # Fetch url
    try:
        url = 'https://realpython.github.io/fake-jobs/'
        print("Parsing url", url)
        response = requests.get(url)  # GET request
    except requests.exceptions.ConnectionError:
        print("Could not resolve URL")  # No internet or invalid url
        exit(1)

    # Check status code
    if response.status_code == 200:
        parser = BeautifulSoup(response.content, 'html.parser')  # Parse the raw bytes
        print(f"Received page {parser.title.string}")
    else:
        print("Response returned an error")
        exit(1)

    container = parser.find(id='ResultsContainer')  # Get element by id
    if container is None:
        print("No content found")
        exit(1)

    filter_keyword = input('Filter jobs by title: ').lower()
    # filter_keyword = 'Python'
    if len(filter_keyword) != 0:
        print(f"Listing all postings for \"{filter_keyword}\":\n")
        # Find titles and get their ancestor card-contents
        contains_ignore_case = lambda text: filter_keyword.lower() in text.lower()
        titles = container.find_all(class_='title', string=contains_ignore_case)
        cards = [title_elem.parent.parent.parent for title_elem in titles]
    else:
        print("Listing all postings:")
        # Get all cards
        cards = container.find_all(class_='card-content')  # Get elements by class

    # Create and print postings
    postings = [get_posting(card) for card in cards]
    for posting in postings:
        print(posting, "\n")

    if len(postings) == 0:
        print("No postings found")
    else:
        print(f"Found {len(postings)} postings")

    # Export postings
    filename = 'out/postings.csv'
    with open(filter_keyword, 'w', newline='') as csv_file:
        fields = ['title', 'company', 'location', 'date', 'apply_url']
        writer = csv.DictWriter(csv_file, delimiter=',', quotechar='\"', fieldnames=fields)
        writer.writeheader()
        for posting in postings:
            writer.writerow(posting.__dict__)

    print("Saved postings to", filename)
