---
name: datasets-frontier-prefetch
description: "Gets everything a job needs in one go, before the thinking starts. Use it whenever you are about to run three or more commands, reads or searches you can already name; whenever someone asks how, where or why something works in a project too big to read; before a fix, a review or a handover, to put the code, its callers, tests and history in one file; for several GitHub reads at once; to see what fills a folder or is in there twice; or to look up what was measured before. Reach for it even when nobody says prefetch: it saves turns on almost any job in a real project. It never starts a model and never changes the project."
---

# Prefetch

Each turn you take reads the whole conversation again, so ten small look-ups cost far more than one big one. Fetch it all at once with a script, then think.

The scripts are in `${CLAUDE_SKILL_DIR}/scripts`. Use `python3` where there is no `python`. Each one explains itself with `--help`.

## Several commands at once: `batch.py`

Best when some are slow, because they run at the same time. If you can name the next three commands, send them together.

```sh
python "${CLAUDE_SKILL_DIR}/scripts/batch.py" "git status -sb" "git log -5 --oneline" "python -m pytest -q" --read src/app.py README.md
```

They run side by side and come back in order, each with its exit code. `--read` adds whole files with line numbers. `--steps` runs them one after another and stops at the first failure. Anything that deletes, pushes, merges or publishes is refused, because you should read what came before it first: run that one by itself.

## Finding things in a project: `lane.py`

A lane holds the project in memory, so every question after the first is almost free. It finds code by what it does, even when you do not know its name.

```sh
python "${CLAUDE_SKILL_DIR}/scripts/lane.py" open PROJECT
python "${CLAUDE_SKILL_DIR}/scripts/lane.py" ask PROJECT "where a late payment gets its fee"
```

Open it when you will ask more than a question or two. It stays open for later questions, for `pack.py` and for Bare Agents, and follows changes by itself. `lane.py close PROJECT` ends it. For a name you already know, plain `git grep` is quicker.

## One file with everything: `pack.py`

For a worker, a reviewer or a handover: the whole function, who uses it, its tests, the docs that mention it and its last changes.

```sh
python "${CLAUDE_SKILL_DIR}/scripts/pack.py" PROJECT src/billing.py:120 late_fee --out job.md
python "${CLAUDE_SKILL_DIR}/scripts/pack.py" PROJECT --each late_fee split_bill refund --out FOLDER
python "${CLAUDE_SKILL_DIR}/scripts/pack.py" PROJECT "the last page is missing" --out job.md
python "${CLAUDE_SKILL_DIR}/scripts/pack.py" PROJECT "*.py" --cut 80 --out FOLDER
```

A packet is meant to be big: the whole function, the code, imports and constants it relies on, who uses it, its tests, docs and last changes. So it can be the handover itself. Add a few lines on top saying what the job is, and do not gather the same things again by hand. `--each` makes one full packet for every name in a single command. Name a place or a function when you know one. Words alone need an open lane. `--cut` gives every line of the matching files in pieces, ready for Bare Agents' `send.py`. Read a packet before you pass it on: check it holds what the job is about, and nothing private.

## The rest

| You need | Run |
|---|---|
| Three or more GitHub reads | `gh.py repos/O/R/pulls/1 repos/O/R/commits/main` |
| Every open pull request, with its checks | `gh.py --prs O/R O/OTHER` |
| What fills a folder, what is there twice | `files.py FOLDER` |
| What is only in one of two folders | `files.py FOLDER --against OTHER` |
| What was measured or learnt before | `db.py "words"` |
| What your own runs cost | `db.py --runs` |

When the job is bigger than you can hold, hand it to the Bare Agents skill. It uses the same lane.
