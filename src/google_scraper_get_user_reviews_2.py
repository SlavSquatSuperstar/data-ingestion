"""
Gathers recent user reviews for one app, with pagination using the gplay-scraper library.

Sources:

- https://github.com/Mohammedcha/gplay-scraper

Usage: ``python3 google_scraper_get_user_reviews_2.py``
"""
from datetime import datetime
from gplay_scraper import GPlayScraper
import pandas as pd
from utils import *

if __name__ == '__main__':
    scraper = GPlayScraper(http_client="requests")

    """
    App Info Columns (gathered from another function):
    - appid (primary key): UID of the app
    - name: Name of the app
    - reviews: Number of text reviews available
    """
    language = 'en'
    country = 'us'
    app_id = 'com.duolingo'
    app_cache_path = f"google2/app_{app_id}.json"

    print(f"Fetching app details for {app_id}")
    if exists_in_cache(app_cache_path):
        print("Cached version exists")
        app_details = get_json_from_cache(app_cache_path)
    else:
        app_details = scraper.app_get_fields(
            app_id,
            fields=['title', 'reviews'],
            lang=language,
            country=country,
        )
        if app_details is None:
            print("Could not fetch app details")
            exit(1)
        save_json_to_cache(app_details, app_cache_path)
    name = app_details['title']
    total_reviews = app_details['reviews']

    """
    User Review Columns:
    - appId: UID of the app
    - reviewId: (primary key): UID of the review
    - updated: Timestamp of latest update
    - content: Review text
    - language: Language of the review
    - score: Review rating (out of 5)
    - userName: Name of the user
    - country: Country of the user
    """
    df_columns = [
        'appId', 'reviewId', 'updated', 'at',
        'content', 'score', 'language',
        'userName', 'country'
    ]
    reviews_df = pd.DataFrame(columns=df_columns)

    # Note: Impossible to paginate without using internal code
    sort_by = "NEWEST"
    reviews_to_get = 1_000
    print(f"Fetching Google user reviews for app {name} ({app_id}) by {sort_by.lower()}")

    # Get reviews until target reached
    cache_path = f"google2/reviews_{app_id}_{sort_by.lower()}_{reviews_to_get}.json"
    print(f"Fetching first {reviews_to_get} (will take a while)")

    # Check cache
    is_cached = exists_in_cache(cache_path)
    if is_cached:
        print("Cached version exists")
        json_data = get_json_from_cache(cache_path)
    else:
        # Fetch URL
        json_data = scraper.reviews_get_fields(
            app_id,
            fields=df_columns,
            lang=language,
            country=country,
            sort=sort_by,
            count=reviews_to_get,
        )
        # Save JSON to cache
        save_json_to_cache(json_data, cache_path)

    if json_data is not None:
        # Check if reviews present
        if len(json_data) == 0:
            print("No reviews found")
            exit(1)

        page_reviews_df = pd.DataFrame(json_data, columns=df_columns)
        reviews_df = pd.concat([reviews_df, page_reviews_df], ignore_index=True)

    # Extract fields
    reviews_df['appId'] = app_id
    reviews_df['updated'] = reviews_df['at'].apply(lambda dt: datetime.fromisoformat(dt))
    reviews_df['language'] = language
    reviews_df['country'] = country
    df_columns.remove('at')

    # Save review data to CSV
    reviews_csv_path = get_output_path(f"google2/reviews_{app_id}_{sort_by.lower()}.csv")
    print(f"Gathered {len(reviews_df)} reviews out of {total_reviews} available")
    print(f"Saved user reviews to {reviews_csv_path}")
    reviews_df.to_csv(reviews_csv_path, index=False, columns=df_columns)
