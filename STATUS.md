# Status

## Working checkout

- **Search coverage and exact reads.** A local Prefetch fixture reported one file over the limit on the first completed scan. An exact read and packet carried its marker. The second completed scan reported zero after the file shrank, and search found the marker. [Coverage proof](research/EVIDENCE.md#checking-a-large-file)
- **Packets and partial results.** Concurrent Prefetch requests kept their own packets. A failed requested step stayed visible alongside saved output. Named ranges kept wide lines that fit the packet budget. [Prefetch and exact-range proof](research/EVIDENCE.md#keeping-each-prefetch-packet-with-its-request)
- **Timing through the normal commands.** Local checks cover startup and follow-up for Lane, command completion and continuation for Batch, and small-file readiness and later download completion for Wave. Each timing record gives the fixture and what the clock covered. [Local measurements](research/EVIDENCE.md#local-script-and-handoff-checks)
- **Apply and undo.** Local repair and resumed-build fixtures preserved edits saved after work began. Undo kept files that were changed or had no recorded application. [Apply and undo proof](research/EVIDENCE.md#undo-preserves-later-work)
- **Script and skill discovery.** The local catalogue lists 17 scripts and resolves current and earlier worker names. A fresh Codex prompt preview listed the four project skills. The nine Claude plugin skills passed metadata and local path checks. [Catalogue](research/EVIDENCE.md#look-up-the-evidence-for-a-part) · [Handover](docs/plan/2027-01-01-front-door-and-evidence.md)

The automated suite uses a stand-in for the models. [Checks by revision](https://github.com/Achillesfeel/Frontier-Loadout/pull/21/checks)

## 1.8

- **Verdicts.** Stand-in answers cover silence, doubt, both verdicts at once, votes for another version, a long answer that says nothing, changed inputs and a clear failure. None passes, and a clear pass still does. On 2 January 2027 a real judge and adversary gave their answers in the form asked for, once on a right fix and once on a planted wrong one that passed its command. The right one passed and the wrong one was sent back. How often a real run ends in "can't tell" is not known.
- **Message hook.** Measured on 2 January 2027 with invented messages, on Windows, by words only. In this small repository, 6 of 8 unseen questions brought code, where 1.7.0 managed 1. In a project of 2,620 files, 2 of 22 everyday messages still brought something they should not have.

## 1.6 and 1.7

- **The 1.7.0 release revision** passed 69 tests on a fresh checkout and in GitHub's Linux and Windows runs. In a live chat on Linux, a message brought back a project that had been let go, in 1.3 s. Its quicker start has not been timed with a real graphics card.
- **The hook behind a push** was read back from four Windows logins in 1.6.1. In three live chats there it saw every broken push, and all three told the person.

## Earlier release evidence

- **Codex handover and the 1.4.0 integration.** The Linux comparison recorded 53 tests passed on the handover at `2269355` and 61 on the joined revision at `bf69c1d`. The joined revision also ran in GitHub's Windows checks with a model stand-in. [Revision comparison](docs/plan/2027-01-01-codex-into-claude.md)
- **Live worker handoff.** At `8ae172d`, three bare workers using Loadout's Claude transport returned the checked answers. The isolated local database recorded three returns. [Handover proof](docs/plan/2027-01-01-front-door-and-evidence.md)
- **Earlier host checks.** Four Windows logins listed the eight skills from the release tested then. Linux release checks included real model runs. Earlier live Windows checks exercised preload, burst, payload, tracers and one-shot. One NVIDIA laptop indexed 1,500 pieces of code in 3.8 s.
- **Live build and skilled worker.** One builder job produced a phone app, and one skilled worker used a supplied skill to complete a fix. [Builder result](research/EVIDENCE.md#how-big-can-it-go)

## Open verification

- Fresh Windows proof with real models for the full repair ladder, swarm loop and builder. The automated suite covers these routes with stand-ins.
- A matched comparison of the builder with one chat given the same request.
- Repeated live Wave comparisons on differently sized checkouts and connections. The live Loadout pair and the local stall-and-resume fixture are recorded. [Transfer proof](research/EVIDENCE.md#staged-checkout-and-transfer-timing)
- A broader check of when chats choose a Loadout route by themselves. In the 1 January 2027 trial, four chats correctly answered the same four questions about this small repository. The chat using tracers took 38 s. The three chats that read directly took 14 to 17 s.
