---
name: bare-worker
description: "Draft something a worker can return from a packet, such as a missing test, docstring, note or second opinion. Use bare-worker-fix when a repair should be tried against a check, or skilled-worker when the worker needs tools."
allowed-tools: Bash(python *send.py*) Bash(python3 *send.py*)
---

# Bare worker

## In Codex

Use `frontier-codex-workers` for a Codex worker. Send the original request, the reviewed payload and the wanted return. Open the actual draft and check it through its normal entry point when it is runnable. The commands below invoke the Claude transport.

The Loadout's `write` tool can run this route. The script can also take prepared packets directly.

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/send.py" "Write the tests this is missing, in the style of the ones there. Only the code, with its imports." --about PROJECT late_fee split_bill --model sonnet
python "${CLAUDE_SKILL_DIR}/../../scripts/send.py" "Check which source lines support this finding." --packets PACKET_FOLDER --out ANSWERS
```

Use `python3` where there is no `python`.

1. **Name the places.** Give the function, class or path that should go in each packet. Read further when a missing dependency could change the draft.
2. **Describe the return.** Send the original request, the wanted output and any details that would change the answer.
3. **Choose a model for the draft.** Sonnet passed 27 of 27 generated tests in one trial. Haiku passed 15 of 16 and cost less. Choose based on the task and its review.
4. **Check the return.** Open the answer in the chosen output folder or the one the command reports. If the worker drafted code, run the relevant check before adopting it. A text answer may be checked against its cited source.

The Claude transport sends the packet to the model.

For a draft that needs a repair loop with a check, use **bare-worker-fix**. For separate pieces that need one joined answer, use **bare-worker-swarm**.
