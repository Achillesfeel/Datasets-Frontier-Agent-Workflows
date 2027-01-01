# `gh_batch.py`

**It reads many things from GitHub at once, using the existing `gh` login. It only reads.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 21 November 2026 (came from `worker.py`) | 78 lines at first, 81 at most | 2 | `gh.py` does its job today |

## How it works

```text
list of GitHub paths (typed in, or from a file)
   │
   ▼
check each path ──► bad path: stop with an error
   │
   ▼
run `gh api` GET, 8 at once (can set 1 to 16)
   ├─ optional: filter each answer (--jq)
   ├─ optional, only together with --jq: keep the first line
   │  of each filtered text result (--first-line, version 2)
   └─ each read gives up after 90 seconds
   │
   ▼
one JSON list: path, ok, exit code, data or error
   └─ exits with 1 if any read failed
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| 30 look-ups, one at a time against 8 together, 2 rounds | 15.9 s | 2.7 to 2.8 s |
| 10 look-ups, the same way | 5.2 s | 1.4 s |
| One question that asks GitHub for 10 things | 5.7 s for 10 in a row | 0.9 s |

## How it was tested

**1. Together against one at a time, 21 November 2026**
- **Tested on:** 10 and 30 read-only GitHub look-ups
- **Against:** the same look-ups one after another
- **Run by:** a script, no model
- **Judged by:** seconds until every answer was back
- **Result:** 30 look-ups took 2.7 to 2.8 s, not 15.9 s. 10 took 1.4 s, not 5.2 s
- **Falls short:** it was timed on `gh-batch.ps1`, the PowerShell version from the same day. This Python one was not timed by itself. One PC, two rounds
- **Verdict:** thin
- **Source:** the Claude Boost hand-over, 21 November 2026, number 4694

## Where it broke

No failure on record.

## Worth keeping

Running several reads side by side, with a separate result for each one.
Reach for it when you need many GitHub reads in one go.
The speed gain has not been measured on record.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|

### Every version on record: 2

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 4670 | 2026-11-21 | 79 | private original |
| 1871 | 2026-11-24 | 82 | private original |

### What the old guides said about it: 7 lines

Commands here are the old ones, kept to read.

- **rule:** Request GET explicitly, validate every endpoint before dispatch, preserve single endpoints, query strings and JSON types, and keep partial results with a failing process exit. (Boost-local-review.md, number 4678)
- **number:** Eight immutable GitHub commit lookups: sequential 3,958, 3,748 and 3,914 ms; eight-way 669, 606 and 615 ms; median 3.914 s against 0.615 s (6.4×); all 48 returned IDs matched in order. (Boost-local-review.md, number 4678)
- **number:** A mixed batch (one missing and one valid commit) gave two ordered results and exit 1; the offline suite's seven tests passed. (Boost-local-review.md, number 4678)
- **branch:** batch-reads 1.0.3 (both plugin manifests 1.0.3) vs 1.0.2: description says when not to use, version line, `${CLAUDE_SKILL_DIR}` examples with Codex equivalent, read-only Git flags; usage unchanged; not for local shell batching (batch-local-work) (SKILL.md, number 1859)
- **procedure:** `python -I -B "${CLAUDE_SKILL_DIR}/scripts/gh_batch.py" --jq .commit.message --first-line "repos/OWNER/REPO/commits/REF1" "repos/OWNER/REPO/commits/REF2"` (or `--jq .sha`); endpoints as args or UTF-8 `--list-file`, quoted PowerShell array `@paths` (SKILL.md, number 1859)
- **rule:** Single-quote complex jq in PowerShell (keeps double quotes); in Codex write `installedPath` instead of `${CLAUDE_SKILL_DIR}` (PowerShell reads it as empty); only endpoints the task needs, existing permissions (SKILL.md, number 1859)
- **rule:** Up to eight concurrent GETs via GitHub CLI; `--jobs 1` for sequential comparison, lower when service asks; query strings in endpoint; `--jq` returns text, else JSON type kept; input order; nonzero exit = any failure, inspect each; refuses empty batch, writes, CLI option as path, full URL (SKILL.md, number 1859)
