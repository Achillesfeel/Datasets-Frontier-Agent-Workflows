---
name: bare-worker-swarm
description: "Send a swarm, a crew or lots of agents at one job. Load it when someone asks for that by name or gives agents a budget. It reads and reconciles material across a set of files or independent questions, and fits 'join these findings' or 'tell me where the reports disagree'. A pile a chat can read in a few calls is quicker read directly. Use a file-by-file reader when individual readings are the result you need."
---

# Bare worker swarm

## In Codex

For a Codex swarm, use `frontier-codex-workers` for independent parts and keep writers separate. Hand the next step the preceding result and its limits when it depends on that output. The command below uses the Claude worker transport.

```text
you ─► HAIKU reads and looks ─► SONNET checks ─► OPUS builds ─► FABLE judges ─► back to you, round again until it is right
```

Keep the original request and the picture of the finished thing. The loop can open the lane itself when it has a project. If the material is already in packets and the result is one answer per packet, `send.py` can do that on its own. Use `python3` where there is no `python`.

| The job | Run |
|---|---|
| Find out, plan, explain | `python "${CLAUDE_SKILL_DIR}/../../scripts/loop.py" "THE ASK" --root PROJECT --out SWARM_RESULT` |
| Read every line of these first | add `--read "*.md"`: a sonnet on each 60,000 characters |
| Make files | add `--files`, or `--check "COMMAND" --whole` when a command has to pass |
| Make something from nothing | leave out `--root` |
| Go wide | `--shape 100,50,10,3 --cap-usd 50`: haiku, sonnet, opus, fable. The default is `12,4,2,1` |
| Not right yet | `python "${CLAUDE_SKILL_DIR}/../../scripts/loop.py" --again FOLDER "what is still not right"` |
| Many separate things to make | one loop for each, all at once, with `--shape 3,1,2,1 --at-once 4`. Twenty phone tools took 3 minutes 14. Pieces of one thing: **bare-worker-build** |
| Fact returns from selected files | `python "${CLAUDE_SKILL_DIR}/../../scripts/send.py" "QUESTION" --read PROJECT "*.md" --model sonnet --out ANSWERS`. Use `--packets FOLDER` if the packets already exist. Check which inputs returned answers. |
| Work that needs tools in its own folder | Use [skilled-worker](../skilled-worker/SKILL.md) for the existing `doers.py` route and its optional skill |

1. **Carry the original request and finish line.** Include the material each worker needs and any uncertainty that could affect the result.
2. **Run size.** Start with enough readers to cover the material. Use `--shape`, `--at-once` or `--cap-usd` to adjust the run when needed.
3. **Run it in the background.** Two to five minutes a round. Do not start a second one because the first is quiet.
4. **Read `RESULT.md` and the supporting returns.** Verify claims that affect the outcome against the source, and report what was covered and what is open. "Can't tell" means the judges gave no clear verdict, so it is not a pass.
5. **Use a skilled worker for tasks that need tools in a folder.** Separate copies let you compare independent attempts against the same useful outcome.

Bare workers see parts of the project. If it is private, check that is all right.
