---
name: bare-worker-fix
description: "Load this for any fix that a command can prove, before you edit the code yourself: a failing test, several failing tests, a broken build, a bug somebody reported, a regression. If there is no command yet, it starts by getting one. You could patch it yourself, but this tries the cheapest model first and moves up only when the check fails, so most fixes cost cents, and the digging stays out of this chat. With a corrected brief and a sound check, this way got 47 of 48 repairs right and none wrong. Several fixes run side by side. Your project is not touched until you say. Skip it only for a one-line edit you can already see. Also when someone says it is broken, or put workers on it, cheapest first."
---

# Bare worker: fix

**If this chat has the loadout's `fix` tool, use that.** It is the same work with less to type. This page is for what the tool leaves out, and for when it is not there.

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/loop.py" "THE BRIEF" --root PROJECT --check "python -m pytest -q tests/test_pages.py"
```

Use `python3` where there is no `python`.

1. **Write the brief, and let the person correct it.** Three to six lines: what it is for, what done looks like, what to leave alone. Keep their own words, and mark every guess as a guess. A brief the person corrected got 42 of 48 right, and one nobody read got 13. If they are away, take the likely reading and say which.
2. **Get a check that fails now** and will pass when it is fixed. This is what makes a cheap model safe. None yet? Have Opus write a small one with **bare-worker** and `--model opus`, and watch it fail. The check is worth the best model: with one from Opus 23 of 24 came out right and none wrong, and Haiku's stopped 20 of 48 jobs that could have been solved.
3. **Climb.** Haiku, then Sonnet, then Opus, each seeing why the last one failed. It stops at the first that passes, usually in about half a minute. `--quick` skips the judge at the end, which is most of the cost. Use it when the check is strong.
4. **Look at the files, then put them in** with the `--apply` line it prints. `--undo` takes them out. Run the check in the project once, and tell the person it works and what it cost.

**Several fixes?** Start one for each, all at once, and apply them one at a time. `--apply` leaves a file alone if something else changed it first, and says so: run that one again.

When none of the three passes, the whole crew goes out by itself, up to `--cap-usd` (US$5 unless you set it).
