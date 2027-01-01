# Pick up here

Written on 1 January 2027 by the chat that gathered the pipeline. It has stopped.

**Your job:** the hooks. Start at [research/pipeline/README.md](research/pipeline/README.md), read what it lists first, in order, then open [the plan](docs/plan/2027-01-01-hooks.md) and do stage 1: talk it through with the owner. Build nothing before that.

## How the owner wants it

- One job at a time. Say it back in one line before you start.
- Before you build anything, show what already exists that does it.
- If you notice something else, one line about it, and leave it alone.
- A hook is talked through before it is written.
- **Work in this repository only.** The setup repository is beside it to read, so that your setup and skills work. Another chat owns it: do not write, push or open pull requests there.
- Do not use the owner's computer.
- Short answers, the result first.

## Where things stand

| | |
|---|---|
| **1.2.0** | On `main`. It has the helper with five tools and two hooks that fetch. `burst` runs commands and opens files outside the rules set for Bash and Read, such as a block on `.env`. Not put on the owner's four logins by this chat |
| **1.1.1** | What this chat last put on the four logins. Its `--undo` can put an old file over later work. Leave `--undo` alone until the fix is out |
| **Pull request 13** | 1.3.0, a draft. Undo is safe, a fix needs no test and costs about 7 US cents, and some smaller joins. 39 tests pass. The owner paused it |
| **Pull request 12** | Another chat's fix for windows that open on Windows. 1.3.0 needs it before it goes on a computer |
| **Found and not fixed** | `burst`, as above. Several copies can pass a check by weakening the test (`doers.py --check`). Packets and answers stay in the temp folder (`send.py`). A chat opened in a subfolder holds the project twice (`serve.py`, `held`) |
