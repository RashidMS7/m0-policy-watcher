"""Fetch raw feed content from one URL.

One job: given a URL, return its text, or raise a clear error explaining why not.
Parsing belongs to extract_items.py. This file does not know what RSS is.

Run directly to test:
    uv run python tools/fetch_source.py
"""

import os

import requests
from dotenv import load_dotenv

load_dotenv()

# Some servers reject requests that don't look like a browser.
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}

TIMEOUT_SECONDS = 10
MIN_PLAUSIBLE_LENGTH = 500
XML_PREFIXES = ("<?xml", "<rss", "<feed")


class FetchError(Exception):
    """Raised when the response can't be trusted as feed content."""


def fetch(url: str) -> str:
    """Return the body of `url` as text, or raise FetchError.

    Three checks, each one learned from a real failure:
      1. status code  — WAM returned 200 with an error string in the body
      2. body length  — that error string was 67 characters
      3. first chars  — three news sites returned 300KB-1MB of HTML 404 pages
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT_SECONDS)
    except requests.Timeout as e:
        raise FetchError(f"Timed out after {TIMEOUT_SECONDS}s: {url}") from e
    except requests.RequestException as e:
        raise FetchError(f"Request failed: {type(e).__name__}: {e}") from e

    if not response.ok:
        raise FetchError(f"HTTP {response.status_code} from {url}")

    body = response.text

    if len(body) < MIN_PLAUSIBLE_LENGTH:
        raise FetchError(
            f"Body too short to be a feed ({len(body)} chars). "
            f"Server said: {body[:200]!r}"
        )

    if not body.lstrip().startswith(XML_PREFIXES):
        raise FetchError(
            f"Body is not XML. Starts with: {body.lstrip()[:120]!r}"
        )

    return body


def get_source_url() -> str:
    """Read SOURCE_URL from .env, or fail with a useful message."""
    url = os.getenv("SOURCE_URL")
    if not url:
        raise FetchError(
            "SOURCE_URL is not set. Run: cp .env.example .env"
        )
    return url


if __name__ == "__main__":
    source = get_source_url()
    print(f"Fetching: {source}\n")
    content = fetch(source)
    print(f"OK — {len(content):,} characters")
    print(f"Starts with: {content[:80]}")
