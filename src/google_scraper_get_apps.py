"""
Gathers app ids from the Google Play Store.

Sources:

- https://github.com/JoMingyu/google-play-scraper


- https://github.com/Mohammedcha/gplay-scraper

Usage: ``python3 google_scraper_get_apps.py``
"""
from datetime import datetime
from gplay_scraper import GPlayScraper, Config
from google_play_scraper import search
from google_play_scraper.exceptions import GooglePlayScraperException
import pandas as pd
import urllib.error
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

    df_columns = ['appId', 'title']
    apps_df = pd.DataFrame(columns=df_columns)

    # Search top charts
    collections = ['TOP_FREE', 'TOP_PAID']
    category = 'APPLICATION'
    count = 30

    for collection in collections:
        list_cache_path = f"google2/list_{category.lower()}_{collection.lower()}_{count}.json"
        print(f"Fetching {count} {category.lower()}s for {collection.lower()}")
        if exists_in_cache(list_cache_path):
            print("Cached version exists")
            apps_data = get_json_from_cache(list_cache_path)

        else:
            apps_data = scraper.list_get_fields(
                collection=collection,
                fields=df_columns,
                category=category,
                lang=language,
                country=country,
                count=count
            )
            if apps_data is not None:
                save_json_to_cache(apps_data, list_cache_path)
        if apps_data is None:
            print("Found no top charts")
            continue

        new_apps_df = pd.DataFrame(apps_data, columns=df_columns)
        apps_df = pd.concat([apps_df, new_apps_df], ignore_index=True)

    # Search by keyword
    # Note: gplay-scraper's search_* methods do not return results
    count = 30
    search_queries = ['weather', 'language', 'notes', 'messenger']
    for query in search_queries:
        search_cache_path = f"google1/search_{query}_{count}.json"
        print(f"Searching {count} results for '{query}'")
        if exists_in_cache(search_cache_path):
            print("Cached version exists")
            apps_data = get_json_from_cache(search_cache_path)
        else:
            try:
                apps_data = search(
                    query,
                    lang=language,
                    country=country,
                    n_hits=count,
                    timeout=TIMEOUT_SECONDS
                )
                save_json_to_cache(apps_data, search_cache_path)
            except urllib.error.URLError as e:
                print("Could not resolve URL")
                exit(1)
            except GooglePlayScraperException as e:
                print("Found no search results")
                exit(1)

        new_apps_df = pd.DataFrame(apps_data, columns=df_columns)
        apps_df = pd.concat([apps_df, new_apps_df], ignore_index=True)

    # Search related
    count = 30
    for idx in apps_df.index[:10]:
        app_id = apps_df.at[idx, 'appId']
        related_cache_path = f"google1/related_{app_id}_{count}.json"
        print(f"Searching {count} related for {app_id}")
        if exists_in_cache(related_cache_path):
            print("Cached version exists")
            apps_data = get_json_from_cache(related_cache_path)
        else:
            apps_data = scraper.similar_get_fields(
                app_id,
                fields=df_columns,
                lang=language,
                country=country,
                count=count
            )
            if apps_data is not None:
                save_json_to_cache(apps_data, related_cache_path)

        if apps_data is None:
            print("Found no related apps")
            continue

        new_apps_df = pd.DataFrame(apps_data, columns=df_columns)
        apps_df = pd.concat([apps_df, new_apps_df], ignore_index=True)

    # Save apps_data data to CSV
    apps_df = apps_df.drop_duplicates(subset='appId', keep='first')
    apps_csv_path = get_output_path(f"google/apps.csv")
    print(f"Gathered {len(apps_df)} apps")
    print(f"Saved apps list to {apps_csv_path}")
    apps_df.to_csv(apps_csv_path, index=False, columns=df_columns)
