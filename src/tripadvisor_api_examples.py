"""
Example calls to and responses from Tripadvisor Terra API.
"""

# import requests
from datetime import datetime

if __name__ == '__main__':
    headers = {
        'X-API-Key': 'YOUR_API_KEY'
    }

    # Search the first 20 pizza restaurants in NY
    keyword = "pizza"
    location = "New York"
    size = 20
    category = "RESTAURANT"
    page = 1
    url = (f"https://terra.tripadvisor.com/api/locations/search?search_type=NAME"
           f"&query={keyword}"
           f"&category={category}"
           f"&location={location}"
           f"&size={size}"
           f"&page={page}")

    # response = requests.get(url, headers=headers).json()
    # Sample response
    response = {
        'data': [
            {
                'id': 123,
                'names': [
                    {
                        'language': 'en',
                        'value': 'World Famous Pizza'
                    },
                ],
            },
        ],
        'pagination': {
            'page': 1,
            'size': 20,
            'total_elements': 100,
            'total_pages': 5,
        },
    }
    locations = []
    for loc in response['data']:
        locations.append((loc['names'][0]['value'], loc['id']))

    # Collect reviews for all locations returned
    reviews = []
    for name, id in locations:
        url = f"https://terra.tripadvisor.com/api/locations/{id}/reviews"
        # response = requests.get(url, headers=headers).json()
        response = {
            'data': [
                {
                    'id': 1234,
                    'publish_ts': 1767225600,
                    'rating': 4,
                    'text': [
                        {
                            'language': 'en',
                            'value': "The food was delicious, but the waiting times were really long. Might come back again.",
                        }
                    ]
                },
                {
                    'id': 5678,
                    'publish_ts': 1767225600,
                    'rating': 1,
                    'text': [
                        {
                            'language': 'en',
                            'value': "The staff were horribly rude, and the bathrooms were disgusting! Don't waste your money!",
                        }
                    ]
                },
            ],
            'pagination': {
                'page': 1,
                'size': 20,
                'total_elements': 1000,
                'total_pages': 50,
            },
        }

        # Sample response
        print(f"Reviews for {name} ({id}):")
        for rev in response['data']:
            ts = datetime.fromtimestamp(rev['publish_ts']).isoformat()
            reviews.append((rev['id'], rev['rating'], rev['publish_ts'], rev['text'][0]['value']))
            print(f"- ({rev['rating']}/5) ({ts}) {rev['text'][0]['value']}")

        # Count reviews returned vs available
        print(f"- {len(response['data'])} reviews for this location processed out of {response['pagination']['total_elements']} available")

    # Count total locations and reviews processed
    print(f"{len(locations)} locations processed")
    print(f"{len(reviews)} total reviews processed")