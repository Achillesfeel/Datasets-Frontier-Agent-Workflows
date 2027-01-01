# `send.py`

**Asks one question about many files at once, using many AI helpers that have no tools.**

| Born | Size | Versions | Now |
|---|---|---|---|
| Not recorded (in use by 31 Dec 2026) | First size not recorded; at most not recorded | Not recorded for this script | On, in Frontier Loadout 1.2.0 |

## How it works

```text
question + files (--packets, --about or --read)
      │
      ├─ --about / --read ─► pack.py bundles the files
      ▼
skip files that already have an answer
      ▼
group files up to a size limit (own .task file = alone)
      ▼
one helper per group, many at the same time
      ▼
match answers to files by number ─► ask once more if missing
      ▼
one answer file each + count, time and cost
```

## The numbers

These measure the one-shot bare agents that `send.py` runs.
They do not measure `send.py` as a whole.

**Starting size:** a one-shot starts at about 660 tokens.

**Time for a one-shot, in seconds**

| Model | Median | 95 in 100 | 99 in 100 |
|---|---|---|---|
| Haiku or Sonnet | 6 to 15 | 11 to 28 | 17 to 45 |
| Opus | 7 to 55 | 35 to 102 | 74 to 140 |
| Fable | 24 to 205 | 112 to 430 | 193 to 480 |

**Cost by packet size**

| Packet | Haiku | Sonnet | Opus | Fable |
|---|---|---|---|---|
| Under 20 kB | $0.01 | $0.10 | $0.20 | $0.60 |
| 20 to 50 kB | $0.01 | $0.20 | $0.40 | $1.10 |
| 50 to 100 kB | $0.01 | $0.40 | $0.70 | $2.30 |

- Costs are for 99 of 100 good answers.
- They use December 2026 prices, mostly at medium effort.
- They are rounded up, and high because of older caching.

**Precise against vague questions (12 repair jobs)**

| Model | Precise | Vague | Cost per correct precise answer |
|---|---|---|---|
| Haiku 5.5 | 75% | 19% | 0.4 US cents |
| Sonnet 5.5 | 86% | 44% | 2.3 US cents |
| Opus 5.6 | 92% | 58% | 7.5 US cents |

## How it was tested

Nobody has tested whether it helps, as far as the records show.

**1. Automatic tests, date not recorded**
- **Tested on:** a made-up three-file shop project and small made-up files, on Linux and Windows
- **Against:** nothing
- **Run by:** a stand-in for the models
- **Judged by:** pass or fail: paid answers are kept, small jobs get answered, and the number of answer files matches
- **Result:** the tests are on record; their pass results for this script alone are not recorded
- **Falls short:** no real model, and no check of answer quality, speed or cost
- **Verdict:** only shows that it runs
- **Source:** the automatic tests `test_an_answer_that_was_paid_for_is_kept`, `test_one_bare_agent_for_a_small_job` and `test_send_and_doers`

**2. Code reading that found a fault, 31 Dec 2026**
- **Tested on:** the script's code
- **Against:** nothing
- **Run by:** four real chats (model not recorded)
- **Judged by:** faults found by reading
- **Result:** found that some paid answers could be lost (see below)
- **Falls short:** a code review, not a test of whether the script helps
- **Verdict:** can't tell
- **Source:** pull request #9

**3. Precise against vague questions, date not recorded**
- **Tested on:** 12 repair jobs
- **Against:** vague questions
- **Run by:** Haiku 5.5, Sonnet 5.5 and Opus 5.6, 36 runs per cell
- **Judged by:** hidden tests
- **Result:** precise questions did better on all three models (see the numbers above)
- **Falls short:** did not test `send.py` itself; only 12 jobs, and gaps between models could be chance
- **Verdict:** can't tell whether `send.py` helps
- **Source:** not recorded

## Where it broke

- 26 Dec 2026: one account's API cut 3 agents off. About 40 agents at once is one account's limit, so spread a bigger run over the accounts.
- 31 Dec 2026: in 1.1.0, if only some answers could be matched to files, the raw reply was not kept. Fixed in 1.1.1 (pull request #9).

## Worth keeping

- Keeping every paid answer, matching by file number, and one retry for missing ones (commit 34d5cb61).
- Running it again only sends files that have no answer yet.
- Reach for `--read` when every line of many files needs reading (added in 1.2.0).

---

## The full record

- **The code:** [`send.py`](../../../plugins/frontier-loadout/scripts/send.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/send.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
