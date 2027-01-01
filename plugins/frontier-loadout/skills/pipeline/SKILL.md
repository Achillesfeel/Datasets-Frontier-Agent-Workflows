---
name: pipeline
description: "Load this when the job is more than one chat should read or judge, before you open the first file: go through every file, note, report or record and miss nothing, review a whole project, find every place something is wrong, write a plan or a report from a pile of material, make many separate things at once, or put one question to hundreds of files. Load it whenever someone gives agents a budget, or says swarm, crew, go wide, hyperscale or lots of agents. A chat reading 366 reports by itself missed facts both times. This found all of them, both times. Cheap agents read, better ones check, Opus builds, Fable judges, and it goes round until it passes or reaches the cap you set."
---

# Pipeline

```text
you ─► HAIKU reads and looks ─► SONNET checks ─► OPUS builds ─► FABLE judges ─► back to you, round again until it is right
```

You hold what was asked and the picture of the finished thing. The digging stays down there. Run **preload** first: they all work from the same warm project. Use `python3` where there is no `python`.

| The job | Run |
|---|---|
| Only facts out of many files | `python "${CLAUDE_SKILL_DIR}/../../scripts/send.py" "QUESTION" --read PROJECT "*.md" --model sonnet`. The cheapest way measured: it found 34 of 34. Check that every packet has an answer. Haiku only to sort or count |
| Find out, plan, explain | `python "${CLAUDE_SKILL_DIR}/../../scripts/loop.py" "THE ASK" --root PROJECT --cap-usd 5` |
| Read every line of these first | add `--read "*.md"`: a sonnet on each 60,000 characters |
| Make files | add `--files`, or `--check "COMMAND" --whole` when a command has to pass |
| Make something from nothing | leave out `--root` |
| Go wide | `--shape 100,50,10,3 --cap-usd 50`: haiku, sonnet, opus, fable. The default is `12,4,2,1` |
| Not right yet | `python "${CLAUDE_SKILL_DIR}/../../scripts/loop.py" --again FOLDER "what is still not right"` |
| Many separate things to make | one loop for each, all at once, with `--shape 3,1,2,1 --at-once 4`. Twenty phone tools took 3 minutes 14. Pieces of one thing: **builder** |
| Work that needs hands: run, edit, try again | `python "${CLAUDE_SKILL_DIR}/../../scripts/doers.py" "TASK" --copies PROJECT 3 --about PLACE --check "COMMAND" --out WORK`. It packs the place for them, runs the command in each copy and names the best. Add `--skill FOLDER` when a method is the point, such as finding a cause. It did not help on plain repairs |

1. **Write the brief, and let the person correct it.** Three to six lines: what it is for, what done looks like, what to leave alone. Keep their own words, and mark every guess as a guess. A brief the person corrected got 42 of 48 right, and one nobody read got 13. If they are away, take the likely reading and say which. An adversary judges the result against exactly this text.
2. **Money.** `--cap-usd` is what they approved. No figure? Ask once, with your estimate: a small loop about US$1, a hard question about US$4, a wide run more.
3. **Run it in the background.** Two to five minutes a round. Do not start a second one because the first is quiet.
4. **Read what it prints at the end,** not the bare agents' answers. Then show the person the finished thing, and the cost in a line.
5. **Bare agents with hands get copies of the project,** because they edit and delete as they go. Three copies are three tries.

Bare agents see parts of the project. If it is private, check that is all right.
