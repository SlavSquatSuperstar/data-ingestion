"""
Gathers user reviews per app using the Steam Web API.

Sources:

- https://partner.steamgames.com/doc/webapi

- https://steamcommunity.com/dev/apikey

Usage: ``python3 steam_api_get_user_reviews.py``
"""

import pandas as pd
import time
from utils import *

if __name__ == '__main__':
    apps_csv_path = Path(OUTPUT_FOLDER, 'steam/apps_first_100.csv')
    apps_csv_path.parent.mkdir(parents=True, exist_ok=True)
    apps_df = pd.read_csv(apps_csv_path, header=0)

    df_columns = [
        'appid', 'recommendationid', 'timestamp_updated', 'voted_up', 'votes_up', 'refunded',
        'author', 'author.steamid', 'author.num_reviews', 'author.playtime_at_review',
    ]
    reviews_df = pd.DataFrame(columns=df_columns)
    reviews_csv_path = Path(OUTPUT_FOLDER, 'steam/reviews_helpful_first_100.csv')

    get_steamid = lambda rec: rec.get('steamid')
    get_numreviews = lambda rec: rec.get('num_reviews')
    get_playtime_at_review = lambda rec: rec.get('playtime_at_review')

    for row in apps_df.itertuples():
        appid = row.appid
        name = row.name

        filter_by = 'helpful'
        num_per_page = 100
        cursor = "*"
        api_url = f"https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/?appid={appid}&filter={filter_by}&num_per_page={num_per_page}&cursor={cursor}"
        print(f"Fetching Steam user reviews for {name} ({appid}) by {filter_by} with count {num_per_page}")
        cache_path = f"steam/reviews_{appid}_{filter_by}_{num_per_page}.json"

        # Check cache
        is_cached = exists_in_cache(cache_path)
        if is_cached:
            print("Cached version exists")
            json_data = get_json_from_cache(cache_path)
        else:
            # Fetch URL and check status
            response = fetch_url(api_url)
            if response is None:
                continue
            # Being rate limited
            elif response.status_code == 429:
                print("Exceeded rate limit")
                exit(1)
            elif not response_is_ok(response):
                continue

            # Save JSON to cache
            json_data = get_response_json(response)
            if json_data is not None:
                save_json_to_cache(json_data, cache_path)

        if json_data is not None:
            # Check if reviews present
            has_reviews = json_data['response']['query_summary']['num_reviews'] > 0
            if not has_reviews:
                continue

            response_reviews = json_data['response']['reviews']
            new_reviews_df = pd.DataFrame(response_reviews[:100], columns=df_columns)
            new_reviews_df['author.steamid'] = new_reviews_df['author'].apply(get_steamid)
            new_reviews_df['author.num_reviews'] = new_reviews_df['author'].apply(get_numreviews)
            new_reviews_df['author.playtime_at_review'] = new_reviews_df['author'].apply(get_playtime_at_review)
            new_reviews_df['appid'] = appid
            reviews_df = pd.concat([reviews_df, new_reviews_df], ignore_index=True)

        # Get app details
        # api_url = f"https://store.steampowered.com/api/appdetails?appids={appid}"
        # print(f"Fetching Steam app details for {appid}")
        # cache_path = f"steam/app_details_{appid}.json"

        if not is_cached:
            # Use 1 (new) request per 5 seconds to be safe
            time.sleep(5)

    # Save review data to CSV
    # Don't save author
    df_columns.remove('author')
    print(f"Saved user reviews to {reviews_csv_path}")
    reviews_df.to_csv(reviews_csv_path, index=False, columns=df_columns)
