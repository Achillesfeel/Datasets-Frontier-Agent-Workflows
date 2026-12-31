---
name: datasets-frontier-bare-agents
description: "Turns one ask into one finished thing with a crew of cheap, nearly empty workers: haiku looks, sonnet checks, opus builds, fable judges, and it goes round until it is right. Use it when someone wants something made, fixed, planned or found out that is more than a few reads; when they say agents, swarm, one-shots, bare agents, hyperscale, second opinion or 'go wide'; when one question has to be put to many files, notes or records; or when several attempts at the same job should compete. It spends money, so it needs a budget. Not for something one chat can read and finish in a few turns."
---

# Bare Agents

You are the conductor. You hold what was asked and the picture of the finished thing. The digging happens in workers that start almost empty, so it costs little and never fills your own context. What comes back to you is small.

The scripts are in `${CLAUDE_SKILL_DIR}/scripts`. Use `python3` where there is no `python`. Each one explains itself with `--help`.

## The one road

```text
you ─► HAIKU reads and looks ─► SONNET checks ─► OPUS builds ─► FABLE judges ─► back to you, round again until it is right
```

Every job goes down this road, big or small. Only the width changes. Do not stop at haiku and use its answers: it is fast and misses things, and the levels after it are what make the result good.

```sh
python "${CLAUDE_SKILL_DIR}/scripts/loop.py" "WHAT THEY ASKED, AND WHAT A GOOD ONE LOOKS LIKE" --root PROJECT --cap-usd 5
```

1. **Pass on their own words**, then add what you know: what it is for, what a good one has, what to leave alone. An adversary judges the result against exactly this text, and a precise ask gets about twice as much right as a vague one.
2. **Choose what goes in.** `--root PROJECT` lets every worker roam the warm lane. `--read "*.md"` also has haiku read every line of the matching files, in big packets of 60,000 characters with two readers on each. Use it when nothing may be missed: all the notes, all the reports, every record. Leave out `--root` to make something from nothing.
3. **Choose what comes out.** Plain: an answer or a plan. `--files`: files. `--check "COMMAND"`: files, and the command has to pass.
4. **It takes two to five minutes a round.** Give the command a timeout of ten minutes, or run it in the background and wait for it to end. Do not start a second one because the first is quiet.
5. **Read what it prints at the end**, not the workers' answers. The files are in `files/` in the folder it names. The project itself is untouched, so look at them, copy them in if the person asked for the change, and run the check there once.
6. **Not right yet?** `loop.py --again FOLDER "what is still not right"`. It keeps the best one so far.

| Size | Shape: haiku, sonnet, opus, fable |
|---|---|
| Small | `--shape 4,1,1,1` |
| Usual | `12,4,2,1`, the default |
| Big | `--shape 100,50,10,1`, with a cap to match |

If you could read it all and finish it yourself in a few turns, and nobody asked for agents, just do it: that is quicker and just as good.

## Workers with hands: `doers.py`

```sh
python "${CLAUDE_SKILL_DIR}/scripts/doers.py" "Make the tests in tests/test_pages.py pass. Change only src/." --copies PROJECT 3 --out WORK --budget-usd 2
```

Each works in its own copy and leaves `REPORT.md`. Three copies are three tries at one job: run the check in each yourself and take the best. They can run commands, so never point them at the real project.

`send.py` is a first pass alone: one question to many files, haiku only, no judge. Use it to sort or count, not for a result someone will rely on.

## Money and care

- `--cap-usd` is what the person approved. If they gave no figure, ask once, with your estimate: a small loop is about US$1, a hard question about US$4, about US$1 for every 700,000 characters read with `--read`.
- Workers see parts of the project. If it is private, check that is all right.
- Show the person the finished thing first, then the cost in a line. They do not need the machinery.
