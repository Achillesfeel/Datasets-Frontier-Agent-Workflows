---
name: builder
description: "Build a whole thing in ten steps from one ask: read, plan, doubt, build, attack, patch, verify, wire in, hand over, sum up. Load it when someone wants an app, a tool, a site, a big feature or a rebuild that comes apart into several pieces, wants the full process, or says do it properly from start to finish. One crew makes each piece, all at the same time, someone new tries to break it, and the pieces come back as one thing. It stops before the merge. Not for one fix (escalate) or one question (tracers)."
---

# Builder

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/build.py" "WHAT THEY WANT, AND WHAT A GOOD ONE HAS" --root PROJECT --check "COMMAND" --cap-usd 25
```

Use `python3` where there is no `python`. Leave out `--root` for something new.

1. **Get the ask right first. Nothing else is worth as much.** Corrected asks got 42 of 48 right, and ones nobody read got 13. Write it out in a few lines: what it is for, what done looks like, what to leave alone. Show the person, let them correct it, then go. If they have gone away, take the likely reading and say which one you took.
2. **Give it a check** when there is one: a command that passes only when the whole thing works.
3. **Money.** `--cap-usd` is what they approved for all of it. No figure? Ask once.
4. **Run it in the background.** Each step prints a line as it ends. Do not start a second one because the first is quiet.
5. **Stopped, or a usage limit?** `build.py --go-on FOLDER`. What is done stays done.
6. **Read `JOB.md`, open the real thing yourself,** then show it to the person with the cost in a line and whatever is still open.

It leaves the project as it is. Step 9 prints the line that puts the files in, and `--undo` with that line takes them out.

**Where it stops.** Finished here means made, tested, and attacked by someone who did not build it. It is not merged, installed, loaded or working in real use yet. Say the furthest one you can prove, and carry the job on from there.
