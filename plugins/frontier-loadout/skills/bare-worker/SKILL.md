---
name: bare-worker
description: "Load this before you write anything that stands by itself: missing tests, a doc page, docstrings, a changelog entry, release notes, a summary, a second opinion on one function. You could write it yourself, but you would first read the code into this chat and carry it for the rest of the job. One command packs the place and gives it to a fresh cheap agent that writes it in seconds. For the missing tests of two functions it took 14 seconds and 6 cents, against 37 seconds and 16 cents for a chat, and every test passed. Ask for several at once: they are written side by side. For a fix that a command can prove, use bare-worker-fix. Also when someone says get a worker to write it, or wants a fresh pair of eyes."
allowed-tools: Bash(python *send.py*) Bash(python3 *send.py*)
---

# Bare worker

**If this chat has the loadout's `write` tool, use that.** It is the same work with less to type. This page is for what the tool leaves out, and for when it is not there.

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/send.py" "Write the tests this is missing, in the style of the ones there. Only the code, with its imports." --about PROJECT late_fee split_bill --model sonnet
```

Use `python3` where there is no `python`.

1. **Name the places,** by function, class or `src/billing.py:120`. Each gets its own packet and its own bare worker, all at once. Leave them unopened: the packet has the callers, the tests and the style.
2. **Say exactly what to bring back,** in what style, and nothing else. It gets one go and cannot ask, so the ask carries everything.
3. **Use Sonnet.** All 27 of its tests passed. Haiku got 15 of 16 for a twentieth of the price, so it suits drafts and sorting.
4. **Put it in and run it.** The bare worker has run nothing. That is your part.

It sends the packet to the models and costs a few cents.

**Next:** it has to be tried until it passes, **bare-worker-fix**. It is a pile and not a piece, **bare-worker-swarm**.
