"""
Gets a list of app IDs and names using the Steam Web API (requires key).

Sources:

- https://partner.steamgames.com/doc/webapi

- https://steamcommunity.com/dev/apikey

Usage: ``python3 steam_api_get_apps.py``
"""

import pandas as pd
from utils import *

HEADERS = {
    'x-webapi-key': '',  # Steam web API key, required for store service
}


def fetch_json_from_url(request_cache_path: str, request_url: str) -> dict[str, Any] | None:
    # Check cache
    if exists_in_cache(request_cache_path):
        print("Cached version exists")
        json_data = get_json_from_cache(request_cache_path)
        return json_data
    else:
        # Fetch URL and check status
        response = fetch_url(request_url, headers=HEADERS)
        if response is None or not response_is_ok(response):
            return None

        # Save JSON to cache
        json_data = get_response_json(response)
        if json_data is not None:
            save_json_to_cache(json_data, request_cache_path)
        return json_data


def get_app_list(last_appid: int = 0, max_results: int = 10000) -> dict[str, Any] | None:
    """
    Fetches the list of apps with starting after `last_appid`.
    :param last_appid: The last app ID of the previous request (default 0)
    :param max_results: The maximum number of results to return (default 10,000)
    :return: The JSON response, or nothing if the request fails
    """
    # Load the Steam web API key from the environment
    load_dotenv()
    steam_api_key = os.getenv('STEAM_API_KEY')
    if steam_api_key is None:
        print("Steam API key is not set in .env")
        exit(1)
    HEADERS['x-webapi-key'] = steam_api_key

    print(f"Fetching Steam apps from {last_appid} with count {max_results}")
    api_url = (f"https://api.steampowered.com/IStoreService/GetAppList/v1/"
               f"?last_appid={last_appid}&max_results={max_results}")
    cache_path = f"steam/apps_{last_appid}_{last_appid + max_results}.json"
    return fetch_json_from_url(cache_path, api_url)


if __name__ == '__main__':
    last_appid = 0
    max_appid = 1_000_000

    csv_path = Path(OUTPUT_FOLDER, 'steam/apps.csv')
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    df_columns = ['appid', 'name']
    apps_df = pd.DataFrame(columns=df_columns)

    # No need to rate limit since parsing takes a while
    while last_appid <= max_appid:
        response_json = get_app_list(last_appid)
        if response_json is None:
            break

        new_last_app_id = response_json['response']['last_appid']
        response_apps = response_json['response']['apps']
        print(f"Got {len(response_apps)} apps between {last_appid} and {new_last_app_id}")
        last_appid = new_last_app_id

        new_apps_df = pd.DataFrame(response_apps, columns=df_columns)
        apps_df = pd.concat([apps_df, new_apps_df], ignore_index=True)

    # Save app IDs and names to CSV
    print(f"Saved apps list to {csv_path}")
    apps_df.to_csv(csv_path, index=False)

