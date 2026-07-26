# Workflow: watch

Produce a dated markdown digest of UAE AI policy items from one RSS source.

Run: `uv run python watch.py`

## Steps

1. Read `SOURCE_URL` from `.env`.
2. `tools/fetch_source.py` — fetch the raw feed.
   - Checks status code, body length, and that the body starts with XML.
   - Any failure raises `FetchError` and stops the run. No digest is written.
3. `tools/extract_items.py` — parse into `list[PolicyItem]`.
   - Filters on `KEYWORDS`, strips HTML from summaries, validates via Pydantic.
   - Invalid entries are counted and skipped, never fatal.
   - Zero items kept is treated as a failure, not an empty result.
4. `tools/write_digest.py` — write `output/YYYY-MM-DD.md`, newest first.
5. Print counts and the output path. Exit 0 on success, 1 on failure.

## Failure notes

Real failures hit while building this. The most useful section in the file.

- **HTTP 200 does not mean success.** WAM's feed returned 200 with a 67-character body:
  *"Input parameter is incorrect."* Their RSS requires registration, and creating an account did
  not change the page. Dropped as a source. Retry at M1 with proper auth handling.
- **A large response does not mean a valid one.** Khaleej Times, Gulf News, and The National all
  returned 404s carrying 323 KB, 1 MB, and 490 KB of HTML respectively. Checking length alone
  would have passed all three.
- **`IndexError` pointed at the wrong line.** The real signal was `len(d.entries)` printing `0`
  one line earlier. The loudest error is rarely the first one.
- **Feed summaries were HTML.** Google News wraps summaries in `<a>` and `<font>` tags with
  `&nbsp;` entities, and the text is just the headline repeated. Only visible by opening the
  generated digest and reading it — no test would have caught it. Now handled in
  `extract_items.clean_summary()`.
- **The keyword filter barely filters.** 91 of 100 items pass, because the Google News query
  already narrows by topic. Kept anyway: it starts earning its place the moment a second, broader
  source is added.

## Known limits (M0 scope ceiling)

- Output is titles and links only. Google News RSS carries no real summaries, so readable content
  requires an LLM.
- Links are Google redirect URLs, not publisher URLs.
- No deduplication — every run lists the whole feed, not just what is new.
- No scheduling, no delivery, no summarisation.

All of the above are M1.
