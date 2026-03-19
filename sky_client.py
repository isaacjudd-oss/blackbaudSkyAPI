"""
Blackbaud SKY API client — wraps authenticated requests.
"""

import os

import requests
from dotenv import load_dotenv

from auth import get_access_token

load_dotenv()

SUBSCRIPTION_KEY = os.getenv("BLACKBAUD_SUBSCRIPTION_KEY")
BASE_URL = "https://api.sky.blackbaud.com"


def _headers():
    return {
        "Authorization": f"Bearer {get_access_token()}",
        "bb-api-subscription-key": SUBSCRIPTION_KEY,
    }


def get(endpoint, params=None):
    """Make an authenticated GET request to the SKY API."""
    response = requests.get(
        f"{BASE_URL}{endpoint}",
        headers=_headers(),
        params=params,
    )
    response.raise_for_status()
    return response.json()


# --- Convenience methods (add more as needed) ---

def get_constituents(limit=500):
    """Fetch a list of constituents."""
    return get("/constituent/v1/constituents", params={"limit": limit})


def get_gifts(limit=500):
    """Fetch a list of gifts."""
    return get("/gift/v1/gifts", params={"limit": limit})
