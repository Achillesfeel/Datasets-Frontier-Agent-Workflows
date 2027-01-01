---
name: preload
description: "Load this first on any job in a project, before your first read, search or git command: work on this, fix it, look into it, review it, carry on, get across it, clean it up, where are we up to, what is in this folder. The page arrives with the first work already done: the project held in memory, git status, the last commits, and which skill the job needs next. It is free, and takes about a second for a small project. From then on you find code by saying what it does. Use it even when you think you know where to look, because it finds the callers and tests you would have missed. If the job is plainly a list of questions, a pile of files or a whole thing to build, go straight to tracers, pipeline or builder, which warm the project themselves."
allowed-tools: Bash(python *prefetch.py*) Bash(python3 *prefetch.py*)
---

# Preload

This ran as the page loaded:

!`python "${CLAUDE_SKILL_DIR}/../../scripts/prefetch.py" --here 2>/dev/null || python3 "${CLAUDE_SKILL_DIR}/../../scripts/prefetch.py" --here 2>&1 || true`

If it shows files held, the project is warm. Now go straight at the job, in words:

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/prefetch.py" PROJECT "what the job is, in plain words" --run "python -m pytest -q" --read README.md
```

Use `python3` where there is no `python`. Leave the words out when you only want to know where things stand.

It hands back what is in use (RAM, GPU), git status, the last commits, your commands, and the code nearest to your words with what it relies on, who uses it and its tests. A big project answers by words within seconds and works out the meaning behind that, so get on with the job. One start is enough: a second waits for the first.

If it says **GPU NOT IN USE**, tell the person and offer the `setup` line it prints: one package and a 130 MB model, once for each computer.

## While it is warm

| You want | Run |
|---|---|
| Code by what it does | `python "${CLAUDE_SKILL_DIR}/../../scripts/lane.py" ask PROJECT "where a late payment gets its fee" "how a refund is split"` |
| Exact words | `python "${CLAUDE_SKILL_DIR}/../../scripts/lane.py" find PROJECT "late_fee" "split_bill"` |
| Parts of several files | `python "${CLAUDE_SKILL_DIR}/../../scripts/lane.py" read PROJECT src/a.py:20-80 src/b.py` |
| What fills a folder, what is there twice | `python "${CLAUDE_SKILL_DIR}/../../scripts/files.py" FOLDER`, or `--against OTHER` for what is only here |
| What was measured before, what runs cost | `python "${CLAUDE_SKILL_DIR}/../../scripts/db.py" "words"`, or `--runs` |

It follows changes by itself, gives the graphics card back after 30 quiet seconds, and leaves it alone while a game is using it. After 45 quiet minutes it closes by itself, and `lane.py close PROJECT` closes it now.

## What to send next

Load the one that fits now, before you start doing it by hand.

| The job | Load |
|---|---|
| Several commands or reads | **burst** |
| Questions about how it works or who uses what | **bare-worker-ask** |
| Something that stands by itself: tests, a page, a note | **bare-worker** |
| A fix a command can prove | **bare-worker-fix** |
| It has to go to someone else | **payload** |
| A pile to read, or a hard question about all of it | **bare-worker-swarm** |
| A whole thing to make | **bare-worker-build** |

**The sweet spot:** 24,000 characters in a packet to find a place, 60,000 to read for facts. Three to ten bare workers with tools at a time. Above 20, one reply in 40 went missing.
