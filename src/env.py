"""
Reads environment variables from a .env file.

Usage: ``from env import *``
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

CACHE_FOLDER = os.getenv('CACHE_FOLDER', '../cache')
INPUT_FOLDER = os.getenv('INPUT_FOLDER', '../input')
OUTPUT_FOLDER = os.getenv('OUTPUT_FOLDER', '../out')

def _get_timeout(default: int) -> int:
    timeout = os.getenv('TIMEOUT_SECS', default)
    if type(timeout) == str and timeout.isdigit():
        return int(timeout)
    else:
        return default


TIMEOUT_SECONDS = _get_timeout(5)