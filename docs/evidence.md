# What changed when readers shared an index?

Three readers had to find the answer in 100 MB of C++ code. Each chose its own searches. The readers with a warm index finished **52.734 seconds sooner in total**. Both independent reviewers gave those answers lower marks overall.

[Full dataset](../benchmarks/results.json) · [Table guide](../benchmarks/README.md) · [Offline check](../benchmarks/check.py) · [Research questions](roadmap.md)

![Paired reader results. Warm won all three timings. Fresh won both reviews on playback and timing. Reviewers split between a tie and a fresh win for frequency bands.](assets/reader-results.svg)

## What a warm lane bought

| Measure across three tasks | Fresh index per reader | Shared warm Prefetch |
|---|---:|---:|
| Dispatch to answer, summed | 179.303 s | 126.569 s |
| Time inside measured local helpers | 17.598 s | 2.258 s |
| Helper invocations | 27 | 21 |
| Logical source reads | 34,753 | 4,142 |
| Source bytes read, including repeats | 403,147,499 | 59,278,449 |
| Blind reviewer 1 | 22/24 | 17/24 |
| Blind reviewer 2 | 18/24 | 16/24 |

Warm readers spent **29.4% less time** end to end. The ratio of summed helper times was **7.79 to 1**. Fresh readers spent 16.120 seconds inside their three initial build-and-query commands. Helper time accounts for about 15.34 seconds of the 52.73-second difference. The remainder includes orchestration, model work and waiting. We cannot attribute that remainder to the index.

**Starting from zero changes the answer.** Building the shared index took 382.420 seconds and opening it took another 2.837. Counting those once makes the warm route **511.826 seconds** across these three jobs. With an existing index on disk and one reopen, it would be 129.406 seconds. A straight-line projection crosses the setup cost around job 22 if the observed time difference holds and each alternative reader rebuilds. No run here tested 22 jobs or achieved equal grades. A reusable lexical index is an important missing control.

### How the comparison worked

- **Source.** A frozen Unreal Engine 5.8 sample with 8,665 files, exactly 100,000,000 bytes. Whole runtime and plugin areas supplied 88,330,517 bytes. Other eligible files filled the rest by deterministic path-hash order. All input hashes were rechecked. This was static reading, with no engine launch. The licensed corpus stays outside the release.
- **Question.** Readers traced positional audio playback, derived a frequency response for an effect, then challenged a claim about freshness and graphics-frame timing. The last two tasks share code. Each had four questions and a short summary.
- **Readers.** Fresh Codex Luna sessions at medium effort used the same path, term and line helpers. No answer packets or source filenames were provided. Each fresh-index reader also wrote its own in-memory text or token index using Python. Logs establish full file coverage. The precise indexing algorithms and internal timings are worker reports. Windows file caching remained available.
- **Warm route.** One Prefetch 1.15.0 holder kept the index in RAM. DirectML ran the local BGE-small-en-v1.5 embedding model on an RTX 5050 laptop GPU. The holder ranked the index with CPU array operations and keyword fusion. The reader chose each live query and could check source lines directly. Four calls ranked 90,991 vectors each in 1.318 seconds combined. The model loaded once and stayed available. GPU residency does not imply continuous GPU computation.
- **Timing.** Each timed response includes dispatch, the task read and answer delivery. Helper counts exclude the common task read. Repeated logical source reads are counted again. These totals exclude reading the prebuilt index and do not measure physical SSD traffic. Drive idle time averaged 80.61% while readers ran. There was no native token bill. This tests Prefetch with Codex readers. It does not test the Bare Agents launcher.
- **Design change.** The original targeted-search pilot touched 4,110 files in 51.139 seconds. It did not index the whole sample. After clarification we required fresh readers to cover every file. Two warm results were already available. Order was pilot, warm 1, warm 2, fresh 2, fresh 1, fresh 3, warm 3. We excluded the pilot from paired totals. One run per condition, potential order effects and unequal indexing strategies limit generalisation.
- **Grading.** Two reviewers checked anonymised answers against the source. Each question received 2 for correct and precisely supported, 1 for partial or weakly cited, 0 for wrong, absent or unsupported. The reviewers differed on citation precision. No warm answer earned all eight points. Some responses exceeded the three-citation limit. The grades measure substance separately.

### Where the answers failed

One fast answer identified a real callback on a different playback path. Another described isolation with the routing direction reversed. Both methods missed part of the listener lifetime and upload sequence. A reader can quote a real line and still misunderstand its role. The experiment did not isolate the cause. The [first proposed follow-up](roadmap.md#r1--where-does-evidence-get-lost) separates retrieval, delivery and interpretation.

An earlier 594,922,974-byte build stopped on request after 1,186.289 seconds. Its saved checkpoint covered 288,881,393 bytes. That checkpoint was excluded from this comparison.

## When keeping an index open pays off

An earlier Prefetch 1.9.0 study repeated twelve questions over the same 58 files three times. A hit means the expected source line appeared in the result.

| Method | Median per 12 | Hits at 8 kB | Hits at 24 kB |
|---|---:|---:|---:|
| Keywords | 0.151 s | 9/12 | 11/12 |
| Reload the model and index | 4.800 s | 9/12 | 11/12 |
| Held index | 1.215 s | 10/12 | 11/12 |

Opening the held index cost 5.525 seconds. At those medians two batches cost 7.955 seconds held versus 9.600 cold. Keywords still won on this small tree. [The recorded repeats](../plugins/prefetch/benchmarks/observations.json) are available. The original 1.7.0 input is outside this checkout.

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

## When a passing check isn't enough

All eight deliberately faulty changes passed a simple example. A second input exposed each one. Three models assessed both proposals three times in each role.

| Role | Correct accepted | Faulty rejected | Faulty accepted | Invalid |
|---|---:|---:|---:|---:|
| Independent review | 72/72 | 68/72 | 0 | 4 |
| Challenge | 72/72 | 68/72 | 1 | 3 |

All 68 successful challenges included an exact counterexample. [Recount the 288 verdicts and test the eight fixtures](../plugins/bare-agents/benchmarks/README.md#check-it-yourself).

A second study used six jobs, two wordings and three repeats per recipe. A refusal or stop stays in the denominator.

| Recipe | Correct | Wrong | Stopped | Reported total USD |
|---|---:|---:|---:|---:|
| Quick | 20 | 14 | 2 | 0.57 |
| Review | 22 | 11 | 3 | 3.13 |
| Contest | 20 | 11 | 5 | 5.04 |
| Adversarial | 18 | 2 | 16 | 5.57 |

The adversarial route got 18 of 20 delivered answers right, yet solved only 18 of 36 attempts. Removing a 12-line limit absent from the brief moved one quick and one contest result from wrong to correct. Both scoring rules are retained.

## What helped the workers

**Write down the intended behaviour.** Across 12 repair jobs and 1,440 attempts, precise requests passed 595/720 versus 312/720 vague. On the ten jobs that needed a change the figures were 476/600 versus 205/600. One job favoured vague wording. Of 480 matched triplets, 250 passed all three times, 133 never passed and 97 varied.

**Review the check as well as the patch.** In a separate 24-job simulation repeated twice, an unread draft led to 30 wrong patches that passed their own checks. With a corrected brief and an Opus-drafted check the study scripts achieved 47/48 correct. The shipped commands separately achieved 23/24 correct, with one stop. [Brief and checker study](../plugins/bare-agents/benchmarks/README.md#brief-check-and-ladder-study).

**Check that the proposed edit still fits.** In a [54-worker chain](../plugins/bare-agents/skills/datasets-frontier-bare-agents/references/chains.md), 30 readers, 15 writers, six reviewers and three deciders cost a reported US$4.92. All 78 selected passages matched their lines. Only 52 of 60 retained edits still had a unique match. Eight needed attention.

**Measure the price of another turn.** A judge batching its questions cut turns from 97 to 33 and elapsed time from 502 to 281 seconds. Cost rose from US$0.47 to US$0.61. Across eight matched workers in another sample, 99,531,364 input tokens came from cache out of 101,766,482 input tokens including cache writes. There was no control for savings. One of nine workers lacked matched token counts.

## Does every worker return an answer?

In an earlier sample, 19,456 of 20,019 starts returned an answer. The 563 missing replies included 286 at the turn limit, 164 at a usage limit, 60 API errors, 42 empty answers and 11 without an answer. The first two dates accounted for 392 misses. Tool-using jobs differed in difficulty, so the counts do not establish a tool effect.

A different receipt collection had 170 failed one-shots among 39,082 and 12 failed tool workers among 8,472. It tracks completion status. A successful status can still hide a wrong answer. Some sources overlap. Do not combine these populations into a headline run count.

**Explore all the tables** in [one JSON dataset](../benchmarks/results.json), including speeds, reported costs, context sizes, graded methods, recipe outcomes, repeats, planning prototypes and failed runs. The [data dictionary](../benchmarks/README.md) maps each group to its limitations.
