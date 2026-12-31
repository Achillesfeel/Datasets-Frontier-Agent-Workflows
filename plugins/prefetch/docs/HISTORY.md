# How Prefetch learnt what to fetch

A bug report says a limit is wrong. If it names the line, Claude Code can read it directly. If it gives only the symptom, a reader has to find the code, work out who calls it and find a test that exercises it. A second reader can end up paying for the same search all over again.

Prefetch gathers that evidence once and puts it in a small file called a packet. Reusing it raised a harder question. **What can a reader trust when a file changes, an index falls behind or a second attempt fails?**

[Current skill](../skills/datasets-frontier-prefetch/SKILL.md) · [Release notes](../CHANGELOG.md) · [Recorded measurements](../benchmarks/README.md)

Prefetch now lives in the [combined repository](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows), in `plugins/prefetch`. Older commit ids and release numbers such as #26 belong to the earlier standalone repository, `Datasets-Frontier-Prefetch`. Its commits up to 1.15.0 (`c1da3da`) are also in the combined history. Where a later one is named, the link goes to the matching file here.

## From Bash to the first public release

The maintainer remembers staging Bash commands so their results would be ready when a reader needed them. The Claude Boost and Codex Boost experiments explored repeated reads and the cost of starting tools. The maintainer recalls a possible September start, but the surviving Git record gives no date for those experiments. [The earlier account](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/84c41325d40e154b2d7dc6414cae38fa00d1628d/docs/architecture.md#L3-L5) records the same uncertainty.

**28 November 2026** is the first public release date in the [preserved notes](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/759cb3079c9d4ded275829e9aa9355999ff26b25/CHANGELOG.md#L566-L580). Version 1.0.0 batched read-only GitHub requests. Each request could have its own filter, and a batch could page through results, retry within limits and return completed rows as it went. A local Git recipe avoided going online for commit subjects already on disk.

The public catalogue of the predecessor, an older repository named `prefetch` that came before the earlier standalone one, records the first commit as `c8bee4db800ac49fbe20ac3479dc25ea14c050d3` and 1.0.1 as `76419424` later that day. Version 1.0.1 listed Bare Agents in the same marketplace. Prefetch gathers evidence for Claude Code. Running another reader is a separate decision.

## December 2026 · From a file name to a symptom

On 4 and 5 December the [original releases](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/759cb3079c9d4ded275829e9aa9355999ff26b25/CHANGELOG.md#L507-L564) tackled three different starting points.

| What the reader knew | What changed |
|---|---|
| A path or line | **1.2.0** packed numbered source lines and nearby tests. A separate folder packet showed the tree, file sizes and as much text as would fit. |
| Only the symptom | **1.3.0** ranked code by keywords and optionally by meaning. It could prepare a wider packet during the same search. |
| Several questions about one tree | **1.4.0** counted likely copies, saved an index to disk and kept it available in RAM. **1.5.0** released the idle graphics card. **1.6.0** grouped opening, checking, comparing and closing into a lane. **1.7.0** made combining the two local models the default when both were installed. Version 1.3.0 already supported explicit merging. |

An early recommendation to use bigger batches on the graphics card lasted one release. Measuring again on the same card favoured the smallest batch. Later [tuning results](../skills/datasets-frontier-prefetch/references/live-directory.md#tune-the-index) explained why a fixed rule was unreliable. On one laptop the fastest budget was 4,096 tokens for short chunks and 8,192 for 512-token chunks. The largest budget was slowest at every length tested.

### When the right search matters more than another model

The 1.3 trial stripped file names from 54 bug reports. At 24,000 bytes, keywords put the faulty line in 33 packets. Adding two models raised that to 47. A reader then named the right file and line in 31 and 45 cases respectively.

On 24 December the same reports were tried on a **rebuilt source tree**. Preferring implementation files with `--code-first` raised keyword hits from 37 to 48. Adding a small model with that setting enabled raised the count to 49. Compare methods within each [source snapshot](../skills/datasets-frontier-prefetch/references/meaning-packets.md#what-ranking-found). A hit measures what the packet contained. The reader can still draw the wrong conclusion.

### Trace the earlier code

The predecessor catalogue first lists `prefetch.py` at `c8bee4db`. On 4 December, `50883da8` added the code and folder packets, `2f887871` added meaning search and `775845fd` added counting, indexing, the holder and the bridge. On 5 December, `41fe95f3` added the lane command. These identifiers trace the earlier tree. See the release notes linked above for material available from this clone.

## What survived the move

The Git history of the earlier standalone repository starts on 22 December with **1.9.0** at `23e6f32`. That commit preserved the [earlier changelog](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/23e6f32ea01d349456c3c90f45da558352bcecb5/CHANGELOG.md#L13-L94), the MIT licence and the command names. Version 1.9.1 moved the skill from `skills/prefetch` to `skills/datasets-frontier-prefetch` at `70ccd21`.

The predecessor’s public catalogue lists **29 commits and 68 files**. Of those commits, 28 were on `main` and one belonged to an unmerged pull request. The 1.7.0 release notes are dated 5 December 2026. Two later merges brought the predecessor to `aa5040fb8cb668f6bb3499e2491892052063fe65` on **21 December**. That is the revision named in the import and the benchmark.

The catalogue gives us dates and identifiers. Neither the earlier standalone repository nor the combined history contains that earlier commit. The original code and test runs remain unverified. The 1.4.0 notes, for example, count 101 offline tests and explicitly exclude the index, holder and bridge from that suite.

The [twelve questions](../benchmarks/questions.py) and [nine timing records](../benchmarks/observations.json) survived. They measure 1.9.0 searching 58 text files from 1.7.0. Each method ran three times.

| Method | Median for 12 questions | Expected line at 8 kB | At 24 kB |
|---|---:|---:|---:|
| Keywords | 0.151 s | 9/12 | 11/12 |
| Reload the model and index | 4.800 s | 9/12 | 11/12 |
| Reuse the index in RAM | 1.215 s | 10/12 | 11/12 |

Opening the index once took 5.525 seconds. At those medians, two batches took 7.955 seconds with reuse and 9.600 seconds with reloading. Keywords remained fastest on this small tree. You can recalculate those figures here. Repeating the experiment requires the original input.

A [separate reader trial](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/84c41325d40e154b2d7dc6414cae38fa00d1628d/docs/evidence.md#what-a-warm-lane-bought) shows why setup time matters. Across three paired tasks, readers using an already open index took 126.569 seconds in total. Readers building their own took 179.303 seconds. Building and opening the shared index from scratch would bring its total to 511.826 seconds. Both reviewers scored the faster group lower overall. Those readers used the Python scripts outside Claude Code. With one comparison per task, the result tells us little about how often a faster answer will be a better one.

## What broke when the work was reused

### A correct quote could go stale

In 1.9.1 an edit could preserve both file size and modification time. The index missed the edit and could still confirm the old words. Version 1.9.2 (`a88b837`) changed confirmation to read the current file. The [regression test](../tests/test_holder.py), `test_confirm_uses_disk_when_metadata_is_preserved`, changes `limit = 10` to `limit = 20`, restores the timestamp and requires the new quote to pass and the old one to fail. Search can still miss that edit.

### A saved index could lose work

Version 1.10.0 changed the order of writes. The index must record where it saved the vectors before marking the file complete. A [failed-save test](../tests/test_save.py), `test_a_failed_manifest_write_is_retried_before_records_in_add_file`, keeps the manifest busy while 250 more files arrive, then checks the reopened index. Version 1.11.0 allowed only one writer per index. Version 1.12.2 preserved the old index when a missing drive made the project look empty.

The [detailed 1.10.0 notes](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/759cb3079c9d4ded275829e9aa9355999ff26b25/CHANGELOG.md#L370-L480) also explain two speed gains. Removing repeated scans cut the time to report 5,000 identical copies in one folder from 7.1 seconds to 0.14. Trimming a packet with 1,000 matching tests fell from 3.6 seconds to 0.02. These are timings for individual operations. The notes omit the original fixtures and repeat counts.

### Closing a lane could affect another job

A lane records the project and the process holding its index in RAM. Version 1.13.1 could clear a notice after confirming the process had ended. Version 1.14.0 tightened ownership and protected the closing page. Version 1.15.0 locked opening and closing, and checked ownership before querying the holder too.

Two tests pin down the change. One [refuses to stop a holder belonging to another job](../tests/test_lane.py) (`test_a_holder_this_lanes_open_did_not_start_is_not_stopped`). Another [checks the original bytes](../tests/test_lane.py) after a project file is refused as the closing page (`test_a_page_that_is_a_file_of_the_project_is_refused_and_left_alone`). An exit code of 7 can mean the lane closed but the comparison failed. [Read the returned state](../skills/datasets-frontier-prefetch/references/live-directory.md#when-something-fails) before trying again.

## How much of a job fits in one packet?

Version 1.12.0 (`15ee416`) added `--for slice` and `--for job`. To test them, the team took 48 changes across four repositories, named one changed line and built a packet from the preceding commit. The question was how many **other files** the packet anticipated.

| Packet | Other changed files found |
|---|---:|
| Original | 31 of 149 |
| Slice with callers and tests | 44 of 149 |
| Job with documentation and history | 74 of 149 |
| Wider job packet | 80 of 149 |

Even the wider packet missed 69 files. With only a commit title, the comparison included the named file too. Keywords found 83 of 197 files in about 2 seconds per change at the median. Meaning search found 102 in about 24 seconds. [The replay notes](../skills/datasets-frontier-prefetch/references/packets.md#a-head-start-on-a-job) explain the different totals. Some original repositories are private. Version 1.13.2 added [replay on your own history](../benchmarks/README.md#replay-your-own-commits).

The documentation lagged behind the code. A docs-only pull request, #3 of the earlier standalone repository (`4bebf07`), restored operating guidance that an earlier tidy had removed from the skill page and the reference guides. Version 1.12.1 brought the two routes into the other guides. Version 1.13.0 restored advice on sizing packets and dividing a read into two passes. When `1da0859` shortened the changelog, the full earlier notes remained in Git at `759cb307`.

## The handoff in 1.15.2

[Standalone 1.15.1](../CHANGELOG.md#1151) (`ec7c442` in the earlier standalone repository) recorded the recovered single-answer receipt rule in release #26. Version 1.15.2 keeps that work alongside the paired changes.

The [combined repository](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/84c41325d40e154b2d7dc6414cae38fa00d1628d/docs/architecture.md#source-history), then called the paired repository, took Prefetch 1.15.0 from `c1da3da`. The standalone guide then gained a [receipt rule](../skills/datasets-frontier-prefetch/references/full-guide.md#everything-for-one-job) at `4e1a97c` in the earlier standalone repository. Version 1.15.2 brings that rule together with the [Claude Code paths](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/84c41325d40e154b2d7dc6414cae38fa00d1628d/plugins/prefetch/skills/datasets-frontier-prefetch/SKILL.md#L10-L26) and separates two kinds of second pass.

- **One job or slice.** A reader can request missing evidence with a structured `needs_context` reply. Keep an answer that Bare Agents’ `run_oneshot.py` wrote in its original folder. For that answer, use `--missing-from` once if the latest matching receipt in `results.jsonl` records success and an accepted contract. Check the recorded digest when present. An older receipt with only a name and byte count cannot establish that the text is unchanged. [Standalone human replies and recovered answers](../skills/datasets-frontier-prefetch/references/packets.md#a-head-start-on-a-job) have separate checks.
- **Grouped questions.** The reader returns an array. Use the skill’s `scripts/questions.py check` against the original packets and project. Use the checked result with `--retry` to pack the questions still missing evidence. [The grouped retry instructions](../skills/datasets-frontier-prefetch/references/meaning-packets.md#grouped-questions) keep this separate from the single-answer contract.

A [changed single answer](../tests/test_around.py) (`test_an_answer_its_run_accepted_widens_and_a_changed_or_failed_one_does_not`) and a [failed group retry](../tests/test_questions.py) (`test_a_rerun_of_the_same_input_is_taken_and_the_last_attempt_decides`) both invalidate earlier success. A wider packet grants no authority to launch another reader.

In Claude Code, resolve scripts from `${CLAUDE_SKILL_DIR}` or the folder holding this skill’s `SKILL.md`. In the earlier standalone repository, or a copy of `plugins/prefetch` alone, that folder is `skills/datasets-frontier-prefetch`. In a checkout of the combined repository it is `plugins/prefetch/skills/datasets-frontier-prefetch`. For a Bare Agents workflow, give its `prefetch` field the absolute path to this installation’s `scripts/job_packet.py`. The target project and private output directory stay separate.

## Trace the evidence

The [shared measurements](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/84c41325d40e154b2d7dc6414cae38fa00d1628d/benchmarks/results.json) at `84c4132` collect the historical results. Look up `retrieval` for the nine timings, `localisation` for bug reports and commit replay, and `prefetch-timings` for individual operations. The [table guide](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/84c41325d40e154b2d7dc6414cae38fa00d1628d/benchmarks/README.md) identifies which results can be recounted. These entries describe the same runs reported here. Count them once.

## After 1.15.2

### Two repositories, one set of scripts

The combined import `ea562de` on 30 December 2026 brought in Prefetch 1.15.0. For the next day both repositories released under the same version numbers. Versions 1.15.1 and 1.15.2 describe different documentation work in each. The [changelog](../CHANGELOG.md) keeps both accounts, labelled by repository. No script changed in 1.15.1, 1.15.2 or 1.15.3 in either place.

| Version | Earlier standalone repository | Combined repository |
|---|---|---|
| 1.15.1 | `ec7c442` | `84c4132` |
| 1.15.2 | `b23a69b`, merged with the recovered 1.15.1 at `d8f963d` | `a6b5de6` |
| 1.15.3 | `deda53b` | `17d1493` |
| 1.15.4, unreleased | `e651506` | `b54fc72` |

**1.15.3** kept grouped check output in the private job folder. It also clarified refresh timing and the limits of the historical reader comparison.

### A digest check that had nothing to read

Prefetch 1.15.0 already checked receipts for the digest of the prompt and the answer. No Bare Agents release wrote those fields, so the check fell back to the answer's name and an answer edited after its run passed. Bare Agents 2.8.13 is the first release to write them. In **1.15.4**, `questions.py check` says which way it matched each job: `digests`, `name only` or `mixed`. The route is chosen for each batch, so a job begun with an earlier launcher stays readable after one batch is run again.

This has a cost. The new receipts name the folder the run used, so `check` refuses a job folder that was moved or copied after its run. Run `check` before moving it.

A comment in [`tests/test_questions.py`](../tests/test_questions.py) names "Bare Agents from a89d57b". That commit is in none of the three repositories: the two earlier standalone ones and the combined one. It was work written and never published. Bare Agents 2.8.13 replaced it.

### Lessons lost in a rewrite

The 1.15.2 rewrite dropped working instructions from the guides. They include fetching before starting work, running heavy text ranking on the graphics card, keeping one lane per tree and stopping after one wider packet. Version 1.15.4 put them back. A [test](../tests/test_docs.py) now pins the key lines, so a rewrite that drops one fails. The holder also starts its worker with `-B`, so a held lane no longer writes `__pycache__` into the skill folder.

On 31 December 2026 the chain in Bare Agents' complete loop was rehearsed once over a held Prefetch lane, with a stand-in launcher and no model. [The trial records](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/benchmarks/trials/2026-12-31-loop/README.md) hold that run, with its limits.

### One home

Prefetch is now developed in the combined repository. At the move, the scripts were byte for byte the same as those at the tip of the earlier standalone repository (`d0e8a08`). This history, the [contributor notes](../.claude/CLAUDE.md) and the standalone changelog accounts came across. The earlier repositories are being absorbed into the owner's private archive. [The handover contract](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/architecture.md#the-handover-contract) states what passes between the two plugins. [Where the earlier repositories went](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/architecture.md#where-the-earlier-repositories-went) and the [provenance record](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/provenance.md) trace the rest. The measurement links above are pinned to earlier commits. The current evidence page lists what this history reports under [Reported in the earlier histories](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/evidence.md#reported-in-the-earlier-histories).

### What the early cuts took, and 1.16.0 put back

A search of every earlier history on 31 December 2026 listed what users could once do and no longer could. Most of it went on 4 December 2026.

- **Whole-tree chunking and exact line ranges.** Bare Agents carried `chunk_packets.py` and a call-graph slicer from 27 November. Both were cut on 4 December with the note that packets come from Prefetch, sized in bytes. Prefetch had no equal: a folder packet shows only the start of each file. Version 1.16.0 adds `chunk_packets.py` to Prefetch, and `packet.py` takes `path:START-END` in a brief.
- **Slices more than one hop out.** The cut slicer followed callers and callees to a chosen depth on a parsed graph. `packet.py --for` now takes `--depth` up to 4. It matches by name, so it is a weaker tool than the old graph and says so in the packet. The path between two symbols and the entry-point mode are not in Prefetch. Bare Agents 2.9.0 brings the old slicer back with both.
- **`index.py query`.** A one-command search of a saved index was added and cut on the same day, 4 December, as unused. After that every search needed a running holder. It is back, reading today's index layout.
- **Commands that paste from any folder.** The 1.9.0 rewrite of 22 December made the GitHub guide's commands relative to the skill folder, and 1.10.0 dropped the quota check a day later. The commit-subjects recipe went missing between them. The guides and the skill page carry them again. The evals folder lost its instructions on 4 December and has a README and an offline test again.
- **Command staging.** The maintainer recalls Prefetch beginning as Bash commands run ahead of time. No script in any history ran a command: `packet.py --command` only copies the text. `stage.py` is new in 1.16.0 and does it, with the warnings its guide gives. It runs independent reads in parallel or known steps in order.
- **Batching local work.** The guide and its two helpers come from the Claude Boost tooling of November 2026, under their original MIT notice. Their code now lives in `stage.py`, and the two helper files keep the old names.
- **Codex files.** The early batching helper had a Codex manifest and card. Both are back with today's name. Nobody has loaded them in Codex.

One fault was not a cut. tokenizers 1.0 removed two calls the scripts used, so on a fresh install no model loaded and meaning search quietly became keyword search. Version 1.16.0 works with releases before and after it.

Left as they are, on purpose: the secret-folder refusals, the `no_match` row, the 110 second default deadline and the lane ownership rules. Each was a recorded safety change. The [changelog](../CHANGELOG.md) has the details of the release.

## Checks recorded in the pull requests

These checks are reported in the earlier pull request descriptions. They are kept word for word in [`docs/provenance/prefetch.json`](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/provenance/prefetch.json), under each pull request's `body`. They cannot be recounted here: the test suite has changed since, and the original machines and inputs are not in this repository. The table lists the ones no other page carried. Pull request numbers belong to the earlier standalone repository. A platform limit describes the day of that pull request, not the checks that run now.

| Pull request | Version | What was reported |
|---|---|---|
| #2 | 1.9.2 | "227 tests passed on Windows. Two file-system cases were skipped." "The paired replay matched 216 packet files and rejected stale text after the timestamp was restored." "The examples and grouped hand-off passed with Bare Agents 2.5.2." |
| #3 | 1.10.0, docs only | "Restores 66 lines of operating guidance that an earlier tidy removed from the skill page and 6 reference guides." "Tests: 227 passed, 2 skipped." |
| #4 | 1.10.0 | "Full suite: 457 passed, 3 skipped." "Not run on Linux or macOS." The pull request "was then read in 135 slices across both repos by two reviewers per slice: 264 of 270 verdicts were merge; the 4 blocking remarks were checked one by one (2 not real, 1 disproved by running gh, 1 reworded)." |
| #5 | 1.11.0 | "A separate reader went over every changed script. Its two blocking findings are fixed and tested." |
| #6 | 1.11.1 | "full suite on Windows, 743 passed, 3 skipped." "Not run on Linux or macOS." |
| #7 | 1.11.2 | "No script changed. On a 322-file project the page's own command ran on the card (`dml:1`) in 6.3 s, 0.36 s against an open RAM index, and 0.22 s on keywords alone. 743 tests passed, 3 skipped." |
| #8 | 1.11.3 | "full suite on Windows, 1,022 passed." |
| #11 | 1.12.0 | "1,059 tests pass on Windows. The packet without `--for` is unchanged." |
| #13 | 1.12.2 | "Four faults, found in review and decided by the owner." "1,071 tests pass on Windows. On a real card held 93% busy the run moved to the processor, and back to the card afterwards." |
| #14 | 1.13.0 | Tests: "Lines went from 23,417 to about 18,400." Gone: "the helper that let each file run on its own. Use `python -m pytest tests`." Changelog: "580 lines are now 117." |
| #18 | 1.14.0 | "14 new tests. The proof set failed on `main` and passed here, each run twice. 4 of the 14 are controls that pass on both: they pin behaviour that must not change." "Full suite on Windows: 1,088 passed, 5 skipped." |
| #19 | 1.14.0 | "41 new tests across `lane.py`, `holder.py` and `bridge.py`. The proof set fails on the close-page fix alone and passes here, each watched twice." "Full suite on Windows: 1,129 passed, 5 skipped." "Tested on Windows only." |
| #20 | 1.14.0 | "5 new tests, one with a real child process as the slow keeper. The proof set failed on the ownership fix alone and passed here, each run twice." "Full suite on Windows: 1,134 passed, 5 skipped." "A second, independent reviewer timed both real waits: 60.0 s and 5.0 s, each reported correctly, with a clean retry." "The keeper-wait tests ran on Windows only before this pull request. The Ubuntu job here is their first run on Linux." |
