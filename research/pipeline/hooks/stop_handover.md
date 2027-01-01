# `stop_handover`

**When the agent stops, it drafts a facts-only handover note if a fresh, complete one is missing.**
**The `Stop` hook can fire many times in one session.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-11-24 (v1.0.0) | 460 lines | 1 | Off: built, not installed at wrap-up; no later install on record |

## How it works

```text
agent stops (Stop hook)
  │
  ├─ already active, wrong event, unreadable ─► does nothing
  ▼
check newest handover note
  │
  ├─ OK ─► save LAST-RUN.json, say nothing
  ▼
MISSING, STALE (over 240 min) or INCOMPLETE
  │
  ▼
write facts-only draft + LAST-RUN.json
  │
  ▼
short message only if session or status changed
(every time if the draft write fails)
never blocks (exit 0)
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

Design only, not shown working: it records facts and leaves decisions to a person.
Reach for it when sessions may end without a handover note (record: number 1778).
Gaps seen in the code: checks labels, not content; git text is not filtered for logins.

---

## The full record

**What it was for:** If there is no fresh, complete handover note, write a facts-only draft. "It records and never decides." This is the file's own docstring; the packet quotes no words from the owner (number 1778).
**Fires on:** `Stop`; no tools. It does nothing if `stop_hook_active` is set, the event is named something else, or the input is unreadable (the last writes a line to stderr) (number 1778).
**Does:** Note only; it never asks or blocks, and always exits 0 (number 1778).
- The note checked is the newest by modified time of `HANDOVER.md`, `HANDOFF.md` and the `.md` files in `Handovers` (drafts excluded), or `[product]_HANDOVER_FILE` if set (number 1778).
- `MISSING`: no note. `STALE`: older than the limit. `INCOMPLETE`: lacks a line starting with Done, State, Next step, Do not touch or Decision needed (some variants accepted) (number 1778).
- In those three cases it writes `HANDOVER-DRAFT-<sid>.md` and `LAST-RUN.json`. When `OK`, it writes only `LAST-RUN.json` and says nothing (number 1778).
- The draft holds the last message (first 1500 characters), branch, last commit, uncommitted entries and decision-like lines. It leaves the next step for a person or the next session (number 1778).

**The words it says:** First and last version are the same (number 1778).
- "Handover note {status}: draft written to {path}. It holds facts only; the next step and any decision need a person."
  - Said only if there is no previous `LAST-RUN.json`, or its session or status differs.
- "Handover note {status}: the draft could not be written to {path}. The next step and any decision need a person."
  - Said on every failed write.

**Its settings and switch:** (number 1778)
- `[product]_HANDOVER_DIR`: output folder; default is `[product]-handover-drafts` in the temp folder.
- `[product]_HANDOVER_FILE`: the one note to check.
- `[product]_HANDOVER_MAX_AGE_MIN`: default 240, marked as assumed and the owner's to overrule.
- `[product]_GIT_BIN`: which git to run.
- `--selfcheck`: prints version, Python, draft folder and whether git was found.
- No off switch appears in the code.

**How it went:**
- 2026-11-24: version 1.0.0 built; only one version is recorded (number 1778).
- 2026-11-24: the run's wrap-up saved "wave 9a documents and hook builds", leaving out 7 files with token-shaped test strings (commit a8ddbd1e). It was then merged in a private repository (commit aa6afa7e).
- Undated: the lesson says the Stop handover was built, and the run was wrapped up as a draft "with nothing merged, applied or installed" (Lessons).

**What was measured:** Not measured. The limits in the code (6 s total, 5 s per git call, 12000-byte draft) are settings, not results (number 1778).

**What they ruled:** None found. Commit a8ddbd1e mentions D63 and the code cites DECISIONS.md L02, but the packet gives neither text.

**State at the end:** Off: built, and not installed as of the wrap-up (Lessons). The packet shows no later install, retirement or replacement. The lesson, still open, says "do not assume the hooks work".

**Worth keeping:** These are design features read from the code; no run shows them working (number 1778).
- Never blocks: errors are caught, it exits 0, and it tries to record `ERROR` in `LAST-RUN.json`.
- Avoids repeat messages for the same session and status.
- Replaces credential-like lines in the last message before copying it.
- Git use is read-only, with time limits.

**What went wrong, or limits:**
- It was left uninstalled, with no record here of a run or test result (Lessons). The lesson says SessionStart was "built and checked" but says only "built" for this one.
- From the code, not observed (number 1778):
  - The completeness check looks for labels, not for content under them.
  - Credential filtering covers the last message, not git entries or the commit subject.
  - `LAST-RUN.json` is one file per output folder, so alternating sessions would each get the message again.

**Where:** first number 1778; best number 1778; last number 1778.
