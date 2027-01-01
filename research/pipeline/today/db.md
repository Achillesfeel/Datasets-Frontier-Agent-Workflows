# `db.py`

**It searches what has been measured and learnt, and lists your own past runs.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded | first: not recorded. About 50 lines in the copy read. Most: not recorded | not recorded | on, in Frontier Loadout 1.2.0 |

## How it works

```text
your words, or --runs, --sql, --tables
              │
              ▼
open frontier.db (read only)
              ├─ add your own runs file, if you have one (read only)
              ▼
words given? ── yes ─► search all ─► up to 12 matches
              │
              no
              ▼
--sql your query │ --runs last 20 runs │ else list of tables
              ▼
printed text
```

## The numbers

No measurement on record.

## How it was tested

**1. Search and count, date not recorded**
- **Tested on:** a made-up three-file shop project and the database, on Linux and Windows
- **Against:** set answers: "warm" shows up in a search, and the results count is 1158
- **Run by:** automatic test, with a stand-in for the models
- **Judged by:** whether the expected text appears
- **Result:** the pass or fail result for `db.py` is not recorded
- **Falls short:** does not show that search finds the best answer, or helps anyone
- **Verdict:** only shows that it runs
- **Source:** `test_files_and_db`

**2. Listing past runs, date not recorded**
- **Tested on:** a loop run on the same made-up shop, on Linux and Windows
- **Against:** set answer: the run list says "passed"
- **Run by:** automatic test, with a stand-in for the models
- **Judged by:** whether "passed" appears
- **Result:** the pass or fail result for `db.py` is not recorded
- **Falls short:** does not check the time or money shown, or real model runs
- **Verdict:** only shows that it runs
- **Source:** `test_the_loop_goes_round_until_it_is_right`

## Where it broke

No failure on record.

## Worth keeping

Use it when you have a question about a number: search by words first.
Use `--runs` to see the time, money and ending of your last runs.
Version 1.3.0 (pull request #13, 2027-01-01) adds `--use DAYS`, to count how often chats use the loadout.

---

## The full record

- **The code:** [`db.py`](../../../plugins/frontier-loadout/scripts/db.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/db.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
