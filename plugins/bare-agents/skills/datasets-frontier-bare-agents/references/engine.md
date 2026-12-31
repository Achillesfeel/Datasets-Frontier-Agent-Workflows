# The engine

Loaded workers that stay up, and waves you fire at them. One background process does all of it: `scripts/engine.py`, or `frontier.py fire`, `show`, `watch` and `stop`.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/engine.py" fire "WHAT YOU WANT" --root "PROJECT" --cap-usd APPROVED_USD
python -I -B "${CLAUDE_SKILL_DIR}/scripts/engine.py" show
```

`fire` comes back at once with a wave's name. Fire the next one straight away, or get on with something else. `--wait` prints the outputs when they are ready.

## The words

| Word | What it is |
|---|---|
| Worker | One loaded model with no tools and no memory. It answers, is wiped and takes the next job |
| Slice | The few lines of a file, or the angle, that one worker gets |
| Wave | One trip through all the stages, from many drafts to about 10 outputs |
| Loop | Waves that follow one another without you |
| Gate | A script between two stages. It drops what is not true of the files, and repeats |
| Lane | A project that Prefetch holds in memory, and on the graphics card when there is one |
| Engine | The one process that holds all of this |

## The stages, and what to set at each

| Stage | What happens | Set it with |
|---|---|---|
| 1. Load | Workers start once and stay. A loaded one begins to answer in about half a second | `up`, `--wide N`, `--lanes N` |
| 2. Gather | Your commands run, files are read into memory once and cut into slices | `--run "git log -20"`, `--root`, `--files`, `--slice LINES` |
| 3. Draft | Many haikus, one slice each | the first number of `--shape` |
| 4. Gate | Places looked up in the files, repeats dropped by meaning | nothing |
| 5. Refine | Sonnets, then opuses, start as soon as a few drafts are in | the next two numbers of `--shape` |
| 6. Pick | Fable answers with numbers only. The script prints the text | `--want N`, `--lines N` |
| 7. Watch | Waves, workers, speed, money, processor, memory, disk, graphics card | `watch`, `watch --once`, `watch --json` |

## Which shape

- **A quick idea or a piece of writing:** no `--root`. Each haiku gets its own angle.
- **A look through part of a project:** `--root PROJECT --files src/`. The default shape, 30,8,3,1.
- **All of a project:** add `--loop 0`. It goes on until every slice has been read once. A slice left behind by a slow worker goes into a later wave.
- **Wide and tiny, to find small real things:** `--shape 1000,30,4,1 --slice 15`. Each worker sees 15 lines and gives one answer or none.

Ask for one small thing and say what a good output holds. "Say the input, what goes wrong and the fix" beats "review this".

## What it did, 31 December 2026

On a Linux machine with 4 processor cores, 16 GB of memory and no graphics card.

| Job | Shape | Time | Cost |
|---|---|---|---|
| Short names for a tool | 30,8,3,1 | 6 s, 8 outputs | US$0.11 |
| Jobs for a fire safety assessor, fired while a loop was running | 30,8,3,1 | 11 s, 10 outputs | US$0.17 |
| Bugs in a folder of scripts, looped | 30,8,3,1 | 16 to 25 s a wave, a new one about every 11 s | about US$0.26 a wave |
| Bugs, wide and tiny | 1000,30,4,1 | 112 s, 20 outputs | US$2.37 |

Of those last 20, two were false alarms when read against the code. About a dozen were fixed that day. An output is a good lead, not a proof.

**Replayed on real fixes.** 28 past fixes were rewound to just before each one, about 20,000 lines, and one wave of 400,40,6,1 was fired at them. A right place is the same file, within 8 lines of a line the fix changed. Random pointing would hit about 4 places. The same fault was judged by reading each hit beside the real fix.

| The middle models were told | Right place, drafts | Right place, at the end | Same fault, drafts | Same fault, at the end |
|---|---|---|---|---|
| "Most are not good enough. Drop what is wrong, vague, trivial" | 11 | 4 | 2 | 2 |
| The same, with the top of each file and more lines around each place | 10 | 8 | 3 | 3 |
| "Keep each one that could be right. Drop one only when the lines prove it wrong" | 11 | 10 | 4 | 4 |

One run each. No version lost a draft that had the same fault as the fix, so this does not show that the wording finds more of them. The softer wording does let more through, right or not. Most fixes were never drafted at all: the first stage is where the most is missed.

- **The models still think, and it cannot be switched off.** Workers run at low effort and are told to go on first instinct. `up --careful` lets them take their time: about three times slower in one trial.
- **Width is limited by memory and processor, not by the engine.** Allow 90 MB a worker. The same worker is used again and again, so 1,000 drafts went through 89 workers.
- **The graphics card** speeds up the lane and the comparing of outputs. It does not speed up the models, which run at Anthropic. No run with a card has been timed yet.
- **The first wave on a project does not wait for the lane.** It goes by plain words until the lane is up.

## Money and safety

- The engine never starts a wave that could pass `--cap-usd`. That is the total while it is up, set when it starts. Use what the user approved.
- At the first usage-limit reply it sends nothing more.
- Workers have no tools, so they cannot change anything. The slices of your files do go to the models: leave out what must stay private with `--files`.
- Its folder, `~/.frontier/engine`, holds your outputs and receipts. It stops by itself after 30 idle minutes and closes the lanes it opened.
