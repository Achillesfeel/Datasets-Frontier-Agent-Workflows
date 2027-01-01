# Holding a project, tried again

1 January 2027. Loadout 1.6.1.

## Does it help a chat?

- **Tested on:** 5,950 Python files, 85 MB: Python's own library, with Loadout's scripts and some of the owner's other scripts mixed in
- **Asked:** eight questions in everyday words, each with one known answer, such as "how big can a file be before the project search leaves it out". Three times each
- **Against:** the same Loadout with its hooks taken out, and no Loadout
- **Run by:** new Sonnet chats with their usual tools, six at a time, on Linux
- **Judged by:** a pattern that looks for the known answer, the number of tool calls, the cost Claude Code reports, and seconds

| | Right | Look-ups a question | Cost of all 24 | Middle time |
|---|---|---|---|---|
| Hooks on | 24 of 24 | 1.6 | US$0.71 | 4.3 s |
| Hooks off | 23 of 24 | 2.8 | US$1.09 | 5.5 s |
| No Loadout | 24 of 24 | 2.7 | US$1.10 | 5.0 s |

What the message hook added held the exact answer for only one question of the eight. For the rest it mostly pointed near the right file, and the chat went on from there.

[Every run](results.json). The questions are not all printed, because some are about a private project.

## How quick is it?

The same 5,950 files, on Linux, words only:

| | Time |
|---|---:|
| First ever load | 3.5 s |
| Back from the saved copy | 1.1 s |
| The hook on a message, middle of 12 | 124 ms |
| A question, middle of 10 | 113 ms |
| Exact text, held | 243 ms |
| Exact text, `git grep` | **26 ms** |
| The hook on a message, after the project was let go | says nothing |
| The same with the tried fix, 3 goes | 1.25 to 1.30 s, and it answers |

- It took 255 MB by its own count.
- A new file was found by the next question, and an edit of the same size was read back right.
- **For exact text, `git grep` is quicker.** The held copy is for finding code by what it does.

## On the owner's PC

Windows, an 8 GB laptop card, run once. A project of 403 files and 1,871 pieces:

| | Words ready | Everything ready | A question |
|---|---|---|---|
| No model | 0.4 s | 0.4 s | 84 ms |
| Graphics card | 13.3 s | 25.1 s | 165 ms |
| Processor | 12.4 s | stopped after 150 s, 1,024 of 1,855 done | |

About 157 pieces a second on the card, and 7 on the processor. A second project, of 6,239 files, had its words ready in 22.4 s with no model.

## Not finished

- **Words against meaning,** on past commits of the owner's own projects. Stopped by the owner before a result was read.
- **Files first, model after,** timed on the PC. The same.

## The fixes, tried in 1.7.0

On Linux, 1 January 2027, one run each:

| | 1.6.1 | 1.7.0 |
|---|---|---|
| A live chat, its project let go between two messages: what the hook gave the second one | nothing | 2,400 characters, in 1.3 s |
| Words ready with a made-up search model, first load | 0.30 s | 0.08 s |
| The same, from the saved copy | 0.19 s | 0.04 s |

Both gave the second message the same right answer. The made-up model loads far quicker than a real one on a graphics card, so the 13 s on the PC is still to be timed again.

## What it cost

72 chats, US$2.90. The two live chats after the fixes were not added up.
