---
name: datasets-frontier-bare-agents
description: "Fire off cheap, nearly empty workers with one call. Use it all the time for small items: send haiku tracers to find, read, check and bring back something that would take you several look-ups or a script of your own ('where is X worked out', 'who still uses Y', 'what breaks if Z'), or a small fix with a command that proves it. Combined with Prefetch it does the huge runs: read every file, build the whole thing, haiku to sonnet to opus to fable, round again until it is right. Use it whenever someone says agents, tracers, scouts, swarm, one-shots, bare agents, hyperscale or 'go wide', wants one question put to many files, or wants several tries at one job. It spends money: under a cent for a fast tracer, dollars for a huge run."
---

# Bare Agents

Each look-up you do yourself reads your whole conversation again. A bare worker starts at about 650 tokens, does one job and is gone. So send them for the small things, and stay on the work yourself.

The scripts are in `${CLAUDE_SKILL_DIR}/scripts`. Use `python3` where there is no `python`. Each one explains itself with `--help`.

## Small items: `trace.py`, one call

```sh
python "${CLAUDE_SKILL_DIR}/scripts/trace.py" PROJECT "where is the late fee worked out, and who calls it" "is old_export still used?"
python "${CLAUDE_SKILL_DIR}/scripts/trace.py" PROJECT --sure "what breaks if Page.size is 0?"
python "${CLAUDE_SKILL_DIR}/scripts/trace.py" PROJECT
```

- Ask everything you can already think of in one call. Ten questions take about as long as one.
- One haiku takes each question: a few seconds, under a cent. Take its answer and get on. The lines it names have been checked to be there, so do not look it all up again.
- `--sure` when you will act on the answer and a wrong one is dear: two haikus, then a sonnet settles it from the real lines. Ten to twenty seconds, one to four cents.
- With no question it loads the crew and opens the lane. Do that as a job starts. The crew stands by for 15 minutes, so each later call skips the start.
- Open only the one or two places you are about to change.

## A small fix with a check: `loop.py --check`

```sh
python "${CLAUDE_SKILL_DIR}/scripts/loop.py" "WHAT IS WRONG, IN THEIR WORDS" --root PROJECT --check "python -m pytest -q tests/test_pages.py"
```

Haiku tries first, then sonnet, then opus. The first that passes goes to fable and an adversary, and the crew goes out only when none does. With a strong check, `--quick` ends it there with no judge, for about a cent. The project is not touched: the changed files are in `files/`. Look at them, then `loop.py --apply FOLDER` puts them in, and `--undo` with it takes them out again. Run the check there once.

## Huge runs: with Prefetch

```text
you ─► PREFETCH holds it warm, packs it full ─► HAIKU reads ─► SONNET checks ─► OPUS builds ─► FABLE judges ─► back to you, round again until it is right
```

```sh
python "${CLAUDE_SKILL_DIR}/scripts/loop.py" "WHAT THEY ASKED, AND WHAT A GOOD ONE LOOKS LIKE" --root PROJECT --read "*.md" --shape 100,50,10,1 --cap-usd 50
```

1. **Pass on their own words**, then add what you know: what it is for, what a good one has, what to leave alone. An adversary judges against exactly this text, and a precise ask gets about twice as much right.
2. **What goes in.** `--root` lets every worker roam the lane. `--read "*.md"` has haiku read every line of those files in big, full packets, two readers on each. No `--root` makes something from nothing.
3. **What comes out.** Plain: an answer or a plan. `--files`: files. `--check "COMMAND"`: files, and the command has to pass. Add `--whole` to skip the haiku-first try.
4. **Run it in the background.** Two to five minutes a round. The default shape is `12,4,2,1`: haiku, sonnet, opus, fable.
5. **Read what it prints at the end**, not the workers' answers. Not right yet? `loop.py --again FOLDER "what is still not right"`.
6. **Many separate things to make?** Plan them first, then start one loop for each, all at once, with `--shape 3,1,2,1 --at-once 4`. Twenty phone tools took three and a quarter minutes that way.

## The other two

- `send.py "QUESTION" --packets FOLDER --out ANSWERS`: one question to many files, haiku only, no judge. For sorting and counting.
- `doers.py "TASK" --copies PROJECT 3 --packet job.md --out WORK`: workers with hands, who run and edit, each in its own copy. Three copies are three tries: run the check in each yourself and take the best. Never point them at the real project. Each is told to batch its reads and commands. Give any other agent you start the same words: `TRIPS`, at the top of `doers.py`.

## Money and care

- Tracers cost less than a cent, so do not ask each time once the person has said agents are fine. `--cap-usd` is what they approved for a bigger run. If they gave no figure for one, ask once with your estimate: a small loop about US$1, a hard question about US$4.
- Workers see parts of the project. If it is private, check that is all right.
- Show the person the finished thing first, then the cost in a line. They do not need the machinery.
