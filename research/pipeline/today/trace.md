# `trace.py`

**It sends small AI helpers (Haiku) to answer questions about a project's code.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded | not recorded | not recorded | in use (Frontier Loadout 1.2.0) |

## How it works

```text
project + your questions
  │
  ▼
standing crew (started if none, leaves after 15 quiet min)
  │
  ▼
script looks up the nearest places in the code
  │
  ▼
one Haiku per question, all at once
  ├─ with --sure: two Haikus, then a Sonnet settles it
  ▼
script flags line numbers that a real file does not have
  │
  ▼
short answers, each printed as it lands (nothing is changed)
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Cost, ten questions, 17,747 files (answers not marked) | US$0.23 to 0.36, a chat looking itself | US$0.023, ten tracers |
| Time, one question, 295 files (record says "with help", not clearly this script) | 31 to 34 s, looking itself | 39 to 64 s, slower |

## How it was tested

**1. Cost on a large project, 31 December 2026**
- **Tested on:** ten questions in 17,747 files
- **Against:** a new chat looking for itself, without the skills
- **Run by:** ten tracers; the chat's model is not recorded
- **Judged by:** cost in US dollars
- **Result:** US$0.023 for the tracers, US$0.23 to 0.36 for the chat
- **Falls short:** a few runs only. Answers were not marked for being right. Two of ten said they had not seen everything.
- **Verdict:** thin
- **Source:** loadout `docs/proof.md` (recorded as line 0)

**2. Speed on a small project, 31 December 2026**
- **Tested on:** one question in 295 files
- **Against:** a new chat looking for itself
- **Run by:** model not recorded
- **Judged by:** seconds taken
- **Result:** 31 to 34 s alone, 39 to 64 s with help
- **Falls short:** a few runs only. The record does not clearly say the help was this script.
- **Verdict:** thin
- **Source:** loadout `docs/proof.md` (recorded as line 0)

**3. Automatic tests, date not recorded**
- **Tested on:** a made-up three-file shop project, on Linux and Windows
- **Against:** nothing
- **Run by:** a stand-in for the models
- **Judged by:** expected words appear, such as "standing by" and "answered"
- **Result:** pass or fail of each run is not recorded
- **Falls short:** does not show that real answers are right, faster or cheaper
- **Verdict:** only shows that it runs
- **Source:** `test_tracers_and_the_standing_crew`, `test_the_helper_gives_a_chat_its_five_tools`

## Where it broke

No failure on record.

## Worth keeping

Reach for it when there is a lot to read: it was much cheaper on 17,747 files, though accuracy was not marked.
The line check is limited: it does not flag a made-up file name, or prove a real line supports the answer.

---

## The full record

- **The code:** [`trace.py`](../../../plugins/frontier-loadout/scripts/trace.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/trace.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
