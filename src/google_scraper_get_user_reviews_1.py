"""
Gathers recent user reviews for one app, with pagination using the google-play-scraper library.

Sources:

- https://github.com/JoMingyu/google-play-scraper

Usage: ``python3 google_scraper_get_user_reviews_1.py``
"""
import urllib.error

from google_play_scraper import Sort, app, reviews
from google_play_scraper.exceptions import GooglePlayScraperException
import pandas as pd
from utils import *

if __name__ == '__main__':
    """
    App Info Columns (gathered from 'app' function):
    - appid (primary key): UID of the app
    - name: Name of the app
    - reviews: Number of text reviews available
    """
    language = 'en'
    country = 'us'
    app_id = 'com.duolingo'
    app_cache_path = f"google1/app_{app_id}.json"

    print(f"Fetching app details for {app_id}")
    if exists_in_cache(app_cache_path):
        print("Cached version exists")
        app_details = get_json_from_cache(app_cache_path)
    else:
        try:
            app_details = app(
                app_id,
                lang=language,
                country=country,
                timeout=TIMEOUT_SECONDS
            )
            save_json_to_cache(app_details, app_cache_path)
        except urllib.error.URLError as e:
            print("Could not resolve URL")
            exit(1)
        except GooglePlayScraperException as e:
            print("Could not find app")
            exit(1)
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

    sort_by = Sort.NEWEST
    reviews_to_get = 1_000
    num_per_page = 200
    page = 1
    continuation_token = None  # For pagination
    score = None  # All scores
    print(f"Fetching Google user reviews for app {name} ({app_id}) by {sort_by.name.lower()}")

    # Get reviews until target reached
    while reviews_df.shape[0] < reviews_to_get:
        cache_path = f"google1/reviews_{app_id}_{sort_by.name.lower()}_p{page}.json"
        print(f"Fetching page {page}")

        # Check cache
        is_cached = exists_in_cache(cache_path)
        if is_cached:
            print("Cached version exists")
            json_data = get_json_from_cache(cache_path)
        else:
            # Fetch URL
            try:
                json_data, continuation_token = reviews(
                    app_id,
                    lang=language,
                    country=country,
                    sort=sort_by,
                    count=num_per_page,
                    filter_score_with=score,
                    continuation_token=continuation_token,
                    timeout=TIMEOUT_SECONDS,
                )
                # Save JSON to cache
                # Serialize datetime to string first
                if json_data is not None:
                    for review in json_data:
                        review['at'] = review['at'].isoformat()
                save_json_to_cache(json_data, cache_path)
            except urllib.error.URLError as e:
                print("Could not resolve URL")
                exit(1)
            except GooglePlayScraperException as e:
                print("Could not find app")
                exit(1)

        if json_data is not None:
            # Check if reviews present
            if len(json_data) == 0:
                print("No reviews found")
                break
            page += 1

            page_reviews_df = pd.DataFrame(json_data, columns=df_columns)
            reviews_df = pd.concat([reviews_df, page_reviews_df], ignore_index=True)

    # Extract fields
    reviews_df['appId'] = app_id
    reviews_df['updated'] = reviews_df['at']
    reviews_df['language'] = language
    reviews_df['country'] = country
    df_columns.remove('at')

    # Save review data to CSV
    reviews_csv_path = get_output_path(f"google1/reviews_{app_id}_{sort_by.name.lower()}.csv")
    print(f"Gathered {len(reviews_df)} reviews out of {total_reviews} available")
    print(f"Saved user reviews to {reviews_csv_path}")
    reviews_df.to_csv(reviews_csv_path, index=False, columns=df_columns)
