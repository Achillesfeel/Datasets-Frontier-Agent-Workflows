---
name: skilled-worker
description: "Send a worker that has hands: it runs commands, reads, edits and tries again in its own folder, and can be given a skill to work by. Load it when a packet and one answer are not enough: try this three ways, run it and see, go and work on it, do the same change in each of these folders, or use this skill on that job. Much cheaper than a full chat, because it brings no memory, no plugins and no history. Each one gets its own copy of the project and its own money cap, so they can all work at the same time and yours is not touched. For something to write, use bare-worker. For a fix with a check, use bare-worker-fix, which is cheaper."
---

# Skilled worker

A bare worker gets a packet and gives an answer. A skilled worker gets tools and a folder. A skill is extra, for when the method is the point.

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/doers.py" "TASK" --copies PROJECT 3 --packet job.md --out WORK
```

Use `python3` where there is no `python`.

| The job | Add |
|---|---|
| Three tries at one thing | `--copies PROJECT 3 --out WORK` |
| The same job in folders that are there | `--folders A B C`. It works in them as they are, so give it copies |
| A method to follow, such as finding a cause | `--skill FOLDER`, the one that holds its `SKILL.md`. It did not help on plain repairs |
| What it would otherwise look up | `--packet FILE`, from **payload** |
| Money | `--budget-usd 2` for each one, `--cap-usd 10` for all |

1. **Say what done looks like,** and what to leave alone. It cannot ask.
2. **Run it in the background.** Each one prints a line as it ends.
3. **Run the check in each copy yourself,** and take the best. `REPORT.md` in each folder says what the worker did, and that is a claim until you have seen it pass.

It edits and deletes as it goes, and it sees the whole folder you give it. If that is private, check that is all right.

**Next:** one clear fix, **bare-worker-fix**. Lots to read or judge, **bare-worker-swarm**.
