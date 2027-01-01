# Stage 2: Hold

**Read the project off the drive once, keep it in memory, and answer from there.**

```text
 PROJECT on the drive
   │
   ▼
 count ───► what is there, and what is there twice
   │
   ▼
 index + embed ──► meaning worked out, on the graphics card
   │        └─ save: written as it goes, so a stop loses nothing
   ▼
 holder ──► kept in RAM     reservation: locks it, PC stays awake
   ▲
   │ asks
 bridge, bridge_batch ◄── chats and agents
   │
   └──── lane 1.x put one front door on all of this
```

It pays from the second lot of questions on. On a small project, plain word search was quicker.

## The scripts, in the order they were born

| Script | What it does | Born | Its job today | Does it help? |
|---|---|---|---|---|
| [`count.py`](../scripts/count.md) | Counts every file in a folder tree and finds identical copies, with no AI model | 2026-12-04 | files.py | thin: one or a few runs |
| [`embed.py`](../scripts/embed.md) | Turns pieces of text into number lists, fast, so they can be searched by meaning | 2026-12-04 | lane.py | thin: one or a few runs |
| [`index.py`](../scripts/index.md) | It indexes a folder by meaning once, saves it, and redoes only what changed | 2026-12-04 | lane.py | thin: one or a few runs |
| [`save.py`](../scripts/save.md) | Saves indexing progress to disk in small pieces, so a stopped build can carry on | 2026-12-04 | lane.py | thin: one or a few runs |
| [`reservation.py`](../scripts/reservation.md) | It stops other programs changing the saved index, and asks Windows to keep it in memory and the computer awake | 2026-12-04 | nothing | not tested |
| [`holder.py`](../scripts/holder.md) | Keeps a folder's index in memory, so many questions get fast answers | 2026-12-04 | lane.py | thin: one or a few runs |
| [`bridge.py`](../scripts/bridge.md) | It asks an already-running index for code, and checks a quote is really on that line | 2026-12-04 | lane.py | thin: one or a few runs |
| [`bridge_batch.py`](../scripts/bridge_batch.md) | It asks the live code index many read-only questions in one go | 2026-12-05 | lane.py; batch.py combines them in one call | thin: one or a few runs |
| [`lane.py 1.x`](../scripts/lane-1.x.md) | It held a big job's folder open, checked what agents found, and closed with one short page | 2026-12-05 | lane.py | thin: one or a few runs |
| [`index_compare.py`](../scripts/index_compare.md) | It says which files in one folder already exist in another folder or a Git copy, and lists near-copies | 2026-12-31 | files.py --against | not tested |

## What does it today

| Script | What it does |
|---|---|
| [`lane.py`](../today/lane.md) | It reads a project once, keeps it in memory, and answers questions about it |
| [`files.py`](../today/files.md) | Shows what fills a folder, and which files are the same |
| [`prefetch.py`](../today/prefetch.md) | The first call on a job: it loads the project, runs first checks and finds the code nearest your words |

## How it evolved

```text
  3 Dec  the idea            hold a folder live, so nobody reads it twice
   │
  4 Dec  count.py            what is there, without a model
   ├──►  index.py, embed.py  meaning worked out once, on the graphics card
   ├──►  save.py             kept as it goes, so a stop loses nothing
   ├──►  holder.py           kept in memory
   ├──►  bridge.py           how an agent asks it
   └──►  reservation.py      locked in memory, PC kept awake
   │
  5 Dec  bridge_batch.py     many questions in one go
         lane.py 1.x         one front door, and a page at the end
   │
 22-28   fixes: one writer for each folder, and a close that
   Dec   stops only what it opened
   │
 31 Dec  lane.py             all of it in one script
         files.py            the counting, cut down
   │
  1 Jan  two hooks           a chat opening holds the project. A message
                             brings the code it is about
```

## Each step, and why

| Date | What was made | Why | What it gained | What it cost or lost |
|---|---|---|---|---|
| 4 Dec 2026 | [`count.py`](../scripts/count.md) | walking a whole drive took too long and timed out | 320,000 files counted in 23 s, copies found in 158 s | nothing on record |
| 4 Dec | [`index.py`](../scripts/index.md), [`embed.py`](../scripts/embed.md) | find code by what it does, and never work out the same text twice | only 26% of the pieces in a big folder needed work | 32 minutes for the first index of 162,591 files |
| 4 Dec | [`save.py`](../scripts/save.md) | the owner asked for a crash-dump save | 49,579 pieces survived a hard stop | nobody measured if saving slows the work |
| 4 Dec | [`holder.py`](../scripts/holder.md) | the owner asked for it to stay warm and not shut down | 12 questions from 4.8 s to 1.2 s | 5.5 s to open. It grew from 355 lines to 1,114 |
| 4 Dec | [`reservation.py`](../scripts/reservation.md) | keep Windows from pushing it out of memory | not measured | dropped, and never tested |
| 4 and 5 Dec | [`bridge.py`](../scripts/bridge.md), [`bridge_batch.py`](../scripts/bridge_batch.md) | let agents ask the held copy, many things at once | 60 checks from 7.5 s to 0.26 s | one trial was quicker and cost more: 47 to 61 cents |
| 5 Dec | [`lane.py 1.x`](../scripts/lane-1.x.md) | one front door for a big run | 202 of 235 reader lines checked before a judge saw them | 1,772 lines at its biggest, and most of the faults |
| 31 Dec | [`lane.py`](../today/lane.md) | one script that does the lot | 327 lines | the quote check, and the list of what changed |
| 1 Jan 2027 | two hooks | a chat should not have to remember it | see the trial below | the limits below |

## The choices

| The choice | What was picked | Why | What was passed over | What would change it |
|---|---|---|---|---|
| Hold it, or read it each time? | hold it | it pays from the second lot of questions | reading again each time | one short question on a small project |
| Words, or meaning? | words first, meaning added where a model is set up | with code ahead of tests and docs, words alone put the faulty line in front 48 times of 54. A small model added one | meaning by itself | the test on the owner's own past jobs, which was not finished |
| Graphics card, or processor? | whichever is quicker when it loads | the card was about 20 times quicker on 1 January | the processor | a card that is busy with something else |
| How long to hold it? | 45 quiet minutes | no reason is on record | holding it until the PC needs the memory | see "What is wrong today" |
| Lock it in memory? | no | nobody measured a gain | `reservation.py` | seeing it pushed out of memory |

## The stats

The cards hold the rest. These are the ones that settle something.

| What | Without | With | Tested on | Run by | Verdict |
|---|---|---|---|---|---|
| Held, not loaded again | 4.8 s | 1.2 s | 12 questions, 58 files, 3 rounds | a script | thin |
| The same, by plain words | | 0.15 s | the same 12 questions | a script | thin |
| Code put first, words alone | 37 of 54 | 48 of 54 | real bug reports | a script | strong, by the evidence page |
| A small model added to that | 48 of 54 | 49 of 54 | the same | a script | almost no gain |
| Only a commit title to go on | 83 of 197 files, 2 s | 102 of 197, 24 s | 48 past commits, 4 projects | a script | meaning finds more when the words are vague |
| A shared index for a few jobs | 179 s | 127 s, and 382 s to build it | 3 questions, 100 MB of code | Codex agents | slower over all, and marked lower |

## Tried again, 1 January 2027

[Everything that was run](../trials/2027-01-01-hold/README.md).

**Does it help a chat?** Eight questions about a project of 5,950 files, three times each, to new Sonnet chats.

| | Right | Look-ups a question | Cost of all 24 | Middle time |
|---|---|---|---|---|
| Loadout, with its hooks | 24 of 24 | 1.6 | US$0.71 | 4.3 s |
| Loadout, hooks off | 23 of 24 | 2.8 | US$1.09 | 5.5 s |
| No Loadout | 24 of 24 | 2.7 | US$1.10 | 5.0 s |

So the hooks save about four look-ups in ten and a third of the cost. They did not make the answers better: all three were nearly perfect.

**On the owner's PC,** a project of 403 files, run once:

| | Word search ready | Meaning ready |
|---|---|---|
| No model | 0.4 s | |
| Graphics card | **13.3 s** | 25.1 s |
| Processor | 12.4 s | stopped after 150 s, a little over half done |

- **Verdict:** thin. One big project, eight questions, one model, and one run on the PC

## What is wrong today

1. **The model holds up the words.** It loads before any file is read. So word search takes 13 s to be ready when it could take under one.
2. **After 45 quiet minutes it is gone, and a message does not bring it back.** The hook says nothing, and the chat is not told. A tried fix brings it back inside the same message, in 1.3 s, on a project of 5,940 files. That was on Linux with no model. On the PC it needs the first one fixed as well.
3. **The card is chosen once.** If the card is over 40% busy when a project loads, the processor does that project until it is let go. Read in the code, and not seen happening.

## Not settled yet

- **Does meaning find more than words in the owner's own projects?** The test was stopped before it gave an answer.
- Whether loading the files first gives the quick start on the PC. It was written and sent there, and no result was read.
- Bringing back the quote check. It is already stage 4 of [the plan](../../../docs/plan/2027-01-01-wiring.md).

[Back to the map](../THE-MAP.md)
