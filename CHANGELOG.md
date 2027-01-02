# Changes

## Frontier Loadout 1.8.0, 2 January 2027

- **Silence is no longer a yes.** In `loop.py`, an adversary that said nothing, or that it could not verify, used to count as agreeing. A vote that passed another version used to count for the chosen one. Now each one answers on a line of its own, such as PASS, BACK or CANNOT TELL, with a second line that says what it could not check. A pass counts only when that says none. With no verdict, or two different ones, it is asked once more. Only votes for the chosen version can pass it, and more than half of all the judges asked have to. A vote that does not say which version is thrown out.
- With several judges, a BACK that is out-voted is still shown in `RESULT.md`, with its reason. Half or fewer for the chosen version sends the work back to be repaired.
- **"Can't tell" is a result of its own, exit code 5.** The work is kept, `RESULT.md` says who was unclear and what they said, and no other paid round starts until somebody has looked.
- **The builder reads verdicts the same way.** An attacker that says both HOLDS and BROKEN has said neither. A saved result is used again only when the ask, the options, the project and the files it was made from are still the same. Blanks, or the same few words again, do not make a full brief. A build is finished only when each piece was passed by its own judge. The project is looked at again at the end, so an edit made while the build ran is told in `JOB.md`, and so is one that was taken back after the pieces were joined.
- **A message brings code only when the match is strong.** Each match now carries how much of the message it covers. In invented messages nobody had tuned it on, everyday talk brought code 2 times in 22 on a project of 2,620 files, where it was 6. Useful questions brought something 7 times in 8, where it was 6.
- **A mixed-case word counts as a name from the code only when the project defines it.** GitHub and YouTube no longer bring code by themselves. `lateFee` still does.
- **A chat is given each place once.** The places are kept in a small file under `~/.frontier/told` for 30 days.
- A project held by an earlier version is taken over by this one at the next message. That message brings nothing.

## Frontier Loadout 1.7.0, 1 January 2027

- **Word search no longer waits for the search model.** The files are read first, and the model loads behind them. On a Windows PC the model had held up a project of 403 files for 13 seconds, where its words alone take 0.4.
- **A message brings the project back after a quiet spell.** It used to say nothing once the project had been let go. On 5,940 files it was back in 1.3 seconds, in time for that same message. It waits 3 seconds at most.
- **A busy graphics card is looked at again.** One busy moment at the start used to leave the whole project to the processor. Now it is looked at a minute on, while the project is still loading.

## Frontier Loadout 1.6.1, 1 January 2027

The hook after a push missed a push in a command that began with `cd "FOLDER"` and had quotes further on, such as a commit message. Seen in the first real chat on Windows, where the next three were told of the failure. A push inside `bash -c '...'` is still not seen.

## Frontier Loadout 1.6.0, 1 January 2027

**After a push, the project's tests run behind the chat, and it hears of it only when they fail.** They run to their own end, on a clean copy of what was pushed. Where GitHub tests the push, its result is watched and nothing runs on this computer. In open chats that pushed a failing test, 5 of 5 told the person, most of them after a first answer that was as quick as before. With no hook, 0 of 5 did. Three good pushes stayed silent.

- `pushed.py PROJECT` says what it would do there. `--use "COMMAND"` sets the command, and `hook.py off` switches all three hooks off.
- A chat that closes straight after its answer does not hear a late result.

## Frontier Loadout 1.5.0, 1 January 2027

- Codex project skills and Claude skill guidance use short requests and standalone script results to choose the next step.
- `lane.py coverage PROJECT PATH ...` reports named index coverage. Prefetch labels excluded files by the last scan, and an explicit exact-text search refreshes the index.
- `db.py --script NAME` looks up the live script, current or earlier skill names, a command and linked evidence.
- Windows worker shutdown waits for subprocess cleanup. The helper checks that auto-detected Git Bash can start before picking it.
- Codex packets reject changed source while reading a checkout. Worker launchers preserve returned work and report a failed receipt to both CLI and MCP callers.
- Long MCP repair replies retain the saved result path and receipt error when the answer is shortened.
- Joined with 1.4.0: workers keep as long as they need, `wave.py` is in the catalogue, and a batch that is still going is no error to the helper. Worker shutdown ends finished workers at once.

## Frontier Loadout 1.4.0, 1 January 2027

**The workers have names that say what they do:**

| Was | Now |
|---|---|
| `one-shot` | `bare-worker` |
| `tracers` | `bare-worker-ask` |
| `escalate` | `bare-worker-fix` |
| `pipeline` | `bare-worker-swarm` |
| `builder` | `bare-worker-build` |
| a row inside `pipeline` | `skilled-worker`, with a page of its own |

`preload`, `payload` and `burst` keep their names. A `CLAUDE.md` or a skill that names the old ones has to change with it.

**Jobs end when they end, and projects come in waves:**

- **A job in `burst` ends when it ends, never because the clock ran out.** A test suite that needed more than 110 seconds used to be killed and marked FAILED. Now the call comes back with what is ready, the rest carries on, and `--more` brings it. `--stop` ends it, and so does stopping the call itself.
- **`wave.py` brings a project from GitHub in waves.** Small files first, so work can start, then the big ones. How long each size takes is measured as the files land. A file gets that and 15% more, and one that is late gives up its place and goes on later from the byte where it was. Each is checked against GitHub's fingerprint. A small project on a good line comes quicker with `git clone`.
- **The five tools have their own time limit.** A cloud chat gives a tool 60 seconds, which cut `burst` off before it could answer, and the chat started the work again. In real chats with a suite of 130 seconds: 197, 197 and 329 seconds before, 133 to 134 after, and the suite ran once, not two or three times.
- **A bare worker has as long as it needs.** A Haiku used to be killed at 90 seconds, a Sonnet at 180 and an Opus at 600, then sent again with the same limit, and the cost was left out. A working agent keeps talking: a Sonnet at work for 245 seconds was never quiet for more than 1.8. So now only 180 quiet seconds ends one, and the run says so. For agents with tools it is 900, and their money cap ends one that goes on and on.
- **The message hook answers straight after a big project has loaded.** The first load was saved to disk twice, and questions waited behind the second save. On 69,504 files the hook gave up 3 times out of 3. Now it answers 3 out of 3.
- A huge project is looked over after the hook's question, not before it. A slow `git status` no longer costs the whole opening note.

## Frontier Loadout 1.2.1, 1 January 2027

Nothing opens a window on Windows. Started from a run with no console, every `git` and every check opened a terminal window of its own, one every few seconds. They all run hidden now.

## Frontier Loadout 1.2.0, 1 January 2027

- **A helper starts with every chat** and puts five tools beside Bash: `burst`, `find`, `ask`, `write` and `fix`. The paid ones stop at US$2 a chat.
- **Two hooks that fetch.** A project is held in memory when a chat opens in it, and a message brings the code it is about. `hook.py off` switches both off.
- `send.py --read PROJECT GLOB` reads every line of many files in one command.

The descriptions of the eight skills say what a chat loses by doing the job itself, and when to load each one. The pages are shorter, and escalate has the check written by Opus.

## Frontier Loadout 1.1.1, 1 January 2027

`send.py` also keeps an answer when only part of it could be matched to its files. 1.1.0 kept it only when none could.

## Frontier Loadout 1.1.0, 1 January 2027

- **The repository is `Frontier-Loadout`**, and so is its marketplace. If you installed it before, add the marketplace again and install `frontier-loadout@frontier-loadout`.
- **`doers.py --skill FOLDER`** gives a bare agent a skill to work by. The rebuild had lost this.
- **`send.py`** keeps every answer it paid for. It numbers the files, asks once more for what is missing, and saves what it cannot match.
- **One page of evidence** in place of the proof page: 50 findings, the bad ones beside the good ones, each checked against its source.
- The pages have one home each: status, architecture, best choices, guesses, runbook, extras.

## Frontier Loadout 1.0.3, 1 January 2027

One word for each thing. What the loadout sends is a **bare agent** everywhere now, and a subagent is an ordinary chat. Flat "never" and "always" lines give their reason or are gone. The builder says where it stops. No script works differently.

## Frontier Loadout 1.0.2, 1 January 2027

A project that is held no longer stops Windows from moving or deleting its folder.

## Frontier Loadout 1.0.1, 1 January 2027

From the first run on a real Windows laptop with a graphics card: preload no longer says the card is not in use while it is still loading.

## Frontier Loadout 1.0.0, 31 December 2026

Prefetch and Bare Agents are one plugin now, called `frontier-loadout`. The skills are burst, preload, payload, one-shot, tracers, escalate, pipeline and builder. If you had either, retire it and install this one.

Started again from the picture. 45 scripts and 27,743 lines became 13 scripts and about 2,400, 61,000 words of guides became eight short skills, each named for its moment, and what was measured went into one small database. Everything from before is in the history: `git checkout 0fc4143`. [How it got here](research/HISTORY.md).
