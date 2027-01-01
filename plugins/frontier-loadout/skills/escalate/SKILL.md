---
name: escalate
description: "Load this for any fix that a command can prove, before you edit the code yourself: a failing test, several failing tests, a broken build, a bug somebody reported, a regression. If there is no command yet, it starts by getting one. You could patch it yourself, but this tries the cheapest model first and moves up only when the check fails, so most fixes cost cents, and the digging stays out of this chat. With a corrected brief and a sound check, this way got 47 of 48 repairs right and none wrong. Several fixes run side by side. Your project is not touched until you say. Skip it only for a one-line edit you can already see."
---

# Escalate

**If this chat has the loadout's `fix` tool, use that.** It is the same work with less to type. This page is for what the tool leaves out, and for when it is not there.

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/loop.py" "THE BRIEF" --root PROJECT --check "python -m pytest -q tests/test_pages.py"
```

Use `python3` where there is no `python`.

1. **Write the brief, and let the person correct it.** Three to six lines: what it is for, what done looks like, what to leave alone. Keep their own words, and mark every guess as a guess. A brief the person corrected got 42 of 48 right, and one nobody read got 13. If they are away, take the likely reading and say which.
2. **Give it the command that fails now,** with `--check`. None yet? Use `--draft-check` in its place: Opus writes one from the brief, and nothing is made until it fails on the project as it is. That is why the brief matters: a check written from a wrong brief passes the wrong thing.
3. **Climb.** Haiku, then Sonnet, then Opus, each seeing why the last one was turned down. Haiku judges what passes. `--judge fable` when a mistake would cost a lot, `--quick` for no judge at all.
4. **Look at the files, then put them in** with the `--apply` line it prints. `--undo` takes them out. Tell the person it works and what it cost.

**Several faults?** Start one for each, all at once, then `loop.py --apply A B C`. Each has to pass its own check in the project and break none of the others, or it is taken out again and named.

**The check was wrong?** `loop.py --again FOLDER "what is still not right" --check "A BETTER ONE"` tries what was already paid for on it first.

When none of the three passes, the whole crew goes out by itself, up to `--cap-usd` (US$5 unless you set it).
