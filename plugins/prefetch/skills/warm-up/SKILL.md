---
name: warm-up
description: "Warm a project up before working in it. Use it at the start of any job in a folder or repository: a fix, a build, a review, a question about how something works, picking work back up, or a run down of where things stand. One free command reads the project off the drive into RAM and holds it, puts search on the graphics card, runs git status and your first commands together, and shows the code nearest to the job. Also use it to search a project in plain words, to see what fills a folder or is there twice, and to look up past measurements."
---

# Warm up

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/prefetch.py" PROJECT "what the job is, in plain words" --run "python -m pytest -q" --read README.md
```

Use `python3` where there is no `python`. Leave the words out when you only want to know where things stand.

It hands back what is in use (RAM, GPU), git status, the last commits, your commands, and the code nearest to your words with what it relies on, who uses it and its tests. A big project answers by words within seconds and works out the meaning behind that, so get on with the job. Never start a second one.

If it says **GPU NOT IN USE**, tell the person and offer the `setup` line it prints: one package and a 130 MB model, once for each computer.

## While it is warm

| You want | Run |
|---|---|
| Code by what it does | `python "${CLAUDE_SKILL_DIR}/../../scripts/lane.py" ask PROJECT "where a late payment gets its fee" "how a refund is split"` |
| Exact words | `python "${CLAUDE_SKILL_DIR}/../../scripts/lane.py" find PROJECT "late_fee" "split_bill"` |
| Parts of several files | `python "${CLAUDE_SKILL_DIR}/../../scripts/lane.py" read PROJECT src/a.py:20-80 src/b.py` |
| What fills a folder, what is there twice | `python "${CLAUDE_SKILL_DIR}/../../scripts/files.py" FOLDER`, or `--against OTHER` for what is only here |
| What was measured before, what runs cost | `python "${CLAUDE_SKILL_DIR}/../../scripts/db.py" "words"`, or `--runs` |

It follows changes by itself, gives the graphics card back after 30 quiet seconds, and leaves it alone while a game is using it. `lane.py close PROJECT` frees the RAM.

**Next:** things to find, **tracers**. A fix with a check, **ladder**. Someone else doing it, **full-packet**. Too big for one chat, **swarm**.
