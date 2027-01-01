# Status

Read back on 1 January 2027. Change a line when the thing changes.

## Working checkout

- **Joined with 1.4.0.** 61 tests pass on Linux and on GitHub's Windows runs, with a stand-in for the models. Each part was also run by itself on both versions, some with real workers. [What came across, and the proof](docs/plan/2027-01-01-codex-into-claude.md)
- **The Codex handover by itself,** at `2269355`, passed on Windows. It ran all 53 tests. The suite uses a model stand-in and covers packet integrity, receipts, pipe cleanup, index freshness and long MCP reply recovery.
- **Script and evidence lookup works locally.** The shipped catalogue lists 17 scripts and resolves current and earlier worker names. It includes the three checked route comparisons. [Evidence](research/EVIDENCE.md#local-script-and-handoff-checks)
- **Named index coverage works locally.** Prefetch showed one file above the size limit. The indexed search missed it, and both the exact line read and packet returned the required marker.
- **Earlier real Loadout worker handoff.** The initial draft proof recorded at `8ae172d` used the local status and exact payload commands. Three bare workers using Loadout's Claude transport returned the checked answers, and `db.py` read back the completed run from an isolated local receipt database.
- **Skills discovered in a fresh Codex prompt preview.** `codex debug prompt-input` listed all four project skills. The nine Claude plugin skills passed metadata and local path checks. [Handover](docs/plan/2027-01-01-front-door-and-evidence.md)

## 1.6 and 1.7

- **1.7.0 is merged, and not installed anywhere yet.** All 69 tests pass on a fresh copy, and on GitHub's Linux and Windows runs. In a live chat on Linux, a message brought back a project that had been let go, in 1.3 s. Its quicker start has not been timed with a real graphics card.
- **The hook behind a push** was read back from four Windows logins in 1.6.1. In three live chats there it saw every broken push, and all three told the person.

## Earlier release evidence

- **All seventeen scripts** pass their tests on Linux and Windows, with Python 3.10 and 3.13. The tests use a stand-in for the models.
- **Installed from this repository** on four Windows logins, with all eight skills listed in a new chat.
- **With real models, on Linux:** every script. **On a Windows laptop with an NVIDIA card:** preload, burst, payload, tracers and one-shot.
- **The graphics card** indexed 1,500 pieces of code in 3.8 s on that laptop.
- **A bare worker can be given a skill:** `doers.py --skill FOLDER`. One real fix, start to finish.

## Half done

- **The full repair ladder, swarm loop and builder** lack fresh live-model proof on this Windows checkout. The stand-in tests exercise these routes.
- **The builder** has done one real job.
- **A chat reaching for it by itself** depends on the job and the words in `CLAUDE.md`. On 1 January 2027, four new chats with the same four questions about this small repository all got them right. One used tracers, 38 s, and three looked for themselves, 14 to 17 s.

## Not started

- A comparison of the builder with one chat given the same ask.
