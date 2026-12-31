---
name: datasets-frontier-prefetch
description: "Run this first on any job in a real project. One command reads the project off the drive into RAM and holds it there, puts search on the graphics card, runs a batch of commands side by side, and hands back a full packet of what the job needs. Use it at the start of a fix, a review, a build or a handover, and again whenever you are about to make two or more look-ups, reads, searches, shell commands or GitHub calls, or are about to brief an agent. It saves turns at every stage for anyone, it is free, it never starts a model and never changes the project. Reach for it even when nobody says prefetch."
---

# Prefetch

Each turn you take reads the whole conversation again. Ten small look-ups cost ten turns. One command that does all ten costs one.

**Batch, always.** This holds for the whole job, with or without the scripts:

- **You know the commands? Run them all in one call.** Do not look around first.
- **You need to look? Look once.** Send every read and search in the same message. Never read, wait, read, wait.
- **Waves for a big job.** What does not depend on anything goes first, all together. The next wave starts when that is through. Heavy builds go a few at a time, so they do not fight each other for the processor and the drive.
- **On Windows, forward slashes only.** Git Bash eats half of every backslash it is handed. A command that needs one goes in a file: `batch.py --file commands.txt`.
- **Stop on the first error,** and go on from that step after the fix. Do not check again what the batch already showed.
- **A step that depends on judging a result waits** until you have read it. One that is hard to undo gets a call of its own.
- **Every worker you brief gets the same rule** in its prompt. It took a haiku reader from 9 round trips to 2.

## Start every job with this

```sh
python "${CLAUDE_SKILL_DIR}/scripts/prefetch.py" PROJECT "what the job is, in plain words" --run "python -m pytest -q" --read README.md
```

Use `python3` where there is no `python`. All at the same time it:

- **RAM:** reads the project off the drive once and holds it, for you and every worker after you
- **GPU:** searches by meaning on the graphics card
- **Batch:** runs `git status`, the last commits and your own commands side by side

Leave the words out when you only want to know where things stand. With them, it gives you the code nearest to your words, whole, with what it relies on, who uses it and its tests. The top lines say what is really in use. If the GPU line says NOT IN USE, tell the person and offer to run the `setup` line it shows: it installs one package and a 130 MB model, once for each computer. With `--out job.md` it is a packet for a worker.

## Then, for as long as the job runs

The scripts are in `${CLAUDE_SKILL_DIR}/scripts`, and each explains itself with `--help`. If you are about to do a thing on the left by hand, use the right.

| You are about to | Do this instead |
|---|---|
| Run a second command | `batch.py "git diff" "npm test" "npm run lint" --read src/a.py` |
| Run steps in order: install, test, build | `batch.py --steps "npm ci" "npm test" "npm run build"`, then `--steps --from 2 ...` after a fix |
| Run a job in waves | `batch.py "build a" "build b" --then "test a" "test b" --then "package"` |
| Run something slow | `batch.py --deadline 1800 "..."` in the background. The normal clock is 110 s, just inside a tool call |
| Look for code when you do not know its name | `lane.py ask PROJECT "where a late payment gets its fee" "how a refund is split"` |
| Search for exact words | `lane.py find PROJECT "late_fee" "split_bill"` |
| Open parts of several files, up to about 600 lines a call | `lane.py read PROJECT src/a.py:20-80 src/b.py` |
| Gather the code around a place | `pack.py PROJECT src/billing.py:120 late_fee --out job.md` |
| Do that for several functions | `pack.py PROJECT --each late_fee split_bill refund --out FOLDER` |
| Give workers whole files to read | `pack.py PROJECT --fill 60000 "*.md" --out FOLDER`. Big and full beats many small |
| Give workers every line, in pieces | `pack.py PROJECT "*.py" --cut 80 --out FOLDER` |
| Make a second GitHub read | `gh.py repos/O/R/pulls/1 repos/O/R/commits/main`, with `--jq .title` for one part and `--all` for every page |
| Look at open pull requests | `gh.py --prs O/R O/OTHER` |
| Find out what fills a folder, or is there twice | `files.py FOLDER` |
| Check what exists only here before a clean-up | `files.py FOLDER --against OTHER` |
| Work out something measured before | `db.py "words"`, or `db.py --runs` for what your runs cost |
| Look through a lot yourself | Send tracers: `trace.py` in Bare Agents. It uses the same lane |

## Good to know

- **A packet is the handover.** Add a few lines on top saying what the job is. Do not gather the same things again by hand. Read it first, so nothing private goes to a model.
- **Run it again at the end.** One more `prefetch.py`, with the checks and what is left to read, closes a job in one call.
- **A big project answers by words within seconds** and goes on working out the meaning behind that. If a call says it is still loading, get on with the job: it finishes by itself, and it goes on from where it was if it is stopped. Never start a second one.
- **The lane stays open** and follows changes by itself. It gives the graphics card back after 30 quiet seconds, and leaves it alone while a game is using it. `lane.py close PROJECT` frees the RAM when the job is over.
- **`batch.py` refuses** anything that deletes, pushes, merges or publishes. Read what came before it, then run that one by itself.
- **Huge runs:** run this first, then `loop.py` in Bare Agents. Every worker then starts with the project already in memory.
