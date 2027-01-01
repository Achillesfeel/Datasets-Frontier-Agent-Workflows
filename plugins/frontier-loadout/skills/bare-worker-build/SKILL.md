---
name: bare-worker-build
description: "Load this when someone wants a whole thing made: an app, a tool, a site, a big feature, a rebuild, or anything they ask you to do properly, end to end, or with the full process. Load it before you write the first file. You could build it here piece by piece, but this plans it, has the plan attacked, builds every piece at the same time, sends someone new to break each one, repairs what broke and joins it all, while this chat stays free. It can be stopped and carried on. One paragraph became a working phone app in ten and a half minutes for US$5. It ends with tested files and leaves the merge to the person. Also when someone says build me one."
---

# Bare worker: build

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/build.py" "WHAT THEY WANT, AND WHAT A GOOD ONE HAS" --root PROJECT --check "COMMAND" --cap-usd 25
```

Use `python3` where there is no `python`. Leave out `--root` for something new.

1. **Write the brief, and let the person correct it.** Three to six lines: what it is for, what done looks like, what to leave alone. Keep their own words, and mark every guess as a guess. A brief the person corrected got 42 of 48 right, and one nobody read got 13. If they are away, take the likely reading and say which.
2. **Give it a check** when there is one: a command that passes only when the whole thing works.
3. **Money.** `--cap-usd` is what they approved for all of it. No figure? Ask once.
4. **Run it in the background.** Each step prints a line as it ends. Do not start a second one because the first is quiet.
5. **Stopped, or a usage limit?** `build.py --go-on FOLDER`. What is done stays done.
6. **Read `JOB.md`, open the real thing yourself,** then show it to the person with the cost in a line and whatever is still open.

It leaves the project as it is. Step 9 prints the line that puts the files in, and `--undo` with that line takes them out.

**Where it stops.** Finished here means made, tested, and attacked by someone who did not build it. It is not merged, installed, loaded or working in real use yet. Say the furthest one you can prove, and carry the job on from there.
