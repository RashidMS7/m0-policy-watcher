# CLAUDE.md — m0-policy-watcher

## What

Fetches one UAE AI policy source, extracts items into validated `PolicyItem` records, writes a
dated markdown digest. Milestone M0. See `README.md` for the full spec.

## Why

First shipped project. The point is not the digest — it is learning fetch, parse, validate, write,
and error handling, with a hard scope ceiling.

## How to work with me here

- **Explain before you generate.** When I ask for a tool, describe the approach in three or four
  lines first, then write it. I need the mental model, not just the file.
- **One tool at a time.** Do not write all three tools in one turn. I run each before the next
  gets written.
- **No LLM calls in this project.** If a solution needs a model, the scope is wrong.
- **No new dependencies without saying why.** Prefer the standard library plus `requests`,
  `pydantic`, and a parser.
- **Keep tools single-purpose.** One file, one job. A tool that fetches *and* parses gets split.
- **Every function that crosses a boundary takes or returns `PolicyItem`.** No loose dicts.
- **Handle failure explicitly.** Timeouts, non-200 responses, and unparseable content each need a
  named path. Silent `except: pass` is never acceptable.
- **Don't add features from the out-of-scope list in the README**, even if they'd be easy. Say
  "that's M1" and move on.

## Scope ceiling

One source. One tool per job. No database, no summarisation, no UI, no scheduler, no dedupe, no
LLM. Additions belong to M1.

## Secrets

`.env` only, gitignored from the first commit. Never print an API key, never write one into a
tracked file.
