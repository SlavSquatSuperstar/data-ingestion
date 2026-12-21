"""
Provides utility methods for fetching HTML and JSON from URLs and storing
responses.

Usage: ``from utils import *``
"""

import json
import requests
from bs4 import BeautifulSoup
from env import *
from requests import Response
from pathlib import Path
from typing import Any


def exists_in_cache(path_in_cache: str) -> bool:
    """
    Check whether a file exists in the cache. Specify the cache directory
    with the ``CACHE_FOLDER`` global variable.

    :param path_in_cache: The path inside the cache directory, including
    file extensions
    :return: True if the file exists, false otherwise
    """
    cache_path = Path(CACHE_FOLDER, path_in_cache)
    return cache_path.exists()


def get_html_from_cache(path_in_cache: str) -> BeautifulSoup | None:
    """
    Read an HTML document from a file in the cache.

    :param path_in_cache: The path inside the cache directory, including
    file extensions
    :return: The parser, or None if the file does not exist
    """
    try:
        cache_path = Path(CACHE_FOLDER, path_in_cache)
        with cache_path.open('r') as f:
            content = f.read()
            return BeautifulSoup(content, 'html.parser')
    except FileNotFoundError:
        print(f"File {path_in_cache} does not exist in cache")
        return None


def save_html_to_cache(html: str, path_in_cache: str):
    """
    Save an HTML document to a file in the cache.

    :param html: The HTML document
    :param path_in_cache: The path inside the cache directory, including
    file extensions
    :return: The parser, or None if the file does not exist
    """
    cache_path = Path(CACHE_FOLDER, path_in_cache)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    with cache_path.open('r') as f:
        f.write(html)
        print("Saved HTML to", cache_path)


def get_json_from_cache(path_in_cache: str) -> dict | None:
    """
    Reads an JSON object from a file in the cache.

    :param path_in_cache: The path inside the cache directory, including
    file extensions
    """
    try:
        cache_path = Path(CACHE_FOLDER, path_in_cache)
        with cache_path.open('r') as f:
            json_object = json.load(f)
            return json_object
    except FileNotFoundError:
        print(f"File {path_in_cache} does not exist in cache")
        return None
    except json.JSONDecodeError:
        print(f"File {path_in_cache} does not contain valid JSON")
        return None


def save_json_to_cache(json_object: dict[str, Any], path_in_cache: str, indent: int = 4):
    """
    Save a JSON object to a file in the cache.

    :param json_object: The JSON object
    :param path_in_cache: The path inside the cache directory, including
    file extensions
    :param indent: The number of spaces per indent (default 4)
    """
    cache_path = Path(CACHE_FOLDER, path_in_cache)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    with cache_path.open('w') as f:
        json.dump(json_object, f, indent=indent)
        print("Saved JSON to", cache_path)


def fetch_url(url: str, headers: dict[str, str] | None = None) -> Response | None:
    """
    Fetches a webpage and returns the raw response.

    :param url: The URL to fetch
    :param headers: The HTTP request headers
    :return: The HTTP response, or None
    """
    # Fetch URL
    try:
        # Send GET request with headers
        response = requests.get(url, headers=headers, timeout=TIMEOUT_SECONDS)
        print("Fetching URL", url)
    except requests.exceptions.ConnectionError:
        print("Could not resolve URL")  # No internet or invalid URL
        return None
    except requests.exceptions.Timeout:
        print("Request timed out")  # Timed out
        return None

    # Got a response
    if response.status_code == 200:
        print("Fetched successfully")
    else:
        # Error
        print(f"Response returned code {response.status_code}")
    return response


def response_is_ok(response: Response) -> bool:
    """
    Check if the HTTP response status is OK (200).
    :param response: The HTTP response
    :return: True if the HTTP response is OK, false otherwise
    """
    return response.status_code == 200


def get_response_html(response: Response) -> BeautifulSoup:
    """
    Create an HTML parser from a response.

    :param response: The HTTP response
    :return: The HTML parser
    """
    return BeautifulSoup(response.content, 'html.parser')


def get_response_json(response: Response) -> dict | None:
    """
    Create a JSON object from a response.

    :param response: The HTTP response
    :return: The JSON object, or None if the response is not JSON
    """
    try:
        return response.json()
    except json.decoder.JSONDecodeError:
        print("Response does not contain valid JSON")
        return None


def get_output_path(path_in_output: str) -> Path:
    """
    Create a path inside the output directory, ensuring parent directories
    exist.
    :param path_in_output: The path inside the output directory, including
    file extensions
    :return: The full output path
    """
    path = Path(OUTPUT_FOLDER, path_in_output)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path