---
name: preload
description: "Get across a checkout or pick up work. Returns project status and index progress, with optional source search, commands or file reads. Useful when the project needs context or the question needs discovery. Read a known path directly if that settles the ask."
allowed-tools: Bash(python *prefetch.py*) Bash(python3 *prefetch.py*)
---

# Preload

## In Codex

From the Loadout checkout, use `python -B tools/codex_local.py status PROJECT` for the revision and working-tree state. Read a known path directly when that settles the request. Use the project skill `frontier-codex-preload` for a search or a coverage question, and `frontier-codex-evidence` for earlier findings.

## In Claude Code

Loading this page in a project runs the first step, so its status is already here:

!`python "${CLAUDE_SKILL_DIR}/../../scripts/prefetch.py" --here 2>/dev/null || python3 "${CLAUDE_SKILL_DIR}/../../scripts/prefetch.py" --here 2>&1 || true`

Prefetch can open the lane and return checkout status in one call. Add a question, commands or file reads when they belong in that same result:

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/prefetch.py" PROJECT "what the job is, in plain words" --run "python -m pytest -q" --read README.md
```

Use `--here` in the current Git checkout. Leave the question and other options out for checkout and index status. Use `python3` where there is no `python`.

Prefetch reports whether files are held or still loading and how many files are above the size limit. For a path the job needs, check `coverage` and retrieve the relevant lines by path. Record which source was read and which material remains outside coverage.

`--out FILE` saves the context and shows the status of requested work in the reply. A failed requested command, file read or exact packet returns a nonzero status. A search can finish with `NO MATCH`. If an exact lane read is too large for its reply, use a smaller range or `pack.py PROJECT FILE:START-END --out PACKET` with enough packet space.

If it says **GPU NOT IN USE**, tell the person and offer the `setup` line it prints: one package and a 130 MB model, once for each computer.

## While it is warm

| You want | Run |
|---|---|
| Code by what it does | `python "${CLAUDE_SKILL_DIR}/../../scripts/lane.py" ask PROJECT "where a late payment gets its fee" "how a refund is split"` |
| Exact words | `python "${CLAUDE_SKILL_DIR}/../../scripts/lane.py" find PROJECT "late_fee" "split_bill"` |
| Whether named paths are covered | `python "${CLAUDE_SKILL_DIR}/../../scripts/lane.py" coverage PROJECT src/a.py src/b.py` |
| Exact ranges, including a named larger file | `python "${CLAUDE_SKILL_DIR}/../../scripts/lane.py" read PROJECT src/a.py:20-80 src/b.py:10-30` |
| What fills a folder, what is there twice | `python "${CLAUDE_SKILL_DIR}/../../scripts/files.py" FOLDER`, or `--against OTHER` for what is only here |
| The current part and its evidence | `python "${CLAUDE_SKILL_DIR}/../../scripts/db.py" --script NAME` |
| What was measured before, what runs cost | `python "${CLAUDE_SKILL_DIR}/../../scripts/db.py" "words"`, or `--runs` |

It follows changes by itself, gives the graphics card back after 30 quiet seconds, and leaves it alone while a game is using it. After 45 quiet minutes it closes by itself, and your next message brings it back. `lane.py close PROJECT` closes it now.

## What to send next

Pick the smallest next step that can answer the request. Each option below can also be used on its own.

| The job | Load |
|---|---|
| Several commands or reads | **burst** |
| Questions about how it works or who uses what | **bare-worker-ask** |
| Something that stands by itself: tests, a page, a note | **bare-worker** |
| A fix a command can prove | **bare-worker-fix** |
| It has to go to someone else | **payload** |
| A pile to read, or a hard question about all of it | **bare-worker-swarm** |
| A whole thing to make | **bare-worker-build** |

Earlier runs give starting points for packet size and worker width. Choose enough space for the material the job needs, and check the result for coverage.
