# `doers.py`

**Sends AI helpers, each with tools and a folder, to do a whole job.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded | at first: not recorded; at most: not recorded | not recorded | on, in Frontier Loadout 1.2.0 |

## How it works

```text
task + folders, or fresh copies of a project
   │   (optional: notes already looked up, skills)
   ▼
skill given? ─► first skill is named on the first line
   ▼
money cap check ─► over the cap: that helper does not start
   ▼
bare helpers work side by side (up to 8 at once)
   │   each has its own time limit and budget
   ├─► usage limit hit: helpers still waiting do not start
   ▼
REPORT.md in each folder that finishes
   ▼
done or FAILED, time and cost
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Helpers that loaded the skill (7 Dec 2026, models not recorded) | skill named lower, or in an extra folder: 2 to 4 of 24 | skill named on first line: 19 of 19 |
| Size at start, in tokens (date and run count not recorded) | skills on, nothing trimmed: 12,300 | with `--skill`: 7,592 to 10,109 |

## How it was tested

No test here shows with a fair comparison that the work gets better.

**1. Where to name the skill, 7 Dec 2026**
- **Tested on:** bare helpers in a learning-record job
- **Against:** skill named lower down, or passed as an extra skill folder
- **Run by:** bare agents, model not recorded
- **Judged by:** whether the skill loaded
- **Result:** first line 19 of 19; the other ways 2 to 4 of 24
- **Falls short:** does not show the skill made the work better
- **Verdict:** thin
- **Source:** CONVENTIONS-AND-FAILURES.md line 77

**2. Size at start, date not recorded**
- **Tested on:** helpers given `--skill`
- **Against:** skills on with nothing trimmed
- **Run by:** bare agents, model not recorded
- **Judged by:** tokens at start
- **Result:** 7,592 to 10,109, against 12,300. About 9,900 with two skills and five tools
- **Falls short:** run count not recorded. Does not measure speed, total cost or quality
- **Verdict:** thin
- **Source:** skilled-agents.md line 14; CONVENTIONS-AND-FAILURES.md line 416

**3. Note about skills in the script, date not recorded**
- **Tested on:** plain repairs (for the Haiku point)
- **Against:** no skill
- **Run by:** Haiku (for the repairs)
- **Judged by:** not recorded
- **Result:** the note says a skill makes a helper heavier and slower, and Haiku did worse with one on plain repairs
- **Falls short:** no figures or run count in the records used here
- **Verdict:** can't tell
- **Source:** the description at the top of `doers.py`

**4. One real fix, 31 Dec 2026**
- **Tested on:** one real fix, with a skill
- **Against:** nothing
- **Run by:** one bare agent, model not recorded
- **Judged by:** not recorded
- **Result:** 15 s, US$0.09
- **Falls short:** one run with no comparison
- **Verdict:** only shows that it runs
- **Source:** Frontier Loadout pull request #8

**5. Automatic tests, date not recorded**
- **Tested on:** a made-up three-file shop project, on Linux and Windows
- **Against:** nothing
- **Run by:** a stand-in for the models
- **Judged by:** expected files appear, and the original project is not changed by the stand-in
- **Result:** these are the checks written in the test. A pass result for this script alone is not recorded
- **Falls short:** no real model does any work
- **Verdict:** only shows that it runs
- **Source:** `test_send_and_doers`

## Where it broke

- 7 Dec 2026: skills named lower or in extra folders mostly did not load (2 to 4 of 24). The script now names the first skill on the first line.
  This fix covers the first skill only. Extra skills are still at risk of not loading.
- Date not recorded: a rebuild lost `--skill`. Fixed in 1.1.0 (pull request #8).

## Worth keeping

Name the main skill on the first line of the request.
Use it when a job needs helpers that can read, write and run commands.
Give them copies, not the real thing, and add a skill only when the job needs its method.

---

## The full record

- **The code:** [`doers.py`](../../../plugins/frontier-loadout/scripts/doers.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/doers.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
