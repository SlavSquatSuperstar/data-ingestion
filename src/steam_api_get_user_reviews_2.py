"""
Gathers recent user reviews for one app, with pagination, using the Steam Web API.

Sources:

- https://partner.steamgames.com/doc/webapi

- https://steamcommunity.com/dev/apikey

Usage: ``python3 steam_api_get_user_reviews_2.py``
"""

from datetime import datetime
import pandas as pd
import time
from utils import *

if __name__ == '__main__':
    """
    App Info Columns (gathered from another endpoint or by scraping):
    - appid: UID of the app
    - name: Name of the app
    - total_reviews: Number of reviews available
    """
    appid = 440
    name = 'Team Fortress 2'
    total_reviews = 0

    """
        User Review Columns:
        - appid: UID of the app
        - recommendationid (primary key): UID of the review
        - timestamp_updated: Timestamp of latest update
        - review: Review text
        - language: Review language
        - voted_up: Review rating (binary)
        - author.steamid: UID of the user
        """
    df_columns = [
        'appid', 'recommendationid', 'timestamp_updated',
        'review', 'language', 'voted_up',
        'author',
    ]
    reviews_df = pd.DataFrame(columns=df_columns)

    filter_by = 'recent'
    num_per_page = 100
    day_range = 30
    cursor = '*'  # For pagination
    reviews_to_get = 1_000
    page = 1
    print(f"Fetching Steam user reviews for app {name} ({appid}) by {filter_by} within {day_range} days with {num_per_page} per page")

    # Get reviews until limit reached
    while reviews_df.shape[0] < reviews_to_get:
        api_url = (f"https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/?"
                   f"appid={appid}"
                   f"&filter={filter_by}"
                   f"&day_range={day_range}"
                   f"&num_per_page={num_per_page}"
                   f"&cursor={cursor}")
        cache_path = f"steam/reviews_{appid}_{filter_by}_{num_per_page}_p{page}.json"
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
            # Rate limited
            elif response.status_code == 429:
                print("Exceeded rate limit")
                break
            elif not response_is_ok(response):
                break

            # Save JSON to cache
            json_data = get_response_json(response)
            if json_data is not None:
                save_json_to_cache(json_data, cache_path)

        if json_data is not None:
            # Check if reviews present
            if not json_data['response']['query_summary']['num_reviews'] > 0:
                print("No reviews found")
                break
            if page == 1:
                total_reviews = json_data['response']['query_summary']['total_reviews']
            cursor = json_data['response']['cursor']
            page += 1

            page_reviews_df = pd.DataFrame(json_data['response']['reviews'], columns=df_columns)
            reviews_df = pd.concat([reviews_df, page_reviews_df], ignore_index=True)

        if not is_cached:
            # Use 1 (new) request per 5 seconds to be safe
            time.sleep(5)

    # Extract author steam ID
    reviews_df['author.steamid'] = reviews_df['author'].apply(lambda rec: rec.get('steamid'))
    reviews_df['timestamp_updated'] = reviews_df['timestamp_updated'].apply(
        lambda ts: datetime.fromtimestamp(ts).isoformat()
    )
    reviews_df['appid'] = appid
    df_columns.remove('author')

    # Save review data to CSV
    reviews_csv_path = Path(OUTPUT_FOLDER, f"steam/reviews_{appid}_recent_{day_range}_days.csv")
    print(f"Gathered {len(reviews_df)} reviews out of {total_reviews} available")
    print(f"Saved user reviews to {reviews_csv_path}")
    reviews_df.to_csv(reviews_csv_path, index=False, columns=df_columns)
