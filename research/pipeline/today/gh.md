# `gh.py`

**Reads many things from GitHub in one go, and never changes anything there.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded | not recorded | not recorded | on (in Frontier Loadout 1.2.0, used by `burst`) |

## How it works

```text
your own GitHub sign-in (gh)
 │
 ├─ list of addresses ─► read them, up to 8 at once
 │                        │  options: every page, one part only
 │                        ▼
 │                       answers on screen, or into a file
 │                       (a failed read is marked as an error)
 │
 └─ --prs repo or owner ─► find open pull requests
                           ▼
                          get checks and "can it merge"
                           ▼
                          one table, one line each
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

Reach for it when you need many GitHub reads at once.
`--prs` shows open pull requests, their checks and merge state in one table.
A finished check can show as `running`.
This happens if it was cancelled, timed out or needs action, and none failed.
It reads check runs only, not commit statuses.
So a failing commit status does not turn the row red.
It takes only the first 100 open pull requests and first 100 checks for each.

Limit found by reading the code: `--prs` does not report failed reads.
If a repo's pull request list fails, that repo drops out of the table.
If a check read fails, it shows as `checks none`.
The run still exits 0, as if all went well.

---

## The full record

- **The code:** [`gh.py`](../../../plugins/frontier-loadout/scripts/gh.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/gh.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
