---
name: one-shot
description: "Load it before you write anything small yourself: tests that are missing, a doc page, docstrings, a changelog entry, a handover note, a summary, a second opinion on one function. One command packs the place it is about and gives it to one cheap bare agent, who writes it in seconds. It took a third of the time and a third of the money of a chat doing it, and none of the reading stays in yours. Several at once take no longer than one. Not for a one-line edit, and not for a fix with a check (escalate)."
allowed-tools: Bash(python *send.py*) Bash(python3 *send.py*)
---

# One shot

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/send.py" "Write the tests this is missing, in the style of the ones there. Only the code, with its imports." --about PROJECT late_fee split_bill --model sonnet
```

Use `python3` where there is no `python`.

1. **Name the places:** functions or classes by name, or `src/billing.py:120`. Each gets its own full packet and its own bare agent, all at the same time. No need to open them first.
2. **Say exactly what to bring back:** what it is, in what style, and only that. One bare agent, one answer, no second look, so the ask carries everything.
3. **Sonnet writes it right.** Haiku costs a twentieth and got 15 of 16 right where sonnet got 27 of 27: use it for drafts and for sorting.
4. **You put it in and run it.** The bare agent has not run anything.

It sends the packet to the models and costs a few cents.

**Next:** it needs trying until it passes, **escalate**. It needs the whole crew, **pipeline**.
