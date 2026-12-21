"""
Gathers recent user reviews for one app, with pagination, using the Apple App Store RSS feed.

Sources:

- https://www.replyargus.com/blog/app-store-reviews-rss-feed

- https://rss.marketingtools.apple.com/

Usage: ``python3 apple_rss_get_user_reviews.py``
"""

import pandas as pd
import time
from utils import *

if __name__ == '__main__':
    """
    App Info Columns (gathered from top charts RSS or by scraping):
    - appid: UID of the app
    - name: Name of the app
    - total_reviews: Number of reviews available
    """
    app_id = 570060128
    name = 'Duolingo'
    total_reviews = 500

    """
        User Review Columns:
        - app_id: UID of the app
        - id (primary key): UID of the review
        - updated: Timestamp of latest update
        - title: Review title
        - content: Review text
        - rating: Review rating (out of 5)
        - author_id: UID of the user
        - country: Country of the user
        """
    df_columns = [
        'app_id', 'id', 'updated',
        'title', 'content', 'im:rating', 'rating',
        'author', 'author_id', 'country'
    ]
    country = 'us'
    reviews_df = pd.DataFrame(columns=df_columns)
    sort_by = 'recent'
    max_pages = 10
    page = 1
    print(f"Fetching Apple user reviews for app {name} ({app_id}) by {sort_by}")

    # Get reviews until limit reached
    while page <= max_pages:
        api_url = (f"https://itunes.apple.com/{country}/rss/customerreviews"
                   f"/id={app_id}"
                   f"/page={page}"
                   f"/sortBy=most{sort_by.capitalize()}/json")
        cache_path = f"apple/reviews_{app_id}_{sort_by}_p{page}.json"
        print(f"Fetching page {page}")

        # Check cache
        is_cached = exists_in_cache(cache_path)
        if is_cached:
            print("Cached version exists")
            json_data = get_json_from_cache(cache_path)
        else:
            # Fetch URL and check status
            # TODO implement retry strategy
            response = fetch_url(api_url)
            if response is None:
                break
            elif not response_is_ok(response):
                break

            # Save JSON to cache
            json_data = get_response_json(response)
            if json_data is not None:
                save_json_to_cache(json_data, cache_path)

        if json_data is not None:
            # Check if reviews present
            if 'entry' not in json_data['feed']:
                print("No reviews found")
                break
            page += 1

            page_reviews_df = pd.DataFrame(json_data['feed']['entry'], columns=df_columns)
            reviews_df = pd.concat([reviews_df, page_reviews_df], ignore_index=True)

    # Extract fields
    get_label_str = lambda rec: rec['label']
    get_label_int = lambda rec: int(rec['label'])
    get_author_id = lambda rec: int(rec['uri']['label'].split('/')[-1][2:])  # Get the integer after "https://.../id"
    transforms = {
        'id': get_label_int,
        'updated': get_label_str,
        'title': get_label_str,
        'content': get_label_str,
        ('rating', 'im:rating'): get_label_int,
        ('author_id', 'author'): get_author_id,
    }
    for col, xf in transforms.items():
        if type(col) is tuple:
            reviews_df[col[0]] = reviews_df[col[1]].apply(xf)
        else:
            reviews_df[col] = reviews_df[col].apply(xf)

    reviews_df['app_id'] = app_id
    reviews_df['country'] = country
    for col in ['im:rating', 'author']:
        df_columns.remove(col)

    # Save review data to CSV
    reviews_csv_path = get_output_path(f"apple/reviews_{app_id}_recent.csv")
    print(f"Gathered {len(reviews_df)} reviews out of {total_reviews} available")
    print(f"Saved user reviews to {reviews_csv_path}")
    reviews_df.to_csv(reviews_csv_path, index=False, columns=df_columns)
