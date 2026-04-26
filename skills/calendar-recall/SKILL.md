---
name: calendar-recall
description: "Brain-first historical calendar lookup. ALWAYS use this before any live API for any event not in the future or the last 48 hours."
triggers:
  - "find my trip"
  - "when did I go to X"
  - "historical calendar lookup"
  - "search past events"
lane:
  domain: calendar
  scope: "older than 48h"
  source: "local brain repo"
script: scripts/calendar_recall.py
---

# calendar-recall

## What this skill does

Searches the local brain knowledge base for historical calendar events. Given a keyword or a specific date, it reads markdown files from `BRAIN_ROOT/calendar/YYYY-MM-DD.md` and returns matching events without making any network requests.

**Hard rule: Live calendar APIs are ONLY for events in the FUTURE or the LAST 48 HOURS. Everything historical goes through the local knowledge base first.**

The agent MUST run `scripts/calendar_recall.py` rather than answering from latent memory. The script is the single source of truth for what actually happened.

## When to use it

Use this skill whenever the user asks about a past event, trip, meeting, or calendar item that occurred more than 48 hours ago:

- "When did I go to Singapore?"
- "Find my trip to Tokyo"
- "When was that investor lunch?"
- "What did I have on May 7th 2016?"
- "Search my calendar for flights"

The trigger is: **historical** + **calendar** + **older than 48h**.

## When NOT to use it

Do NOT use this skill for:

- Future events (use live calendar API)
- Events in the last 48 hours (use live calendar API — the brain may not be up to date)
- Non-calendar queries (contacts, documents, code)
- When the user explicitly asks for live/real-time calendar data

Check the Lane Discipline table in `AGENTS.md`: if a sibling skill in the `calendar` domain covers the request with a tighter scope, defer to that skill instead.

## How to invoke the script

```bash
# Search by keyword (human-readable output)
python scripts/calendar_recall.py search Singapore

# Search by keyword (JSON output)
python scripts/calendar_recall.py search Singapore --json

# List all events on a specific date
python scripts/calendar_recall.py list 2016-05-07

# Override brain root
python scripts/calendar_recall.py --brain-root /path/to/brain search Singapore
```

## Brain repo layout

```
BRAIN_ROOT/
  calendar/
    2016-05-07.md
    2016-05-08.md
    ...
```

Each file is a markdown document with bullet-list events:

```markdown
# 2016-05-07
- Flight to Singapore, Mandarin Oriental check-in
- 14:00 Investor brunch at Marina Bay Sands
```

## Output contract

- Exit 0 on success, non-zero on error.
- `--json` outputs a JSON array to stdout:
  ```json
  [{"date": "2016-05-07", "events": [{"time": null, "summary": "Flight to Singapore..."}]}]
  ```
- Human-readable output is formatted as dated blocks to stdout.
- Errors go to stderr.

## References

- Resolver entry: `AGENTS.md` (skillify:resolver section)
- Lane discipline: `AGENTS.md` (skillify:lanes section)
- Filing rules: `docs/FILING_RULES.md`
