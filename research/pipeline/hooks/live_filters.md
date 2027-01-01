# `live_filters.py`

**A live test of which commands start the bus gate's Claude Code "if" filters. It is not a hook.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 13 Dec 2026 | 78 lines | 1 (number 3710) | Run by hand after a Claude Code update. Not part of `check.py` |

## How it works

```text
Claude Code has been updated
  │
  ▼
Run by hand: live_filters.py  (on Haiku, about 1 cent)
  │
  ▼
Try the written cases against the "if" filters
  │
  ▼
Did each filter start, or not, as written?
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Cases behaving as written (Claude Code 2.1.346) | not recorded | 12 of 12 |
| Gate's cost, as a share of Bash calls (12,745 commands, 5 days, 3 logins) | stated as 7% | corrected to 18.5% (earlier filters: 13.1%) |

The second row is a corrected figure. It is not a gain in speed or cost.

## How it was tested

**1. Live filter test, 13 Dec 2026**
- **Tested on:** 12 cases, Claude Code 2.1.346
- **Against:** how each case was written to behave
- **Run by:** Haiku
- **Judged by:** cases that behaved as written
- **Result:** 12 of 12. Bash filters mind capital letters and PowerShell filters do not. Bash does not see a redirect target, or the text in a quoted heredoc (a block of text fed to a command). `$(...)`, `{ ...; }` and a heredoc with a `$VARIABLE` start every filter
- **Falls short:** one version only. `cat FILE >> X-BUS.md` and spellings such as `Bus.md` are not checked
- **Verdict:** proven, for these 12 cases on this version
- **Source:** number 3710, commit d41570fc, `CLAUDE-CODE-FACTS.md`

**2. Count of the gate's cost, date not recorded**
- **Tested on:** 12,745 commands over 5 days, 3 logins
- **Against:** the earlier 7% figure, and the earlier filters
- **Run by:** not recorded
- **Judged by:** share of Bash calls
- **Result:** 18.5%. Earlier filters were 13.1%
- **Falls short:** does not show whether the gate helps
- **Verdict:** thin
- **Source:** commit d41570fc, README

## Where it broke

No failure on record.

## Worth keeping

Run it after a Claude Code update, to check the filters still behave as written.
It led to the gate's cost figure being corrected.

---

## The full record

**live_filters: not a hook, but a live test** of what starts the bus gate's Claude Code `"if"` filters (`live_filters.py`, first, best and last: number 3710); run by hand after a Claude Code update, on Haiku, about 1 cent, not part of check.py (number 3710).
Result: 12/12 cases as written on 2.1.346, 13 Dec 2026 (d41570fc): Bash filters mind letter case and PowerShell's don't; a Bash redirect target and a quoted heredoc's text aren't seen; `$(...)`, `{ ...; }` and a heredoc with a `$VARIABLE` start every filter (number 3710; CLAUDE-CODE-FACTS.md).
Keep it: it led to correcting the gate's cost from 7% to 18.5% of Bash calls (12,745 commands, 5 days, 3 logins; earlier filters 13.1%) (d41570fc; README), though `cat FILE >> X-BUS.md` and other spellings such as `Bus.md` remain unchecked (README).
