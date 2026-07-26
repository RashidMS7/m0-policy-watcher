# M0 — UAE AI Policy Watcher

**Milestone:** M0 — WAT skeleton, one tool, one workflow, Pydantic output, deployed.

## What it does

Fetches one UAE AI policy/regulatory source, extracts each item into a validated record, and
writes a dated markdown digest.

That's it. One source. One tool. One workflow. Resist every urge to add a second thing.

## Why this project

- **Useful to you.** You need to track the mandate anyway.
- **Feeds the posting engine.** Every digest is raw material for a mandate-explainer post.
- **Real data, real failures.** Live pages change shape, time out, and return junk. That's the
  point — you learn error handling because the internet forces you to.
- **Grows into M1–M4.** More sources and deduping is M1. A searchable corpus of the regulations
  is M2. An agent that goes and researches what changed is M3. Measuring whether extraction is
  actually correct is M4.

## Scope ceiling

In scope for M0: one source, one tool, one workflow, Pydantic validation, markdown output,
deployed or scheduled, README, public repo.

Out of scope for M0 — write these down and do not build them: multiple sources, a database,
summarisation, a web UI, a scheduler, notifications, dedupe, an LLM call of any kind.

No LLM in M0 is deliberate. Fetch, parse, validate, write. Learn the plumbing before adding a
model, because when a model is in the loop every bug looks like a model problem.

## Structure (WAT)

```
m0-policy-watcher/
├── CLAUDE.md            project instructions
├── README.md            this file
├── .env                 secrets — never committed
├── .env.example         committed template
├── .gitignore
├── requirements.txt
├── tools/               single-purpose Python. One job each.
│   ├── fetch_source.py     fetch raw content from one URL
│   ├── extract_items.py    raw content -> list[PolicyItem]
│   └── write_digest.py     list[PolicyItem] -> dated markdown file
├── workflows/
│   └── watch.md         the plain-language procedure tying the tools together
└── output/              generated digests. Gitignored except .gitkeep
```

## The contract

Everything hinges on this model. Define it first, in `tools/extract_items.py`:

```python
class PolicyItem(BaseModel):
    title: str
    url: HttpUrl
    published: date | None
    source: str
    summary: str | None
```

Every tool either returns `PolicyItem` objects or takes them. If a tool takes a dict or returns a
string blob, the design is wrong.

## Build order

1. `.gitignore` and `.env.example` first. Before any code. `git init`, first commit.
2. `tools/fetch_source.py` — fetch one URL, return text. Handle timeout and non-200 explicitly.
   Run it. See real output.
3. Define `PolicyItem`. Run a script that constructs one by hand and prints it. Break it on
   purpose — pass a bad URL, watch Pydantic reject it. That error is the whole lesson.
4. `tools/extract_items.py` — parse the fetched content into `list[PolicyItem]`. Expect this to
   be the ugly part. Real pages are messy.
5. `tools/write_digest.py` — write `output/YYYY-MM-DD.md`.
6. `workflows/watch.md` — the procedure in plain language, referencing each tool by filename.
7. Run end to end. Fix what breaks.
8. Public GitHub repo, real README with a screenshot of the output.
9. **Comprehension gate:** delete a line in `extract_items.py`, run it, read the traceback, fix it
   without AI help. Then do it again somewhere else.
10. Log it in `../../LOG.md`. Draft the post.

## Source: Google News RSS

**Feed:**

```
https://news.google.com/rss/search?q=UAE+artificial+intelligence+regulation&hl=en&gl=AE&ceid=AE:en
```

Verified 2026-07-26: HTTP 200, ~147,000 characters, valid `<?xml ... <rss version="2.0">`.

Goes in `.env` as `SOURCE_URL`. It's not a secret, but keeping it in config means changing the
topic never requires touching code.

`uv add feedparser`

### Why this one

A documented, stable endpoint where the search query lives in the URL, so the topic is
configurable. It's an aggregator rather than a primary government source — acceptable for M0,
whose subject is fetch/validate/write and error handling. Swapping in a primary feed later is a
one-line change and makes a good M1 task.

### Filtering still matters

Google News queries are loose and will return marketing pieces, listicles, and unrelated regional
news. Keep a keyword check in `extract_items.py`, matched case-insensitively against title and
summary:

`artificial intelligence`, `agentic`, `AI`, `Regulation 10`, `PDPL`, `data protection`,
`digital government`, `machine learning`

Keep the list at the top of the file. Tuning it — watching real false positives and false
negatives appear and fixing them — is the most useful part of M0, and it's the same instinct M4
formalises as evals.

### Checked and rejected

| Source | Result |
|---|---|
| WAM (`wam.ae/en/feed/rss`) | Returns HTTP 200 with a 67-char body: *"Input parameter is incorrect."* Their RSS page states registration is required; an account was created and the page did not change. Auth is out of scope for M0. **Revisit at M1** — it's the best primary source. |
| Dubai Media Office (`mediaoffice.ae`) | No RSS, returns 404. HTML only. Best Dubai-specific source; M1 candidate. |
| `u.ae` | No feed found. |
| DIFC | No feed at the usual paths. |
| Khaleej Times / Gulf News / The National | All 404 at `/rss`. Note: returned 323 KB, 1 MB, and 490 KB of HTML respectively — a large response is not a valid one. |

### Two lessons from picking this source

1. **HTTP 200 does not mean success.** WAM returned 200 with an error string in the body.
2. **A large response does not mean a valid one.** Three 404s returned hundreds of kilobytes of
   HTML error pages.

Check the status code, the length, *and* the first characters of the body. `fetch_source.py`
should do all three.

### Verify the feed parses

```bash
uv run python -c "import feedparser; d = feedparser.parse('https://news.google.com/rss/search?q=UAE+artificial+intelligence+regulation&hl=en&gl=AE&ceid=AE:en'); print(len(d.entries)); print(d.entries[0].title)"
```

An item count and a headline means you're clear to build.

## Done when

- [ ] Runs end to end and writes a real digest
- [ ] Handles a dead URL and a timeout without crashing
- [ ] Every tool takes or returns `PolicyItem`
- [ ] `.env` gitignored from the first commit
- [ ] Own public GitHub repo with a real README
- [ ] Comprehension gate passed twice
- [ ] Logged in `LOG.md`
- [ ] Posted
