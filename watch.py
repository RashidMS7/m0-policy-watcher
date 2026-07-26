"""Run the whole watch workflow: fetch -> extract -> write.

This is the entry point. The tools stay independent and testable; this file
just sequences them and reports what happened.

Run:
    uv run python watch.py
"""

import sys
from pathlib import Path

# Let this file import from tools/ without any packaging ceremony.
sys.path.insert(0, str(Path(__file__).parent / "tools"))

from extract_items import extract          # noqa: E402
from fetch_source import FetchError, fetch, get_source_url  # noqa: E402
from write_digest import write             # noqa: E402


def main() -> int:
    """Return 0 on success, 1 on failure. Shell conventions matter for cron."""
    try:
        url = get_source_url()
        print(f"Source   : {url}")

        raw = fetch(url)
        print(f"Fetched  : {len(raw):,} characters")

        result = extract(raw)
        print(
            f"Extracted: {len(result.items)} kept "
            f"({result.total_entries} in feed, "
            f"{result.filtered_out} filtered, "
            f"{result.invalid} invalid)"
        )

        if not result.items:
            print("Nothing matched. No digest written.")
            return 1

        path = write(result.items)
        print(f"Wrote    : {path}")
        return 0

    except FetchError as e:
        # Expected failure: bad URL, timeout, server returned junk.
        print(f"FAILED   : {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
