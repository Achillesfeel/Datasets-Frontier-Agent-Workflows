---
name: swarm
description: "Send a swarm when it is too big for one chat, and load it before you start reading yourself. Haikus read everything, sonnets check, opus builds the whole thing, fable judges, and it goes round until it is right. Use it to read every file, note, page or record without missing one, tens or hundreds of them; to make an app, a report or a plan from nothing; to build many things at once; or to put one question to many files. Use it when someone gives agents a budget, or says swarm, hyperscale, go wide, one-shots, a crew or many agents."
---

# Swarm

```text
you ─► HAIKU reads and looks ─► SONNET checks ─► OPUS builds ─► FABLE judges ─► back to you, round again until it is right
```

You hold what was asked and the picture of the finished thing. The digging stays down there. Do a **warm-up** first: they all work from the same warm project. Use `python3` where there is no `python`.

| The job | Run |
|---|---|
| Find out, plan, explain | `python "${CLAUDE_SKILL_DIR}/../../scripts/loop.py" "THE ASK" --root PROJECT --cap-usd 5` |
| Read every line of these first | add `--read "*.md"`: big packets, two readers on each |
| Make files | add `--files`, or `--check "COMMAND" --whole` when a command has to pass |
| Make something from nothing | leave out `--root` |
| Go wide | `--shape 100,50,10,3 --cap-usd 50`: haiku, sonnet, opus, fable. The default is `12,4,2,1` |
| Not right yet | `python "${CLAUDE_SKILL_DIR}/../../scripts/loop.py" --again FOLDER "what is still not right"` |
| Many separate things to make | one loop for each, all at once, with `--shape 3,1,2,1 --at-once 4`. Twenty phone tools took 3 minutes 14. Pieces of one thing: **builder** |
| One question to many files, only to sort or count | `python "${CLAUDE_SKILL_DIR}/../../scripts/send.py" "QUESTION" --packets FOLDER --out ANSWERS` |
| Work that needs hands: run, edit, try again | `python "${CLAUDE_SKILL_DIR}/../../scripts/doers.py" "TASK" --copies PROJECT 3 --packet job.md --out WORK` |

1. **Pass on their own words,** then add what you know: what it is for, what a good one has, what to leave alone. A precise ask gets about twice as much right, and an adversary judges against exactly this text.
2. **Money.** `--cap-usd` is what they approved. No figure? Ask once, with your estimate: a small loop about US$1, a hard question about US$4, a wide run more.
3. **Run it in the background.** Two to five minutes a round. Do not start a second one because the first is quiet.
4. **Read what it prints at the end,** not the workers' answers. Then show the person the finished thing, and the cost in a line.
5. **Workers with hands get copies,** never the real project. Three copies are three tries: run the check in each yourself and take the best.

Workers see parts of the project. If it is private, check that is all right.
