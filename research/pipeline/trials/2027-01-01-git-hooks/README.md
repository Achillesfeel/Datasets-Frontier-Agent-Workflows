# The hooks at a pull and a push, tried live

1 January 2027. Real Claude Code chats (Sonnet) with Loadout 1.5.0, on made-up projects with a stand-in GitHub on the same Linux machine. The same job with and without the hooks.

## What was tried

| The hook | When it fires | What it does |
|---|---|---|
| After a pull | `git pull`, `fetch` or `clone` | Tests every finished branch in its own folder, and says what each change shows |
| Before a push | `git push` | Says if a key or password is about to go |
| Left behind | straight after a push | Says what is still only on this computer |
| After a push | straight after a push | Runs the tests to their own end, behind the chat, and wakes it if they fail |

## What came back

| The job | Without hooks | With hooks | Gain? |
|---|---|---|---|
| 8 finished branches, 5 with a planted fault: kept out of `main` | 5 of 5 faults, 5 chats | 5 of 5 faults, 5 chats | **none** |
| 40 finished branches, 12 with a planted fault | 12 of 12, 3 chats | 12 of 12, 3 chats | **none** |
| Good branches that got in, of 3 and of 28 | all, every chat | all, every chat | none |
| "Push my work", with another finished branch not sent | sent 5 of 5 | sent 3 of 5, and named in the other 2 | **none, a little worse** |
| The same, with a note not committed | named 5 of 5 | named 5 of 5 | none |
| Push with a failing test, suite of 22 s, chat left open | told 0 of 5 | **told 5 of 5** | **yes** |

**The push, in seconds:**

| | First answer | Told that the tests fail |
|---|---|---|
| No hook | 7 to 9 | never |
| Tests behind the chat | 7 to 10 | 31 to 36 |
| The chat waits for the tests | 33 to 35 | 33 to 35 |

So the tests behind the chat cost no waiting, and the old hook's 15 seconds would have cut off this suite.

## What went wrong on the way

- **The hook after a pull stopped at 30 branches** and left out 10 of 40 without a word. Taken out before the 40-branch runs.
- **The check before a push ran too early.** A chat commits and pushes in one command, so it named a file that was about to go. It moved to after the push.
- **A chat that closes after one answer never hears the late result.** The tests ended and nobody was there, 4 times of 4. It needs a chat that stays open, or one that waits.
- **The first push job asked too little.** Nine of ten chats did not push: most stopped to ask first. The ask was changed to say go.
- **Two of four no-hook chats in an earlier push run told the person about the failure,** because they ran the tests themselves. So without the hook it is sometimes, not never.

## What it does not show

- Made-up projects, short files and clear faults. Nothing was hidden in a way the change itself did not show.
- Sonnet only. A cheaper model checking the branches was not tried.
- Linux, and a stand-in GitHub. Not tried on Windows or in the desktop app.
- The hook finds Python tests in a `tests` folder. Other projects need their own test command.

## Run it again

Put a Loadout checkout's `plugins` folder beside these files, and change `FOLDER` in `on.json` and `wait.json` to this folder. Then `python chat.py verify on 1`, `python chat.py many off 1` or `python push.py open 1`. Every counted result is in [results.json](results.json): 59 chats, US$4.62. Four first tries, about US$0.26, are not.
