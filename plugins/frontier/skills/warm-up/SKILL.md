---
name: warm-up
description: "First move on any job in a project, before you look at anything yourself. Load it when someone asks you to work on, fix, look into, review, continue or get across a project, says something in it is off or broken, or asks where things stand or what is in a folder. Loading it is the work: it reads the project off the drive into RAM and holds it, puts search on the graphics card, and hands you git status and the last commits, free and in about a second. Then it finds code by plain words. Skip it for a one-line edit to a file you were given."
allowed-tools: Bash(python *prefetch.py*) Bash(python3 *prefetch.py*)
---

# Warm up

This ran as the page loaded:

!`python "${CLAUDE_SKILL_DIR}/../../scripts/prefetch.py" --here 2>/dev/null || python3 "${CLAUDE_SKILL_DIR}/../../scripts/prefetch.py" --here 2>&1 || true`

If it shows files held, the project is warm. Now go straight at the job, in words:

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/prefetch.py" PROJECT "what the job is, in plain words" --run "python -m pytest -q" --read README.md
```

Use `python3` where there is no `python`. Leave the words out when you only want to know where things stand.

It hands back what is in use (RAM, GPU), git status, the last commits, your commands, and the code nearest to your words with what it relies on, who uses it and its tests. A big project answers by words within seconds and works out the meaning behind that, so get on with the job. Never start a second one.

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

How much there is to read decides it, not how small the job is. The `next` line above has already looked at the size.

| The job | A small project | Over about 1,000 files |
|---|---|---|
| One to three questions | look yourself, all in **one-call** | **tracers** |
| Four or more questions | **tracers** | **tracers** |
| A fix with a check | **ladder** | **ladder** |
| Several things to write | **full-packet** for each, all at once | the same |
| Read it all, miss nothing | **swarm** | **swarm** |
| Several pieces that make one thing | **builder** | **builder** |
