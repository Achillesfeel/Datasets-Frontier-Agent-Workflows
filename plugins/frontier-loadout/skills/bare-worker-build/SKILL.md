---
name: bare-worker-build
description: "Plan, build and check a job whose pieces need to work together. Fits 'make this whole feature' or 'finish these parts as one thing'. It returns staged files and check results for review before integration."
---

# Bare worker build

## In Codex

Use the plan and acceptance cases to split a Codex build only where pieces can be checked separately. Use `frontier-codex-workers` for delegated pieces, then run the combined result through the original entry point. The launcher below runs the Claude transport.

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/build.py" "WHAT THEY WANT, AND WHAT A GOOD ONE HAS" --root PROJECT --check "COMMAND" --out BUILD_RESULT
```

Use `python3` where there is no `python`. Leave out `--root` for something new.

1. **State the original request and how the joined result should work.** Bring choices that could change the result back to the person.
2. **Choose how to check the whole result.** A command can prove some jobs. For others, describe the interaction or readback that would show the pieces work together.
3. **Run size.** Start with the scope needed for this build. `--cap-usd` can set a different runtime limit when the job calls for it.
4. **Run it in the background.** Each step prints a line as it ends. Do not start a second one because the first is quiet.
5. **Stopped, or a usage limit?** `build.py --go-on FOLDER`. What is done stays done.
6. **Open the staged files and `JOB.md`.** The result folder also holds `state.json` for resuming. Read the recorded checks and say what worked or remains open. A piece marked "can't tell" has not passed.

Step 9 prints a proposed apply command. Review the result and the current undo risk before adopting files.

The build returns a staged result and proposes how to adopt it. Report the furthest step the checks actually prove.
