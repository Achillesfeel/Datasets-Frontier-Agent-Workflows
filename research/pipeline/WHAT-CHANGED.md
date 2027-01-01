# What changed, measured

Draft pull request 15, 1 January 2027. Not merged and not installed. Every run was on a Linux cloud machine with 4 cores.

## The idea

**Before:** a clock decided when a job was over. **Now:** a job is over when it ends by itself.

```text
 BEFORE   job ──────► clock runs out ─► killed ─► "FAILED" ─► start again

 NOW      job ──────────────────────► ends ─► its answer
                │
                └─ the chat goes on, and collects it after
```

## Before and after

| What | Before | After | Runs | Better? |
|---|---:|---:|---|---|
| A real chat runs a 130 second test suite, lint and types | 197, 197, 329 s | 134, 133, 134 s | 3 chats each, Sonnet | yes |
| Times the suite was started for one answer | 2, 2, 3 | 1, 1, 1 | the same chats | yes |
| Cost of that chat | US$0.116 to 0.122 | US$0.112 to 0.113 | the same chats | slightly |
| Right answer at the end | 3 of 3 | 3 of 3 | the same chats | the same |
| Long writing jobs that came back whole | 0 of 3 | 3 of 3 | 3 Haikus each, 1,400 lines asked for | yes |
| Lines those jobs brought back | 500 | 4,218 | the same jobs | yes |
| Time for those jobs | 180 s | 224 s | the same jobs | longer, because they finished |
| Code added to a message, straight after loading 69,504 files | 0 of 3 | 3 of 3 | 3 messages | yes |
| First question after loading 26,064 files | 2.42 s | 0.05 s | 1 each | yes |
| Later questions, 72,775 files | 0.7 s | 0.07 s | 3 each | yes |
| 40 short questions to 40 Haikus | 10, 15, 11 s | 13, 10, 6 s | 3 each | can't tell |
| Eight tiny commands in one call | 45 ms | 78 ms | 15 each, middle | **no, slower** |

## Waves from GitHub, `wave.py`

The owner's idea: a first wave brings the files, a reader measures the big ones, and a second wave goes out aimed at those.

```text
 WAVE 1   one git call: every file under 64 KB ──► work can start
             │
 READER   weighs the big ones, and times them per KB
             │
 WAVE 2   fires by itself, biggest first
             │
 READ-BACK   size and fingerprint against GitHub's own
             └─► short, wrong or standing still ─► goes again by itself
```

Tried on this project: 205 files, 8.35 MB, four of them big. The slow and broken lines were made by slowing and breaking a real one.

| The line | Plain `git clone` | Waves | Better? |
|---|---|---|---|
| Good | 0.75, 0.75, 0.77 s | 1.7, 1.7, 2.0 s | **no, slower** |
| 400 KB a second: work can start | 24.2 to 24.4 s | 9.1 to 9.3 s | yes |
| 400 KB a second: all of it here | 24.2 to 24.4 s | 26.4 to 26.9 s | no, slightly slower |
| Cut partway, 3 places | nothing, 3 of 3 | whole, 3 of 3, 12.7 to 13.7 s | yes |
| Frozen partway, 3 places | nothing after 45 s, 3 of 3 | whole, 3 of 3, 26.3 to 30.6 s | yes |

- **Run by:** scripts, no model. One real Sonnet chat then used it from a plain request: 205 of 205 files, US$0.07
- **First go:** 201 calls for 201 small files took 4.1 s. One git call replaced them
- **Time per KB:** it sets what is told and it did not work as a limit. Twice the expected time left a frozen file hanging for over 30 s. What works is a look every 10 s: still growing, or not
- **Falls short:** the guess reads about twice too long. A big file that breaks starts again from nothing. Not tried on a real poor line, on Windows with GitHub, or on a huge project

**Tried and thrown away the same day:** handing a chat the big files in parts. Three chats each way all found 12 of 12 planted faults, and the parts took slightly longer and cost slightly more.

## What the live chats caught

The change passed its tests and still did nothing in a real chat. It took three goes:

| Go | What happened | What was wrong |
|---|---|---|
| 1 | 197 s, the same as before | this cloud machine ends a tool call at 60 seconds |
| 2 | 128 s, and no answer from any of the 3 chats | Claude Code puts a call in the background at 120 seconds, and the chat finished without it |
| 3 | 134 s, 3 right answers of 3 | the call now comes home at 100 seconds, and the chat collects the rest |

## What it does not show

- No run on a Windows PC with a real chat. The tests pass on Windows.
- The old and the new chats did not all run at the same time.
- One made-up project, one kind of job, three chats each way.
- A stuck Haiku now holds its place for 180 seconds, where it was 90.
- The hooks at a pull and a push are not built, so nothing here is about them.
