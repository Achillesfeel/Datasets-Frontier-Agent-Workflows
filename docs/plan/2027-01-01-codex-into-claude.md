# What came across from Codex, and the proof

Done on 1 January 2027, in draft pull request 17. Nothing here is merged or installed.

**The revisions:** `main` is `0cfce33`, version 1.4.0. `draft` is `2269355`, the Codex handover. `joined` is `bf69c1d`, the two together. Everything ran on Linux in the cloud unless it says otherwise.

## Each part by itself

| Part | What was run | On `main` | On `joined` |
|---|---|---|---|
| A receipt that cannot be written, `send.py` | the local receipt database was damaged, then one job | **fail**: a crash, and no word of where the answer is | pass: says where the answer is |
| The same, `trace.py` | the same | **fail**: the answer came, then "the crew did not answer" | pass: the answer, then "receipt failed" |
| A failed command in the helper | `burst` with a command that exits 3 | **fail**: not marked as an error | pass |
| A repair that did not pass, in the helper | `fix` with a check that cannot pass | **fail**: not marked as an error | pass, with the saved folder in the reply |
| A file too big for the index | a marker in a file of 1,040,139 bytes | search says "nowhere", and nothing says why | search still misses it. `coverage` says `excluded-by-size`, and preload counts it |
| The same file by name | `lane.py read`, `pack.py` | pass | pass |
| Script lookup | `db.py --script tracers` | not there | pass: `trace.py`, its current skill and its evidence |
| Exact packet | `codex_local.py payload` on two files, one too big, one untracked | not there | pass: two files, and both others refused |
| A batch still going | the helper, with exit code 3 from `batch.py` | pass | pass, after a fix. The draft by itself would have called it an error |
| Every test | `python -B -m pytest -q tests` | 41 passed | 61 passed. The draft by itself: 53 |

## Do chats pick the right part?

Real Sonnet chats, everyday requests. Counted by the first move unless it says otherwise.

| Request | `main` | `draft` | `joined` |
|---|---|---|---|
| "fire off 50 agents", within three moves | 4 of 4 | not run | 4 of 4, after its own words went first. Before that, 0 of 4 by the first move |
| "read all the inspection notes", within three moves | 3 of 4 sent a swarm | not run | 4 of 4 read them directly |
| "pack up flow_ok for a mate" | 8 of 8 | 3 of 3 | 8 of 8, after one more phrase |
| "get a worker to write the tests", "cheapest first", "send 3 workers to each have a go" | 9 of 9 | 9 of 9 | 9 of 9 |
| "run the lint, the types check and git status" | 0 of 3 used `burst` | 0 of 3 | 0 of 3 |
| Several questions about a small project | 0 of 3 used `ask` | 0 of 3 | 0 of 3 |

**A pile of 120 reports with 20 faults in them, each fault in its own words.** Three chats each:

| | Found | Wrong | Time | The chat | Workers |
|---|---|---|---|---|---|
| `main` | 20, 20, 20 | 0 | 29, 37, 42 s | US$0.13 each | about US$0.43 in two of the three |
| `draft` | 20, 20, 20 | 0 | 24, 28, 28 s | US$0.10 to 0.12 | none |

So the draft's choice holds here: a pile a chat can read in a few calls does not need workers. An earlier record has a chat missing facts in 366 reports, so where it turns over is between those, and is not known.

## Where a second step helped

- **Search, then an exact read, then a packet, then a worker:** the marker that search could not see came back right from a real worker.
- **Trace by itself:** the caller, the line and the argument, in 4 s. Nothing more was needed.
- **Workers on the pile:** no gain at this size.

## Changed on the way in

- **Shutdown.** The draft waited up to 2 seconds for workers that had already answered. Forty workers: 11.3 to 13.3 s against 10.3 to 11.0 s. It now ends them at once: 10.7 to 11.6 s against 10.7 to 13.7 s, and none were left running.
- **Two pages do their first step as they load,** as on `main`. That line only works in Claude Code.
- **Kept from `main`:** workers run as long as they keep talking, the call that comes home at 100 seconds, `wave.py`, and the plugin's own time limit.

## Still open

- No real chat on a Windows PC with the joined version. GitHub's Windows runs use a stand-in for the models.
- The four Codex skills were not run in Codex from here. Their commands were.
- `burst` is not reached for when a chat can put three commands in one line by itself. Whether that matters was not measured.
- An exact search now looks over the project first, every time. On a project of 72,775 files that look took about 0.7 s on `main`. It was not timed on `joined`.
