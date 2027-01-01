# `around.py`

**It gathers the code and history around a job before the work starts.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 24 Dec 2026 | 489 lines at first, 922 at most | 5 | `pack.py` does its job today |

## How it works

```text
Brief that names some code
  │
  ▼
packet.py --for ──► around.py (searches by name)
                      ├ who uses it, what it calls
                      ├ copies, tests, docs
                      ├ recent history, files changed with it
                      └ how changes are written up
                      │
                      ▼
          Context fetched once, before work starts
```

Added 28 Dec: `--missing-from` checks an earlier answer before widening the context.

It finds things by name. This shows where to look, but does not prove what calls what.

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

- 28 Dec 2026: pull request #22 fixed packet checks on which files get replaced and which answers are trusted. Which faults came from `around.py` is not recorded.
- 31 Dec 2026: lines starting like "imports" or "user" were wrongly skipped as imports. Fixed in the combined copy, but not in the standalone copy.

## Worth keeping

- One fetch up front of users, calls, copies, tests, docs and history.
- The first version (24 Dec) had all the core context in 489 lines, before the weight of checking was added.
- The 28 Dec version (836 lines) was judged bloat. It added checks on answers and receipts for `--missing-from`, but no new surrounding context.
- Reach for it when a job names code and will need its surroundings. Whether this saves time or improves work is not recorded.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-24 | born | 489 | One prefetch of users, calls, copies, tests, docs, history and co-changed files |
| 2026-12-28 | bloat | 836 | Answer and receipt verification added for --missing-from; no new surrounding context |
| 2026-12-31 | better | 922 | 11:07 one-repo: added --depth hops and exact line ranges |
| 2026-12-31 | better | 922 | 12:32 one-repo: lines like 'imports...' or 'user...' no longer skipped as imports |
| 2026-12-31 | same | 836 | 15:11 standalone prefetch copy: receipt wording; lacks depth, exact ranges, regex fix |

### Every version on record: 5

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 3033 | 2026-12-24 | 489 | `git show e721caf013:skills/datasets-frontier-prefetch/scripts/around.py` |
| 2907 | 2026-12-28 | 836 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/around.py` |
| 2247 | 2026-12-31 | 922 | `git show 8e03727315:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/around.py` |
| 2416 | 2026-12-31 | 922 | `git show d951ec6451:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/around.py` |
| 2735 | 2026-12-31 | 836 | `git show 9ac47751ac:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/around.py` |
