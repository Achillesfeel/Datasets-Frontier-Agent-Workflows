---
name: datasets-frontier-prefetch
description: "Get everything a job needs before the work starts, in as few turns as possible. Use it to run several known commands at once (batch), to keep a project warm and search it by meaning (lane), to pack the code, its callers, tests and history into one file for a worker (pack), for three or more GitHub reads, to see what is in a folder or there twice, and to look up what was measured before. It never starts a model."
---

# Prefetch

Every turn a chat takes, it reads its whole conversation again. So let scripts do the fetching, all at once, before anyone starts to think.

`S` is this skill's `scripts` folder: `${CLAUDE_SKILL_DIR}/scripts`. Use `python3` where there is no `python`.

| You need | Run |
|---|---|
| Several commands you already know | `python S/batch.py "git status -sb" "git log -5 --oneline" "python -m pytest -q"` |
| Steps that depend on each other | `python S/batch.py --steps "npm ci" "npm test"` |
| Files and commands in one read | `python S/batch.py "git diff" --read src/a.py src/b.py` |
| To ask one project many things | `python S/lane.py open PROJECT`, then `python S/lane.py ask PROJECT "plain words"` |
| A packet for a worker | `python S/pack.py PROJECT src/a.py:120 --out job.md`, or say it in words when a lane is open |
| Every line of a project, cut up | `python S/pack.py PROJECT --cut 80 "*.py" --out FOLDER` |
| Three or more GitHub reads | `python S/gh.py repos/O/R/pulls/1 repos/O/R/commits/main` or `--prs O/R` |
| What fills a folder, what is there twice | `python S/files.py FOLDER`, or `--against OTHER` |
| What was measured or learnt before | `python S/db.py "words"`, `--runs` for your own runs |

- **Batch first.** If you know the next three commands, send them together.
- **Open a lane** when you will ask one project more than a question or two. It stays open for every worker and every later run. `lane.py close PROJECT` ends it.
- **A step that deletes, pushes, merges or publishes goes by itself**, after you have read what came before. `batch` refuses those.
- A packet can hold private code. Read it before it goes to a model.
