# `check_pages.py`

**It checks that files named on a page exist, and that its quotes match their sources.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 31 December 2026 | 679 lines | 1 | not recorded |

## How it works

```text
page(s) + where to look (folders, file lists, sources)
  │
  ├─► named files ─► does each one exist?
  │
  └─► quoted words ─► are they in the source named?
  │
  ▼
result (it only reads, and starts nothing)
  ├─ 0: all tested items found
  ├─ 1: one or more not found
  └─ 2: cannot decide (e.g. a file it cannot read)
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

Reach for it to check a finished page's file names and quotes.
It does not show that the rest of the page is true.
How well it works is not recorded.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 679 | First and only version: path and quote checks, reusing count.py and packet.py. |

### Every version on record: 1

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2339 | 2026-12-31 | 679 | `git show 291d4f97bf:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/check_pages.py` |

### What the old guides said about it: 6 lines

Commands here are the old ones, kept to read.

- **procedure:** Before handing over a page: `python -I -B .../check_pages.py "docs/plan.md" --root "." --source NOTES="WORK/notes.md" --trace`. Checks named paths exist and quoted phrases are in sources; e.g. `"ship on Friday" (NOTES:12)` must be on line 12 (check-pages.md, number 2334)
- **rule:** Read only, no model or network, prints line numbers not quotes (safe to share) but does print file and key names. Exit 0 all found, 1 missing, 2 unreadable or secret-looking input (check-pages.md, number 2334)
- **procedure:** Paths = code-marked text with slash, extension or leading dot (fences skipped). `--root FOLDER` (default page folder), `--list FILE` (e.g. `git ls-files`, UTF-8, case-insensitive), `--index FOLDER INDEX` (from `count.py build`; rebuild after adding files), `--skip REGEX`; repeatable, any match passes; deeper-only is a note; `:80` suffix ignored; secret names, globs and other-computer paths untested (check-pages.md, number 2334)
- **procedure:** Enable with --source, --quotes-from, --every-quote or --check quotes/both. Cite in the same paragraph/item/row: (KEY:12), (KEY:12-14), (KEY), [KEY, OTHER], path, or Markdown link; none means --quotes-from. `--near 1` allows adjacent lines (check-pages.md, number 2334)
- **rule:** Exact words; spacing, wraps, curly/escaped quotes and bold ignored; case matters unless --ignore-case; `...` checked piecewise. Citation right after a quote is its only source. Page is not its own source unless given. Uncited quotes pass unless --every-quote; under 4 characters untested (--min-quote N) (check-pages.md, number 2334)
- **rule:** Does not judge truth or attribution, unquoted claims, indented block quotes, web links, paths outside code marks, [bracket] edits or unclosed quotes, piece order. Windows paths unfound on Linux/macOS (--skip). Follows links outside root unless secret-named. Accents/curly marks fail across encodings. Fixes nothing (check-pages.md, number 2334)
