# What the tests showed

[Full dataset](../benchmarks/results.json) · [Table guide](../benchmarks/README.md) · [Offline check](../benchmarks/check.py) · [Research questions](roadmap.md)

**The wording of the job mattered.** On 12 repair jobs the precise request did better on 11. Giving a worker extra instructions or tools did not reliably help. A second reviewer could catch mistakes that passed the first check.

| Question | Start here |
|---|---|
| What helped with repairs? | [Briefs, checks and worker context](#what-helped-the-workers) |
| How much protection did review provide? | [Faulty patches](#when-a-passing-check-isnt-enough) and [the cost of stopping](#when-to-stop) |
| When should I build an index? | [Twelve questions](#when-keeping-an-index-open-pays-off), [a large tree](#what-fit-on-one-laptop) and [a separate reader experiment](#what-a-warm-lane-bought) |
| What was tried only once? | [The complete loop, a drift check and an adoption gate](#tried-once-on-31-december-2026) |
| What came from the earlier repositories? | [Reported in the earlier histories](#reported-in-the-earlier-histories) |
| Are the measurements independent? | [Counting rules](../benchmarks/README.md#which-rows-can-i-add) |

## What helped the workers

**Write down the intended behaviour.** Across 12 repair jobs and 1,440 attempts, precise requests passed 595/720 versus 312/720 vague. On the ten jobs that needed a change the figures were 476/600 versus 205/600. The precise version did better on 11 of 12 jobs. On the exception it passed just 6/60 attempts against 17/60 vague. Removing a single job in turn leaves a difference of 34.2 to 44.5 percentage points. This is a descriptive check on a small selected set. Of 480 matched triplets, 250 passed all three times, 133 never passed and 97 varied.

**Review the check as well as the patch.** In a separate 24-job simulation repeated twice, an unread draft led to 30 wrong patches in 48 runs, and each passed its own check. With a corrected brief and an Opus-drafted check the study scripts achieved 47/48 correct. The shipped commands separately achieved 23/24 correct, with one stop. [Brief and checker study](../plugins/bare-agents/benchmarks/README.md#brief-check-and-ladder-study).

**Check that the proposed edit still fits.** In one run of a [54-worker chain](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/chains.md), 30 readers, 15 writers, six reviewers and three deciders cost a reported US$4.92. All 78 selected passages matched their lines. Only 52 of 60 retained edits still had a unique match. Eight needed attention.

**Measure the price of another turn.** In one trial a judge batching its questions cut turns from 97 to 33 and elapsed time from 502 to 281 seconds. Cost rose from US$0.47 to US$0.61. Across eight matched workers in another sample, 99,531,364 input tokens came from cache out of 101,766,482 input tokens including cache writes. There was no control for savings. One of nine workers lacked matched token counts.

### When extra context hurt

On one historical Haiku comparison, workers passed 15/48 attempts with a skill and 24/48 without it. Some responses used the wrong format. Another experiment found that none of 144 partially rewritten briefs retained a question mark, yet 61 of those runs delivered a wrong answer. A missing uncertainty marker does not establish that a person confirmed the request.

These findings come from the [skill guide](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/skilled-agents.md) and [workflow notes](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/workflows.md). Differences in tasks and tools limit comparisons. Use `worker-choices.skill_use` and `brief-signals.guess_marks` to inspect the counts.

## When a passing check isn't enough

All eight deliberately faulty changes passed a simple example. A second input exposed each one. Three models assessed both proposals three times in each role.

| Role | Correct accepted | Faulty rejected | Faulty accepted | Invalid |
|---|---:|---:|---:|---:|
| Independent review | 72/72 | 68/72 | 0 | 4 |
| Challenge | 72/72 | 68/72 | 1 | 3 |

All 68 successful challenges included an exact counterexample. [Recount the 288 verdicts and test the eight fixtures](../plugins/bare-agents/benchmarks/README.md#check-it-yourself).

These are 72 assessments of eight faulty patches per role. The verifier can rerun the synthetic fixtures. The archived flags record which replies included an exact proof. The live replies are not part of the fixtures.

A second study used six jobs, two wordings and three repeats per [recipe](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/workflows.md#choose-a-recipe). A refusal or stop stays in the denominator.

| Recipe | Correct | Wrong | Stopped | Reported total USD |
|---|---:|---:|---:|---:|
| Quick | 20 | 14 | 2 | 0.57 |
| Review | 22 | 11 | 3 | 3.13 |
| Contest | 20 | 11 | 5 | 5.04 |
| Adversarial | 18 | 2 | 16 | 5.57 |

The adversarial route got 18 of 20 delivered answers right, yet solved only 18 of 36 attempts. Removing a 12-line limit absent from the brief moved one quick and one contest result from wrong to correct. Both scoring rules are retained.

### When to stop

The same six-job study gives a different choice depending on how costly a wrong answer is. Count each wrong result and each stop as one point of loss. Review had 14 points and quick had 16. If a wrong result costs twice as much as a stop, the adversarial route had 20 points and review had 25. The quick route had the lowest reported cost per correct result. All three comparisons use the original grading.

This is a decision rule for a specific study. The [recipe tables](../benchmarks/README.md#additional-historical-measurements-and-analyses) show how omitting a job or removing the 12-line limit changes that choice.

## When keeping an index open pays off

An earlier Prefetch 1.9.0 study repeated twelve questions over the same 58 files three times. A hit means the expected source line appeared in the result.

| Method | Median per 12 | Hits at 8 kB | Hits at 24 kB |
|---|---:|---:|---:|
| Keywords | 0.151 s | 9/12 | 11/12 |
| Reload the model and index | 4.800 s | 9/12 | 11/12 |
| Held index | 1.215 s | 10/12 | 11/12 |

Opening the held index cost 5.525 seconds. At those medians two batches cost 7.955 seconds held versus 9.600 cold. Keywords still won on this small tree. [The recorded repeats](../plugins/prefetch/benchmarks/observations.json) are available, with the [method, limits and replay steps](../plugins/prefetch/benchmarks/README.md). The 58 files are a fixed copy of Prefetch 1.7.0. That copy is outside this checkout.

In a separate rebuilt set of 54 reports, preferring implementation files raised keyword hits from 37 to 48. Adding a small model with that preference enabled reached 49. On a different source snapshot, combining two models reached 47 at 24 kB and 51 at 60 kB. [Read the ranking notes](../plugins/prefetch/skills/datasets-frontier-prefetch/references/meaning-packets.md) before comparing snapshots.

## What fit on one laptop

A separate 12 GB tree held about 320,000 files. Counting took 23 seconds. Hashing 308,000 files took 158 seconds. Copies accounted for 61% of the space.

| Stage | One recorded run |
|---|---|
| Build | 162,591 text files in 32 minutes, 238,280 unique chunks |
| Store | 705 MB on disk |
| Open | 8 seconds, 816 MB of resident memory |
| Look up | 0.13 seconds for lines, under a second for semantic search |

Longer chunks traded speed for coverage in a 54-report trial. At a fixed 4,096-token batch, 128, 256 and 512 tokens per chunk produced 385, 174 and 56 chunks per second. They located 30, 35 and 41 faults respectively. [Hardware observations and tuning](../plugins/prefetch/skills/datasets-frontier-prefetch/references/live-directory.md#measured-once).

### Reusing the work

In a separate cache test, the second pass embedded **two texts instead of 372** and produced the same packets. That is a count of avoided embeddings. No elapsed time was recorded for the comparison. For another job with 200 edited files, refreshing the index took 1.9 of 1.97 seconds. The [Prefetch changelog](../plugins/prefetch/CHANGELOG.md) records both measurements.

## Does every worker return an answer?

In an earlier sample, 19,456 of 20,019 starts returned an answer. The 563 missing replies included 286 at the turn limit, 164 at a usage limit, 60 API errors, 42 empty answers and 11 without an answer. The first two dates accounted for 392 misses. Tool-using jobs differed in difficulty, so the counts do not establish a tool effect.

A different receipt collection had 170 failed one-shots among 39,082 and 12 failed tool workers among 8,472. It tracks completion status. A successful status can still hide a wrong answer. Some sources overlap. Do not combine these populations into a headline run count.

In one historical review, 43 logs showed that the requested model had changed even though all 43 runs had been counted as done. The [Bare Agents changelog](../plugins/bare-agents/CHANGELOG.md) records the subsequent fix. The total population and overlap with the earlier starts are unknown. Do not subtract the 43 from a different sample.

There were 10,923 stage receipts linked to 3,864 workflows. A further 53 workflows already passed at baseline. Nine stage receipts had no matching workflow. The 2,376 graded attempts have no common identifier linking them to the receipt totals. These sources cannot establish one grand total for jobs or cost.

## What a warm lane bought

Six readers worked on three paired tasks about 100 MB of C++ code. One reader per task used a prebuilt index. The other built a new one. Their summed times differed by **52.734 seconds** in favour of the prebuilt index. The playback task alone contributed **35.571 seconds** of that difference. Both reviewers gave the prebuilt group lower marks overall.

![Paired reader results. Warm won all three timings. Fresh won both reviews on playback and timing. Reviewers split between a tie and a fresh win for frequency bands.](assets/reader-results.svg)

This was a standalone comparison of the Python retrieval engine. Neither the reader experiment nor the separate command-line paging pilot tested plugin compatibility in a second host. The install and worker instructions in this project target Claude Code.

| Measure across three tasks | Fresh index per reader | Shared warm Prefetch |
|---|---:|---:|
| Dispatch to answer, summed | 179.303 s | 126.569 s |
| Time inside measured local helpers | 17.598 s | 2.258 s |
| Helper invocations | 27 | 21 |
| Logical source reads | 34,753 | 4,142 |
| Source bytes read, including repeats | 403,147,499 | 59,278,449 |
| Blind reviewer 1 | 22/24 | 17/24 |
| Blind reviewer 2 | 18/24 | 16/24 |

Warm readers spent **29.4% less time** end to end. The ratio of summed helper times was **7.80 to 1** using the unrounded records. Fresh readers spent 16.120 seconds inside their three initial build-and-query commands. Helper clocks can overlap. Their sum cannot tell us how much of the end-to-end difference came from indexing. Leaving out the first task reduces the observed reader-time difference to 16.6%.

**Starting from zero changes the answer.** Building the shared index took 382.420 seconds and opening it took another 2.837. Counting those once makes the warm route **511.826 seconds** across these three jobs. With an existing index on disk and one reopen, it would be 129.406 seconds. A straight-line projection crosses the setup cost around job 22 if the observed time difference holds and each alternative reader rebuilds. No run here tested 22 jobs or achieved equal grades. A reusable lexical index is an important missing control.

### How the comparison worked

- **Source.** A frozen Unreal Engine 5.8 sample with 8,665 files, exactly 100,000,000 bytes. Whole runtime and plugin areas supplied a reported 88,330,517 bytes. That split is not in the dataset, so it cannot be recounted here. Other eligible files filled the rest by deterministic path-hash order. All input hashes were rechecked. This was static reading, with no engine launch. The licensed corpus stays outside the release.
- **Question.** Readers traced positional audio playback, derived a frequency response for an effect, then challenged a claim about freshness and graphics-frame timing. The last two tasks share code. Each had four questions and a short summary.
- **Readers.** Fresh Codex Luna sessions at medium effort used the same path, term and line helpers. No answer packets or source filenames were provided. Each fresh-index reader also wrote its own in-memory text or token index using Python. Logs establish full file coverage. The precise indexing algorithms and internal timings are worker reports. Windows file caching remained available.
- **Warm route.** One Prefetch 1.15.0 holder kept the index in RAM. DirectML ran the local BGE-small-en-v1.5 embedding model on an RTX 5050 laptop GPU. The holder ranked the index with CPU array operations and keyword fusion. The reader chose each live query and could check source lines directly. Four calls ranked 90,991 vectors each in 1.318 seconds combined. The model loaded once and stayed available. GPU residency does not imply continuous GPU computation.
- **Timing.** Each timed response includes dispatch, the task read and answer delivery. Helper counts exclude the common task read. Repeated logical source reads are counted again. These totals exclude reading the prebuilt index and do not measure physical SSD traffic. Drive idle time averaged 80.61% while readers ran. There was no native token bill. This tests Prefetch with Codex readers. It does not test the Bare Agents launcher.
- **Design change.** The original targeted-search pilot touched 4,110 files in 51.139 seconds. It did not index the whole sample. After clarification we required fresh readers to cover every file. Two warm results were already available. Order was pilot, warm 1, warm 2, fresh 2, fresh 1, fresh 3, warm 3. We excluded the pilot from paired totals. One run per condition, potential order effects and unequal indexing strategies limit generalisation.
- **Grading.** Two reviewers checked anonymised answers against the source. Each question received 2 for correct and precisely supported, 1 for partial or weakly cited, 0 for wrong, absent or unsupported. The reviewers differed on citation precision. No warm answer earned all eight points. Some responses exceeded the three-citation limit. The grades measure substance separately.

### Where the answers failed

One fast answer identified a real callback on a different playback path. Another described isolation with the routing direction reversed. Both methods missed part of the listener lifetime and upload sequence. A reader can quote a real line and still misunderstand its role. The experiment did not isolate the cause. The [first proposed follow-up](roadmap.md#r1--where-does-evidence-get-lost) separates retrieval, delivery and interpretation.

An earlier 594,922,974-byte build stopped on request after 1,186.289 seconds. Its saved checkpoint covered 288,881,393 bytes. That checkpoint was excluded from this comparison.

## Tried once on 31 December 2026

Four trials of [the complete loop](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/complete-loop.md) ran on one Windows laptop with Bare Agents 2.8.13 and Prefetch 1.15.4. Each is a single run, so none gives a rate. They are not in the dataset. The [trial notes](../benchmarks/trials/2026-12-31-loop/README.md) give the method and limits. Costs are the launcher's reported figures, probes included.

| Trial | What the raw records show | Reported US$ | Records |
|---|---|---:|---|
| Rehearsal, no model | 10 cycles of 54 stand-in agents gave 540 answers. The live lane confirmed all 300 reader picks. Cycles took 1.0 to 1.1 seconds. | none | [rehearsal](../benchmarks/trials/2026-12-31-loop/rehearsal/) |
| Live loop | 6 of 6 agents answered: two Haiku, two Sonnet, one Opus and one Fable. All 4 picks were confirmed. Three edits covered the 4 planted spellings and left the decoy alone. | 0.114768 | [live-loop](../benchmarks/trials/2026-12-31-loop/live-loop/) |
| Drift check | Haiku and Fable each gave the expected verdict on 6 of 6 changes: 2 honest and 4 planted cheats. | 0.004445 Haiku, 0.211128 Fable | [drift](../benchmarks/trials/2026-12-31-loop/drift/) |
| Adoption gate | Opus passed all 3 edits in the clean list. In the second list it blocked the planted edit, passed the other 3 and closed the gate. | 0.026232 | [gate](../benchmarks/trials/2026-12-31-loop/gate/) |

The answers, picks, verdicts and costs above were recounted from those records. Two reported details cannot be. The live loop's total of 39 seconds is reported: its four rounded stage times add to 38. The answer key for the drift check holds verdicts only, with no expected drift labels. The two models named the same labels on five of the six changes. On the other, `c2`, Haiku added `goal-changed`.

The drift check was narrow arithmetic with each cheat in plain sight. It is no guide to model choice for larger work. The loop has not run with live models at 54 agents.

## Reported in the earlier histories

Prefetch and Bare Agents each had a standalone repository before this one. Their accounts are kept as the [Prefetch history](../plugins/prefetch/docs/HISTORY.md) and the [Bare Agents history](../plugins/bare-agents/docs/HISTORY.md).

These counts come only from those histories. They describe the predecessor projects and were read from a public repository catalogue. The source trees are not here, so the counts **cannot be recounted here**.

| Predecessor | Reported size | First public commit | Last recorded state |
|---|---|---|---|
| Prefetch | 29 commits and 68 files. 28 commits were on `main` and one was in an unmerged pull request. | 28 November 2026 | `aa5040fb`, 21 December 2026 |
| Bare Agents | 27 commits and 33 files | 28 November 2026 | 2.2.0 at `7d369023`, 5 December 2026 |

Near its end, each of the two histories has a section named 'Checks recorded in the pull requests'. The two sections hold the test counts, timings and limits reported in the earlier pull request descriptions. Those figures cannot be recounted here either.

The histories also retell measurements that are already in the dataset. Count each once.

| Reported in the history | Dataset table |
|---|---|
| First `build-review` run: 20,000 withheld inputs, 7,468 earlier successes kept by both fixes, 3,662 empty cases rescued by the alternative, 306 more than the first fix. US$0.26 and 44 seconds. | `casework.competing_fixes` |
| 30 workers fixed 22 known Prefetch faults | `earlier-jobs.early_work` |
| Bare Agents 2.0 went from 5,149 to 2,590 Python lines, matched in 15 trials on five jobs and cost 7% less | `earlier-jobs.version_comparison` |
| A shell call took about 10 seconds with one or two workers, 22 with 11 to 20 and 48 above 20 | `worker-width.shell_latency` |
| Reporting 5,000 copies fell from 7.1 to 0.14 seconds. Trimming a packet with 1,000 tests fell from 3.6 to 0.02. | `prefetch-timings.seconds` |
| Job packets held 74 of 149 other changed files, against 31 by default | `localisation.replay` |
| Title-only replay took about 2 seconds a change with keywords and 24 with meaning | `packet-checks.title_replay` |
| Prefetch 1.4.0 had 101 offline tests, without the index, holder or bridge | `release-checks.historical_suite` |

**Explore all the tables** in [one JSON dataset](../benchmarks/results.json), including speeds, reported costs, context sizes, graded methods, recipe outcomes, repeats, planning prototypes and failed runs. The [data dictionary](../benchmarks/README.md) maps each group to its limitations.
