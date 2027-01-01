# Changes

## Frontier Loadout 1.3.0, 1 January 2027

- **A fix needs no test any more.** `loop.py --draft-check` has Opus write one from the brief, and it has to fail first. Two reported bugs took 21 and 29 seconds, for 7 and 6 US cents.
- **Haiku judges small fixes** in place of Fable and an adversary. `--judge` picks another.
- `loop.py --apply A B C` puts several fixes in, and takes out one that breaks another. `--again` with a new `--check` tries what was already paid for first.
- `doers.py` packs the place (`--about`), tests each copy (`--check`), names the best, and stops at 25 turns.
- A tracer that did not see everything is settled by Sonnet by itself. A bare agent that needs more than its packet gets one wider packet.
- `files.py --page` says what a folder is in one page. `gh.py` waits out a short limit once. `db.py --use DAYS` counts how often chats use the loadout.
- **`--undo` leaves a file alone when it is not as the run left it.** Before, it put the old file back over anything done since.
- A fix whose check hangs is taken out again, and work that is stopped half way counts against the chat's cap.
- The helper warms the project by itself, so it does so where hooks are switched off too.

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
