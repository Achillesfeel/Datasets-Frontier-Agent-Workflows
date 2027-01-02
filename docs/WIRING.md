# Wiring drawings

![Three ways in. Claude Code tools and hooks, Codex project skills, or a direct script call. Choose from eight independent routes: Run, Hold, Pack, Send, Check, Build, Track and Remind or fetch.](diagrams/overview.png)

Choose a stage by the result you need. Run can end with command output, Hold with a source range, and Pack with a handoff to a person or a chat. For a longer job, a search can supply a range to the packer, and a packet can supply evidence to a worker. Check the worker's return before using it.

[Short requests and results](../README.md#pick-the-next-step) · [Script contracts](ARCHITECTURE.md#script-contracts) · [Codex commands](codex-entry-points.md) · [Local speed checks](../research/EVIDENCE.md#local-script-and-handoff-checks)

| If you need | Route |
| --- | --- |
| Several reads, checks or GitHub results | [Run](#run) |
| Checkout state, a warm search or an exact read | [Hold](#hold) |
| Selected context to hand off | [Pack](#pack) |
| A worker's answer, draft or edits | [Send](#send) |
| Source or a command that supports the return | [Check](#check) |
| Reviewed files from a multi-piece brief | [Build](#build) |
| An example, measurement or recent receipt | [Track](#track) |
| Context from a host event or when you ask | [Remind or fetch](#remind-or-fetch) |

## Run

![Commands and known paths go to batch.py. GitHub lookups go to gh.py and staged checkout downloads go to wave.py. Output includes results and failures.](diagrams/run.png)

- [batch.py](../plugins/frontier-loadout/scripts/batch.py) runs independent commands, ordered steps or successive waves. It also reads named files with line numbers.
- [gh.py](../plugins/frontier-loadout/scripts/gh.py) returns GitHub data or a pull request table. [wave.py](../plugins/frontier-loadout/scripts/wave.py) reports when the small files are ready, then returns the result of the full checkout. [Transfer timing](../research/EVIDENCE.md#staged-checkout-and-transfer-timing)
- From this checkout, `python -B plugins/frontier-loadout/scripts/batch.py --require-reads --read LICENSE` returns the licence with line numbers.

## Hold

![An open lane answers search or reports coverage. A known range can be read directly. Prefetch combines checkout and index status with any requested reads, commands and packet.](diagrams/hold.png)

- [lane.py](../plugins/frontier-loadout/scripts/lane.py) opens a checkout for repeated search. Use `coverage` for a named file, or read known lines directly. A size exclusion affects search coverage. An exact read can still use the file.
- [prefetch.py](../plugins/frontier-loadout/scripts/prefetch.py) combines checkout status, index readiness and any requested search, reads or commands. With `--out`, it saves available context and still reports failures in requested work. For folder sizes or a copy comparison, use [files.py](../plugins/frontier-loadout/scripts/files.py).
- From this checkout, `python -B tools/codex_local.py status .` reports the revision and whether the working tree is clean. [Coverage and exact reads](../research/EVIDENCE.md#checking-a-large-file)

## Pack

![Named tracked files yield a JSON payload. Named ranges or globs yield packets with numbered source. A source question can use an open lane to locate excerpts for a packet.](diagrams/pack.png)

- [codex_local.py payload](../tools/codex_local.py) assembles selected tracked file text with the checkout revision. [pack.py](../plugins/frontier-loadout/scripts/pack.py) handles named ranges, globs and searches against an open lane. Give the recipient the packet and the original ask.
- From this checkout, `python -B tools/codex_local.py payload . LICENSE` prints a JSON payload. For lines 1–8 with source numbering, use `python -B plugins/frontier-loadout/scripts/pack.py . LICENSE:1-8 --out licence-packet.md`. [Packet examples and limits](codex-entry-points.md#search-coverage-and-larger-files)

## Send

![Packet drafts go through send.py. Source questions go through trace.py. Work in assigned folders goes through doers.py. These scripts use Claude Code and return results for review.](diagrams/send.png)

- [send.py](../plugins/frontier-loadout/scripts/send.py) passes packets to bare workers and collects returns. [trace.py](../plugins/frontier-loadout/scripts/trace.py) asks workers to trace questions to source. Both use [crew.py](../plugins/frontier-loadout/scripts/crew.py).
- [doers.py](../plugins/frontier-loadout/scripts/doers.py) directly launches Claude Code to work in assigned folders with optional packets or skills. The [Codex worker skill](../.agents/skills/frontier-codex-workers/SKILL.md) also describes sending a bounded job to a Codex subagent or the local Codex CLI.

## Check

![Check a finding against the named source. Run the supplied check against a candidate in a copy. A stopped round can carry its best result into a later run.](diagrams/check.png)

- [loop.py](../plugins/frontier-loadout/scripts/loop.py) can check sources against the attached checkout and apply a candidate in a copy for the supplied check. The run folder records what passed and what remains open. Read the cited context to verify a claim and the command output to verify what the check exercised. [Checked rounds](ARCHITECTURE.md#checked-worker-rounds)

## Build

![A brief enters build.py, which splits work, checks pieces and joins what is ready. Review feeds open problems back into the build. The returned files and records can be reviewed before any apply or merge.](diagrams/build.png)

- [build.py](../plugins/frontier-loadout/scripts/build.py) takes a brief for a multi-piece job and can use a check command. It returns staged files, review and progress records. It calls [loop.py](../plugins/frontier-loadout/scripts/loop.py) for checked rounds. Applying the result is a separate command. [Status and proof](../STATUS.md)

## Track

![Query the shipped catalogue for a current example or past evidence. Query the local database for recent receipts from your own runs.](diagrams/track.png)

- [db.py](../plugins/frontier-loadout/scripts/db.py) looks up shipped examples and past research. From this checkout, `python -B plugins/frontier-loadout/scripts/db.py --script pack.py` shows the current route and linked evidence. `db.py --runs` reads recent receipts from the local runs database when it exists. [Read the evidence](../research/EVIDENCE.md#look-up-the-evidence-for-a-part)

## Remind or fetch

![Claude Code plugin events warm the checkout, look up prompt context and watch a push. Codex project skills call the same kinds of local reads and lookups when selected.](diagrams/remind-or-fetch.png)

- The installed Claude Code plugin registers a session and prompt route through [hook.py](../plugins/frontier-loadout/scripts/hook.py), plus a post-push route through [pushed.py](../plugins/frontier-loadout/scripts/pushed.py). The possible results are checkout warm-up, matching source, or reports of failed checks after a push. [Registered events](../plugins/frontier-loadout/hooks/hooks.json)
- The Codex checkout provides [project skills and explicit commands](codex-entry-points.md#host-setup-and-hooks) for equivalents such as checkout status, source search and packets. Codex hooks, if configured, are part of the host setup.

The editable sources are next to the images in [diagrams](diagrams/). To refresh an image after editing its source, export the SVG at its original size as a PNG. For example, `inkscape docs/diagrams/run.svg --export-filename=docs/diagrams/run.png`.
