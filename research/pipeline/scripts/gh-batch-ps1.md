# `gh-batch.ps1`

**Runs many read-only GitHub lookups at once, instead of one by one.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 21 Nov 2026 (first on record) | not recorded | not recorded | built and tested, not installed (as of 21 Nov 2026) |

## How it works

```text
list of GitHub lookups (gh api)
        │
        ▼
write flag? ── yes ──► refused
        │ no
        ▼
run 8 at a time (can be set from 1 to 16)
        ├─ a lookup fails ──► reported, the rest carry on
        ▼
one JSON list of answers, in the order asked
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| 10 lookups, 21 Nov, run from Claude's shell, PC load not recorded | 5.2 s one by one | 1.4 s (3.6× faster) |
| 30 lookups, two rounds, same conditions | 15.9 s one by one | 2.7 to 2.8 s (5.7 to 5.8× faster) |

## How it was tested

**1. Speed of the helper, 21 Nov 2026**
- **Tested on:** 10 and 30 GitHub lookups
- **Against:** the same number of lookups one by one
- **Run by:** test scripts from Claude's shell; model not recorded
- **Judged by:** time taken in seconds
- **Result:** 3.6× faster for 10; 5.7 to 5.8× faster for 30 (two rounds). PC load not recorded.
- **Falls short:** not run inside Codex. No saving measured in real work. "About 11 minutes a day" is an estimate.
- **Verdict:** thin
- **Source:** `gh-batch-test.ps1`, `gh-batch-scale.ps1`; `HANDOVER-2026-11-21.md` (record 4694)

**2. Four ways of asking GitHub, 21 Nov 2026**
- **Tested on:** 10 lookups, plus start-up time and one call
- **Against:** one by one, side by side, and one combined query (GraphQL)
- **Run by:** a test script; model not recorded
- **Judged by:** middle value of 3 runs, in thousandths of a second (ms)
- **Result:** one by one 5,676 ms; side by side 745 ms; combined query 941 ms. Start-up 63 ms; one call 566 ms. PC load not recorded.
- **Falls short:** tests the method, and the record does not say it used the helper itself.
- **Verdict:** thin
- **Source:** `gh-bench.ps1`; `HANDOVER-2026-11-21.md`

**3. Right answers and safety, 21 Nov 2026**
- **Tested on:** lookups on the owner's own GitHub projects, one bad path, one write request
- **Against:** the same calls made one by one
- **Run by:** a test script from Claude's shell
- **Judged by:** same answers and order, failure reported, write refused
- **Result:** all three passed
- **Falls short:** shows it behaves correctly, not that it saves time in real work. Not run inside Codex.
- **Verdict:** only shows that it runs
- **Source:** `gh-batch-test.ps1`; `HANDOVER-2026-11-21.md`

**4. Was there a need? Codex logs, 21 Nov 2026**
- **Tested on:** 2,285 Codex shell commands from that day (25.5 minutes)
- **Against:** nothing
- **Run by:** log-reading scripts
- **Judged by:** command counts and time
- **Result:** 736 `gh api` lookups took 13.8 minutes (55%). Only 9 of 785 `gh` calls were exact repeats.
- **Falls short:** one day only. Measures the problem, not the helper.
- **Verdict:** can't tell (whether the helper helps)
- **Source:** `exec-breakdown.py`, `gh-repeats.py`; `HANDOVER-2026-11-21.md`

## Where it broke

No failure on record.

## Worth keeping

Running read-only lookups side by side did the work.
Reach for it when many separate GitHub lookups are needed.
Before relying on it in Codex, test it there.

---

## The full record

Its code is not in the records. Its hand-over page is number 4694.

### Every line about it in the records: 3

- **2026-11-21** · built · The read-only `gh-batch.ps1` helper was built and tested but not installed.
- **2026-11-21** · built · `gh-batch.ps1` runs read-only lookups 8 at a time, returns one ordered JSON array and refuses write flags.
- **2026-11-21** · found on the second read · `gh-batch.ps1` had only been run from Claude's shell, not inside Codex's elevated sandbox.
