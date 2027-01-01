# Short requests, script results and evidence

**What this is for** Take the hard routing rules out of the Loadout front doors. Use short requests to show what each script can do on its own. Connect the documentation and evidence so later work can test which parts are worth chaining.

## What is in the checkout

- [Pick the next step](../../README.md#pick-the-next-step) uses short example requests and the result each route brings back.
- [Architecture](../ARCHITECTURE.md) shows input, output, prerequisites and current callers for each of the 15 scripts. [Codex entry points](../codex-entry-points.md) show where the native routes differ.
- The helper descriptions, skill descriptions and Prefetch status use those choices. Loading or a large file count can change how much context is available. Neither chooses a worker by itself.
- [Evidence](../../research/EVIDENCE.md#look-up-the-evidence-for-a-part) gives working, read-only commands for looking up a script or past finding.

## Local work completed

- [x] **Make the live script list findable.** All 15 current scripts can be looked up by name. The recorded earlier names find the current scripts and keep their history. The shipped catalogue updater can be run twice with an identical result.
- [x] **Connect a short request to the evidence.** The definition, exact packet and large-file cases have source-backed findings in the evidence page and the shipped database.
- [x] **Compare where a second step helps.** The known source worked by itself. The unknown location benefited from search. The larger file needed a named read and packet to get the line past the index omission. [Results and conditions](../../research/EVIDENCE.md#local-script-and-handoff-checks)
- [x] **Run the handoff here with real workers.** A Codex local status and exact payload identified their source revision. Three concurrent Loadout bare workers returned the expected code key, current skill name and large-file marker. The isolated database recorded `3 of 3 answered`.
- [x] **Check native skill discovery.** A fresh `codex debug prompt-input` from the checkout listed preload, payload, workers and evidence.
- [x] **Run the integrated Windows suite.** `python -B -m pytest -q -p no:cacheprovider --tb=short tests` returned 38 passed in 115.65 s on Python 3.12.10, using a stand-in for models.

The earlier Windows failures are recorded in the [baseline](2027-01-01-codex-loadout-review.md#checks-run-for-this-review). The [checkout status](../../STATUS.md#working-checkout) tracks what has been verified since.

## Three examples to start with

| The short request | Try on its own | Add another part when it helps | Evidence to keep |
|---|---|---|---|
| “Where is the late fee set?” | Read a known path, or `lane.py ask` with an open lane if the place is unknown | Use `trace.py` when the answer needs evidence about callers, tests or several independent questions | The correct definition and source line, or what the search did not cover |
| “Pack this for the next chat.” | `pack.py` with a named file or range for a concrete packet | Add a warm-index lookup if a location needs finding. Add `send.py` if the request also needs a worker's return | The requested input arrived, and any missing section or private material was handled explicitly |
| “Did we get the larger files?” | Check the file inventory against the requested paths. On a named text file, read the relevant range directly | Compare discovery through the index, then verify that a packet or return actually carries the needed evidence when the task uses it | The required path and line, the phase it reached, and any deferred or skipped inputs |

Use these as examples of intent. “Check it” could mean inspect a file, run a known test or reproduce a reported failure. The surrounding request decides which is useful.

## Handover for Claude

1. **Start from the actual route on this branch.** [Architecture](../ARCHITECTURE.md) lists each script's inputs, results and existing callers. The [front door](../../README.md#pick-the-next-step), plugin skill descriptions and MCP startup text show the routing language. The [Codex entry points](../codex-entry-points.md) identify the native commands.
2. **Read the data wiring before copying the prose.** `scripts` owns role and example text. `script_links` joins script filenames to current skills, earlier names and finding titles. `everything` supports full-text lookup. The local receipt database is separate and can be set with `FRONTIER_RUNS_DB`. [Database reader](../../plugins/frontier-loadout/scripts/db.py) · [Catalogue updater](../../tools/update_script_catalogue.py)
3. **Carry the checks over by outcome.** Re-run the short requests against the route in the target checkout. For a larger file, check inventory, searchable coverage, exact extraction and the packet or worker return as distinct steps. Compare elapsed time only with the required answer present. [Local evidence](../../research/EVIDENCE.md#local-script-and-handoff-checks) · [Coverage test](../../tests/test_it_works.py)

The draft is a reference for adapting those parts to Claude's newer work. Choose a default chain later, after a real task shows that its extra handoff helps.
