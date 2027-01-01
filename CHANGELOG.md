# Changes

## In development

- Codex project skills and Claude skill guidance use short requests and standalone script results to choose the next step.
- `lane.py coverage PROJECT PATH ...` reports named index coverage. Prefetch labels excluded files by the last scan, and an explicit exact-text search refreshes the index.
- `db.py --script NAME` looks up the live script, current or earlier skill names, a command and linked evidence.
- Windows worker shutdown waits for subprocess cleanup. The helper checks that auto-detected Git Bash can start before picking it.
- Codex packets reject changed source while reading a checkout. Worker launchers preserve returned work and report a failed receipt to both CLI and MCP callers.
- Long MCP repair replies retain the saved result path and receipt error when the answer is shortened.

## Frontier Loadout 1.2.1, 1 January 2027

Nothing opens a window on Windows. Started from a run with no console, every `git` and every check opened a terminal window of its own, one every few seconds. They all run hidden now.

## Frontier Loadout 1.2.0, 1 January 2027

- **A helper starts with every chat** and puts five tools beside Bash: `burst`, `find`, `ask`, `write` and `fix`. The paid ones stop at US$2 a chat.
- **Two hooks that fetch.** A project is held in memory when a chat opens in it, and a message brings the code it is about. `hook.py off` switches both off.
- `send.py --read PROJECT GLOB` reads every line of many files in one command.

The descriptions of the eight skills say what a chat loses by doing the job itself, and when to load each one. The pages are shorter, and escalate has the check written by Opus.

## Frontier Loadout 1.1.1, 1 January 2027

`send.py` also keeps an answer when only part of it could be matched to its files. 1.1.0 kept it only when none could.

## Frontier Loadout 1.1.0, 1 January 2027

- **The repository is `Frontier-Loadout`**, and so is its marketplace. If you installed it before, add the marketplace again and install `frontier-loadout@frontier-loadout`.
- **`doers.py --skill FOLDER`** gives a bare agent a skill to work by. The rebuild had lost this.
- **`send.py`** keeps every answer it paid for. It numbers the files, asks once more for what is missing, and saves what it cannot match.
- **One page of evidence** in place of the proof page: 50 findings, the bad ones beside the good ones, each checked against its source.
- The pages have one home each: status, architecture, best choices, guesses, runbook, extras.

## Frontier Loadout 1.0.3, 1 January 2027

One word for each thing. What the loadout sends is a **bare agent** everywhere now, and a subagent is an ordinary chat. Flat "never" and "always" lines give their reason or are gone. The builder says where it stops. No script works differently.

## Frontier Loadout 1.0.2, 1 January 2027

A project that is held no longer stops Windows from moving or deleting its folder.

## Frontier Loadout 1.0.1, 1 January 2027

From the first run on a real Windows laptop with a graphics card: preload no longer says the card is not in use while it is still loading.

## Frontier Loadout 1.0.0, 31 December 2026

Prefetch and Bare Agents are one plugin now, called `frontier-loadout`. The skills are burst, preload, payload, one-shot, tracers, escalate, pipeline and builder. If you had either, retire it and install this one.

Started again from the picture. 45 scripts and 27,743 lines became 13 scripts and about 2,400, 61,000 words of guides became eight short skills, each named for its moment, and what was measured went into one small database. Everything from before is in the history: `git checkout 0fc4143`. [How it got here](research/HISTORY.md).
