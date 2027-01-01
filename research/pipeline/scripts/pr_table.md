# `pr_table.py`

**Lists every open pull request for chosen owners or repositories in one table, read live from GitHub.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-31 | 279 lines at first, and at most | 1 | Its job today is done by `gh.py --prs` |

## How it works

```text
owner or repo names
        │
        ▼
find open pull requests ◄─► prefetch.py (read only) ◄─► GitHub
        │                        batches of 100
        ▼
checks ─► red │ pending │ none │ green
merge state ─► asked again if GitHub says "unknown"
        │
        ├─► table: repo, number, draft, state, head, checks, title
        ├─► new .tsv file (if asked)
        └─ exit 0 = listed │ exit 2 = cannot decide
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

- One command gives the whole table. Use it to see all open pull requests at once, through `gh.py --prs`.
- It only reads. If a reply it needs is missing or incomplete, it says it cannot decide.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 279 | Only version: batched live reads, owner search, checks, merge state, cache, TSV. |

### Every version on record: 1

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2342 | 2026-12-31 | 279 | `git show 291d4f97bf:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/pr_table.py` |

### What the old guides said about it: 11 lines

Commands here are the old ones, kept to read.

- **procedure:** `python -I -B "${CLAUDE_SKILL_DIR}/scripts/pr_table.py" OWNER/REPO1 OWNER/REPO2 --out WORK/pulls.tsv` lists open PRs across repos, read live through prefetch.py in batches; substitute the full skill path by hand (`python3` on Linux/macOS) (pr-table.md, number 2338)
- **rule:** No model calls or agents, GET only, existing `gh` login; name private repos only when the task covers them (bare `OWNER` lists all visible, private included) (pr-table.md, number 2338)
- **number:** About three API requests per pull request plus one per name (pr-table.md, number 2338)
- **procedure:** Targets: `OWNER/REPO` (many allowed), `OWNER` (all, via search; stops if incomplete, so name repos), `OWNER --repo NAME NAME`; `--out FILE.tsv` writes a new file in an existing folder, never overwrites (pr-table.md, number 2338)
- **rule:** `--deadline` default 110 s per reader run; a table usually takes three or more runs, so big lists can outlast a 120 s shell tool (pr-table.md, number 2338)
- **rule:** Merge state is GitHub's: `clean` mergeable, `dirty` conflicts, `behind`, `blocked` by rule, `unstable` a check didn't pass, `unknown` still unresolved after four reads (pr-table.md, number 2338)
- **rule:** Checks cover check runs and statuses on head: `red` failed/cancelled, `pending`, `none`, `green` otherwise; green doesn't mean all required checks started, so read merge state; full head SHA printed to confirm branch unmoved (pr-table.md, number 2338)
- **rule:** Exit 0 table complete (red is a row, not an exit code); 2 undecided, reason on stderr, no table (pr-table.md, number 2338)
- **procedure:** `--cache DIR` saves good replies and never re-asks; failed reads unsaved, so rerunning after a rate limit asks only for missing ones; last lines give cached count and oldest read (pr-table.md, number 2338)
- **rule:** Cache doesn't follow GitHub: new folder or no option before merging; separate folder per host and login (not recorded); keep outside the repo (may hold private data) (pr-table.md, number 2338)
- **rule:** Does not merge, close, comment, change, name conflicted files, show reviews or list merged PRs; titles unmasked, control characters become spaces (pr-table.md, number 2338)
