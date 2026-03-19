"""
Blackbaud SKY API - OAuth 2.0 Authorization Flow
Run this script once to authenticate and save your access token.
"""

import json
import os
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

import requests
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("BLACKBAUD_CLIENT_ID")
CLIENT_SECRET = os.getenv("BLACKBAUD_CLIENT_SECRET")
REDIRECT_URI = os.getenv("BLACKBAUD_REDIRECT_URI")
TOKEN_FILE = "token.json"

AUTH_URL = "https://oauth2.sky.blackbaud.com/authorization"
TOKEN_URL = "https://oauth2.sky.blackbaud.com/token"


def get_authorization_url():
    params = {
        "client_id": CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
    }
    return f"{AUTH_URL}?{urllib.parse.urlencode(params)}"


def exchange_code_for_token(code):
    response = requests.post(
        TOKEN_URL,
        data={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI,
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
        },
    )
    response.raise_for_status()
    token = response.json()
    with open(TOKEN_FILE, "w") as f:
        json.dump(token, f, indent=2)
    print(f"Token saved to {TOKEN_FILE}")
    return token


def refresh_access_token():
    with open(TOKEN_FILE) as f:
        token = json.load(f)
    response = requests.post(
        TOKEN_URL,
        data={
            "grant_type": "refresh_token",
            "refresh_token": token["refresh_token"],
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
        },
    )
    response.raise_for_status()
    new_token = response.json()
    with open(TOKEN_FILE, "w") as f:
        json.dump(new_token, f, indent=2)
    return new_token


def get_access_token():
    """Return a valid access token, refreshing if needed."""
    if not os.path.exists(TOKEN_FILE):
        raise RuntimeError("Not authenticated. Run auth.py first.")
    with open(TOKEN_FILE) as f:
        token = json.load(f)
    # Try to refresh proactively (tokens expire in 60 min)
    try:
        token = refresh_access_token()
    except Exception:
        pass
    return token["access_token"]


# --- Local callback server to capture the auth code ---

class _CallbackHandler(BaseHTTPRequestHandler):
    code = None

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        if "code" in params:
            _CallbackHandler.code = params["code"][0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"<h2>Authorization successful! You can close this tab.</h2>")
        else:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"<h2>Authorization failed.</h2>")

    def log_message(self, format, *args):
        pass  # suppress server logs


if __name__ == "__main__":
    url = get_authorization_url()
    print("Opening browser for Blackbaud login...")
    print(f"If it doesn't open automatically, visit:\n  {url}\n")
    webbrowser.open(url)

    server = HTTPServer(("localhost", 8000), _CallbackHandler)
    print("Waiting for authorization (listening on http://localhost:8000)...")
    while _CallbackHandler.code is None:
        server.handle_request()

    token = exchange_code_for_token(_CallbackHandler.code)
    print("Authentication complete!")
