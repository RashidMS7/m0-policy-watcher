"""Write validated PolicyItem records to a dated markdown digest.

One job: items in, file on disk, path returned. This file does not fetch and
does not parse.

Run directly to test:
    uv run python tools/write_digest.py
"""

from datetime import date
from pathlib import Path

from extract_items import PolicyItem

OUTPUT_DIR = Path(__file__).parent.parent / "output"


def render(items: list[PolicyItem], run_date: date) -> str:
    """Build the markdown text. Pure function — no file I/O, easy to eyeball."""
    lines = [
        f"# UAE AI policy digest — {run_date.isoformat()}",
        "",
        f"{len(items)} items.",
        "",
    ]

    # Newest first. Items with no date sort to the bottom.
    ordered = sorted(
        items,
        key=lambda i: (i.published is not None, i.published or date.min),
        reverse=True,
    )

    for item in ordered:
        published = item.published.isoformat() if item.published else "no date"
        lines.append(f"## {item.title}")
        lines.append("")
        lines.append(f"*{item.source} · {published}*")
        lines.append("")
        if item.summary:
            lines.append(f"{item.summary}")
            lines.append("")
        lines.append(f"[Read]({item.url})")
        lines.append("")
        lines.append("---")
        lines.append("")

    return "\n".join(lines)


def write(items: list[PolicyItem], run_date: date | None = None) -> Path:
    """Write the digest to output/YYYY-MM-DD.md and return the path."""
    run_date = run_date or date.today()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / f"{run_date.isoformat()}.md"
    path.write_text(render(items, run_date), encoding="utf-8")

    return path


if __name__ == "__main__":
    from extract_items import extract
    from fetch_source import fetch, get_source_url

    result = extract(fetch(get_source_url()))
    output_path = write(result.items)

    print(f"Wrote {len(result.items)} items to {output_path}")
