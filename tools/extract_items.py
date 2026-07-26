"""Turn raw feed XML into validated PolicyItem records.

One job: text in, list[PolicyItem] out. This file does not fetch anything and
does not write anything.

Run directly to test:
    uv run python tools/extract_items.py
"""

import html
import re
from datetime import date, datetime
from typing import Optional

import feedparser
from pydantic import BaseModel, HttpUrl, ValidationError

# Tune this list by watching what actually gets through.
# Too much noise -> make terms more specific. Missing real items -> add terms.
KEYWORDS = [
    "artificial intelligence",
    "agentic",
    "machine learning",
    "regulation 10",
    "pdpl",
    "data protection",
    "digital government",
    "ai ",  # trailing space avoids matching "said", "maintain", "campaign"
    " ai",
]


class PolicyItem(BaseModel):
    """One item from the feed. The contract every tool agrees on."""

    title: str
    url: HttpUrl
    published: Optional[date]
    source: str
    summary: Optional[str]


class ExtractResult(BaseModel):
    """What extraction produced, including what it threw away and why."""

    items: list[PolicyItem]
    total_entries: int
    filtered_out: int
    invalid: int


def matches_keywords(text: str) -> bool:
    """True if any keyword appears in the text (case-insensitive)."""
    lowered = text.lower()
    return any(keyword in lowered for keyword in KEYWORDS)


TAG_PATTERN = re.compile(r"<[^>]+>")


def clean_summary(raw: str, title: str) -> Optional[str]:
    """Strip HTML from a summary, or return None if it adds nothing.

    Google News puts <a> and <font> markup in the summary, and the text is
    usually just the headline again. Both were only visible by reading the
    generated digest — neither would fail a test.
    """
    if not raw:
        return None

    text = TAG_PATTERN.sub(" ", raw)       # drop tags
    text = html.unescape(text)             # &nbsp; -> space, &amp; -> &
    text = " ".join(text.split())          # collapse whitespace

    if not text:
        return None

    # If it's essentially the title repeated, it's noise.
    if text.lower().startswith(title.lower()[:40]):
        return None

    return text


def to_date(entry) -> Optional[date]:
    """feedparser gives a time tuple; convert it, or None if absent/broken."""
    parsed = getattr(entry, "published_parsed", None)
    if not parsed:
        return None
    try:
        return datetime(*parsed[:6]).date()
    except (TypeError, ValueError):
        return None


def extract(raw_xml: str) -> ExtractResult:
    """Parse raw feed XML into validated, filtered PolicyItem records."""
    feed = feedparser.parse(raw_xml)

    items: list[PolicyItem] = []
    filtered_out = 0
    invalid = 0

    for entry in feed.entries:
        title = getattr(entry, "title", "")
        summary = getattr(entry, "summary", "")

        if not matches_keywords(f"{title} {summary}"):
            filtered_out += 1
            continue

        try:
            items.append(
                PolicyItem(
                    title=title,
                    url=getattr(entry, "link", ""),
                    published=to_date(entry),
                    # Google News nests the publisher under source.title
                    source=getattr(getattr(entry, "source", None), "title", "Unknown"),
                    summary=clean_summary(summary, title),
                )
            )
        except ValidationError:
            # One bad entry must not kill the run. Count it and continue.
            invalid += 1

    return ExtractResult(
        items=items,
        total_entries=len(feed.entries),
        filtered_out=filtered_out,
        invalid=invalid,
    )


if __name__ == "__main__":
    from fetch_source import fetch, get_source_url

    raw = fetch(get_source_url())
    result = extract(raw)

    print(f"total entries in feed : {result.total_entries}")
    print(f"filtered out (no match): {result.filtered_out}")
    print(f"failed validation      : {result.invalid}")
    print(f"kept                   : {len(result.items)}")
    print()

    for item in result.items[:5]:
        print(f"  {item.published}  {item.source}")
        print(f"  {item.title}")
        print()
