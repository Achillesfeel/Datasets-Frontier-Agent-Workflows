# `burst`

**A page of instructions: send all the commands you already know in one call.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 31 Dec 2026 | 29 lines at first, 29 at most | 4 copies | On, as of 1 Jan 2027. Also offered as a `burst` tool |

## How it works

```text
Job needs two or more commands, reads or look-ups
 │
 ▼
List all the ones already known
 │
 ├─ hard to undo ─────► run alone, read the result
 ├─ side by side ─────► batch.py
 ├─ steps in order ───► batch.py --steps (stops at a failure)
 ├─ waves ────────────► batch.py ... --then ...
 └─ GitHub reads ─────► gh.py
                          │
                          ▼
           Read the results, then decide the next step
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Time for 8 commands (machine and load not recorded) | 14 s, one by one | 0.5 s, one call |
| Round trips by a Haiku reader given the rule (job not recorded) | 9 | 2 |

## How it was tested

**1. Eight commands, date not recorded**
- **Tested on:** 8 commands; which ones is not recorded
- **Against:** running them one by one
- **Run by:** not recorded
- **Judged by:** time taken
- **Result:** 14 s down to 0.5 s; machine and load not recorded
- **Falls short:** does not show how much time a whole job saves
- **Verdict:** thin
- **Source:** the skill page itself

**2. Haiku reader, date not recorded**
- **Tested on:** a reading job; details not recorded
- **Against:** the same reader without the rule, as the page tells it
- **Run by:** Haiku
- **Judged by:** number of round trips
- **Result:** 9 down to 2
- **Falls short:** number of runs, time, cost and answer quality not recorded
- **Verdict:** thin
- **Source:** the skill page itself

**3. Is the skill picked up? 31 December 2026**
- **Tested on:** everyday requests to a new chat, 4 of them for `burst`
- **Against:** nothing for `burst`
- **Run by:** Sonnet
- **Judged by:** whether the right skill was reached for
- **Result:** `burst` was reached for once in 4, one run each
- **Falls short:** the same hand wrote the test and the skills. It does not test speed
- **Verdict:** thin
- **Source:** `docs/proof.md`

## Where it broke

- 31 Dec 2026: reached for only once in 4 requests. The record says its rule works without loading; a re-test of `burst` is not recorded.

## Worth keeping

- The rule: if you already know the commands, send them together.
- Wait only when the next step depends on reading a result.
- Run anything hard to undo on its own.

---

## The full record

### Every copy on record

| Number | First seen | Lines |
|---:|---|---:|
| 2081 | 2026-12-31 | 27 |
| 2038 | 2026-12-31 | 27 |
| 1984 | 2026-12-31 | 27 |
| 1976 | 2026-12-31 | 29 |

### Every line about it in the records: 3

- **2026-12-31** · his ruling · The loadout skills are burst, preload, payload, one-shot, tracers, escalate, pipeline and builder.
- **2027-01-01** · built · A helper started with each chat puts burst, find, ask, write and fix beside Bash, with paid ones capped at US$2 a chat.
- **2026-12-31** · found on the second read · The eight skills are burst, preload, payload, one-shot, tracers, escalate, pipeline and builder, each for its own size or moment of job.
