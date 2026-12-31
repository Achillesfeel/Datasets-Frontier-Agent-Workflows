# One dataset for both skills

[results.json](results.json) holds **35 study groups, 139 tables and 1,158 rows**. A row can describe a single verdict, a group of runs or a whole experiment. The row count is a catalogue size. The underlying populations overlap. There are 309 recount rows, 630 aggregate rows and 219 historical or reported rows. For the original code or guide at a cited line, use that study’s `line_reference_revision` when present. A full `commit:path` in the origin takes precedence.

[Interpret the findings](../docs/evidence.md) · [Discover the tools](../catalog.json) · [Contribute](../CONTRIBUTING.md)

## Read it from Python

Run this from the combined root.

```python
import json
from pathlib import Path

data = json.loads(Path("benchmarks/results.json").read_bytes())
studies = {s["id"]: s for s in data["studies"]}
trial = studies["reader-trial"]
print(trial["scope"])
for method in ("fresh", "warm"):
    rows = [r for r in trial["tables"]["readers"] if r["method"] == method]
    print(method, round(sum(r["wall_s"] for r in rows), 3))
```

Open [catalog.json](../catalog.json) at the repository root. Its top-level `navigation.benchmarks` points to the combined data. Each `skills[i].benchmarks` points to that plugin's guide. For a research question, match its `research[i].studies` IDs to `studies[].id` in this dataset. Resolve catalogue paths from the repository root.

### Find a table from the command line

Run these from the combined root. The first command lists the tables and sizes. The second returns one table as JSON with its scope and source.

```sh
python -I -B benchmarks/check.py --list
python -I -B benchmarks/check.py --table graded.paired_jobs
```

To check the evidence locally, run the following. The last two commands recount saved verdicts and check the synthetic fixture programs. They do not recreate the historical model responses.

```sh
python -I -B benchmarks/check.py
python -I -B benchmarks/chart.py
python -I -B plugins/bare-agents/benchmarks/score.py
python -I -B plugins/bare-agents/benchmarks/verify.py
```

## Format version 1

Each `studies[]` item supplies a stable `id`, `title`, `origin`, `scope`, evidence class and named `tables`. The origin can be a single source label or a list of source paths and labels. Read the scope before quoting a figure. The dataset includes these evidence classes.

- `recount` means the published observations support a calculation. It does not imply access to the original environment.
- `aggregate` provides reviewed group counts from the research archive. It excludes raw conversations and local operational records.
- `reported` preserves results from a guide or experiment note. Complete raw trials are unavailable here.

| Study ID | What to look for |
|---|---|
| `reader-trial` | Setup, seven timed answers, commands, source reads, four live searches and two blind reviews. Filter out `pilot` for the three pairs. |
| `partial-index` | An interrupted build on a larger sample. It produced no paired reader trial. |
| `paging` | External prompt comparison only. Three CLI configurations, token receipts and a common checker. No Claude plugin was installed or launched for this comparison. |
| `graded` | Behavioural checks by method, wording and goal. Also includes paired tasks, lesson subsets, repeatability and two scoring rules. |
| `workflows` | Recipe verdicts, repairs, selection and selection subsets. The last two are separate controls for skill use. |
| `receipts` | Completion statuses, failure reasons, historical answers and the eight-worker cache sample. |
| `operations` | Breakdowns by day, command mention, skill, wave and return outcome. Single-run daily price and timing cells are suppressed. |
| `retrieval` | The nine batch observations and one-time open cost from the original twelve questions. The [Prefetch benchmark page](../plugins/prefetch/benchmarks/README.md) holds the method and limits. |
| `reviews` | The 288 recorded verdicts. Use the [eight paired fixtures](../plugins/bare-agents/benchmarks/pairs.json) to test the underlying examples. |
| `scale` | File hashing, chunk lengths, batching, hardware and the 12 GB tree. |
| `localisation` | Finding relevant lines from natural language, versioned comparisons and commit replay. |
| `chain` | The 54-agent chain, its cost by stage and edit acceptance. |
| `load` | Startup context, tool turns, batching, input sizes, wave timing and effort. |
| `runtime` | Historical timing percentiles and rounded packet allowances. |
| `study` | Brief correction, check drafting, one-shot model comparisons and the shipped-command follow-up. |
| `casework` | Individual observations including the 20,000-input repair check. |
| `planning` | Two prototype microbenchmarks for planning and output names. |

### Additional historical measurements and analyses

| Study ID | What to look for |
|---|---|
| `packet-fill` | Whether the remaining space in a packet could fit another useful line. A different 24-question set. |
| `packet-checks` | Three readers’ citation matches and medians for the 48-commit replay. |
| `prefetch-costs` | Deduplication before a read, embedding reuse, repeated hashing and refresh cost. |
| `prefetch-timings` | Historical before-and-after timings for individual operations. |
| `prefetch-hardware` | GPU memory, model reload cost, larger batches and a stall. |
| `brief-signals` | Missing guess marks, partial corrections and checker failures. |
| `worker-choices` | A comparison with and without a skill, extra file tools and review after a pass. |
| `worker-costs` | Prompt cache list prices, budget failures and packet sizing. |
| `worker-width` | Concurrency and shell delays on one laptop. |
| `wave-losses` | Delay before start, repeated tests, merge collisions and copied histories. |
| `launcher-history` | Model substitutions counted as successful and conflicting older timing samples. |
| `earlier-jobs` | Early versions compared on the same jobs. |
| `release-checks` | Historical fixes and test inventories. The Windows run is pinned to a commit and plugin trees. |
| `recipe-tradeoffs` | Costs and changes in preference as a wrong patch becomes more expensive than a stop. |
| `repair-robustness` | How the advantage of a precise brief changes when one job is omitted. |
| `outcome-cost` | Estimates for the same starts grouped two ways. The totals differ by US$0.0459. |
| `archive-coverage` | Which receipts can be matched and which records overlap. |
| `skill-sample` | Small historical checks of skill use and matched token coverage. |

**Picking the right comparison.** In `recipe-tradeoffs.review_cost` use `sample=all` and `wording=combined` to recover the four main rows. Each omission label leaves one anonymous job out. `trade_boundaries` records a change of winner as an exact ratio of wrong-answer cost to stop cost. A missing upper limit means the interval is unbounded. `grade_omissions` enumerates 42 possible placements of two changed verdicts per scenario. Those possibilities have no assigned probabilities.

### Raw records outside the dataset

[trials/2026-12-31-loop/](trials/2026-12-31-loop/README.md) holds the raw records of four trials, each run once on 31 December 2026. [The findings](../docs/evidence.md#tried-once-on-31-december-2026) give the counts and limits. The records are kept byte for byte. One input, `live-loop/source/job-packets.md`, is a copy of a guide as the trial read it. Its link to the earlier Bare Agents address will stop working, and its four links to a `packets.md` that is not beside it lead nowhere here. Both are part of that record.

| Folder | What is in it |
|---|---|
| [rehearsal/](trials/2026-12-31-loop/rehearsal/) | The chain config and one line for each of ten model-free cycles |
| [live-loop/](trials/2026-12-31-loop/live-loop/) | Rules, two source files, receipts for four tiers and the final report and edits |
| [drift/](trials/2026-12-31-loop/drift/) | Six packets, the expected verdicts, and the answers and receipts from Haiku and Fable |
| [gate/](trials/2026-12-31-loop/gate/) | Two packets with Opus's answers and receipts |

They are not in `results.json`, and `check.py` does not read them: the [new-trial rules](#verify-or-extend) say what a new trial must record and do not require a dataset row, and one run of each supports no rate.

### Which rows can I add?

Add here means sum: which rows can be totalled without counting an attempt twice.

| Question | Use this selection | Unit |
|---|---|---|
| Did the request matter? | `graded.paired_jobs`, one row per job | 12 jobs, each with 60 matched attempts per wording |
| How many repairs passed? | `graded.repeatability`, `study=repair`, `method=all`, `wording=both` | 1,440 attempts, 480 sets of three |
| How many recipe attempts passed? | Same filter with `study=recipe` | 144 attempts, 48 sets of three |
| What did a different scoring rule change? | `graded.scoring_sensitivity`, compare `recorded` and `behaviour` for the same method | Two judgements of the same 36 attempts per method |
| Did every worker answer? | `receipts.returns` grouped by outcome | 20,019 starts, including 563 non-answers |
| What did a reader have to load? | `reader-trial.readers` grouped by `method`, exclude `pilot` | Three paired tasks. Sum readers within a method. |

Adding all repeatability rows counts each attempt four times. The totals appear again by wording and by method. The 60 attempts per wording on each repair job include multiple configurations and three repeats. Ten tasks required a repair, one needed no change and one had insufficient information. Some archive labels such as `editor-edit0`, `find24-base`, `read-open-method` and `memory-r2-0` identify experimental conditions. Their exact launch instructions were not recoverable from the aggregate table. They are not plugin commands.

### Two easy mistakes

The `outcome-cost` estimate count covers 20,019 starts. Only 107 records carry the separate `cost_estimate_flags` indicator in `operations.returns_by_day`. The flag is an archive classification. It does not count how many starts have cost estimates. The 78 Bare Agents loads and 49 Prefetch loads in `skill-sample` are the review sampling frame. The broader operational counts for those names are 94 and 55. Both samples can contain the same events.

The task counts, usage figures and receipt costs answer different questions. The 2,376 graded attempts have no common key to join them reliably to the execution receipts. A lower cost per correct answer in a six-job comparison does not give a price for the next job.

### Counting rules

- In `reader-trial.readers`, `wall_s` spans dispatch through delivery. `helper_s` sums the measured local commands, which can overlap. `lookups` are inside those commands. `first_to_last_helper_s` includes time between commands. Never add these clocks. `reported_index_type` and `worker_reported_build_s` come from readers. The wrapper recorded the initial build **and** query together.
- Tasks 1–3 cover audio playback, frequency bands and graphics-frame timing. Each reviewer array (`reviewer_1`, `reviewer_2`) contains four grades from 0 to 2. Each task has eight possible points. Reviewers graded the same work. Treat them as two judgements, not twice as many tasks.
- `logical_source_bytes` counts every observed file read, including repeats. `distinct_files` is per reader. It excludes the shared index and does not measure device traffic.
- In `graded`, method totals, wording, goals and repeatability describe the same attempts. A cell groups three repeats. `zero` through `three` count cells by successful attempts. `wrong` and `other_nonpass` are distinct. For blind review use `reviews.outcomes` to separate invalid replies. `behaviour` removes a line limit present in `recorded`.
- In `workflows` the repair breakdown covers 49 review jobs with a repair stage. `first_check = 1` means it passed. `object` means a reviewer objected. A fix verdict records the workflow decision. It does not establish a correct patch.
- The 20,019 earlier worker starts appear as returns, returns by day and wave counts. Newer receipt tables count recorded statuses, using file dates. Ignore missing statuses when evaluating failure rates. Never sum the historical and newer populations. `reported_usd` covers the group. All money values describe reported or estimated costs.
- `null` denotes unavailable, suppressed or inapplicable data. Preserve the unit in the source. A percentage, an exact count and a rounded estimate are different observations.

### Verify or extend

Run `python -I -B benchmarks/check.py` and `python -I -B benchmarks/chart.py`. The checks compare the combined data with the original plugin records, reconcile totals and confirm the chart. Original plugin fixtures remain in their original directories for independent use. Their observations have already been included in the combined set.

For a new trial record the tested version, source selection, method, denominator, comparison, timing boundaries, costs, lost or incomplete answers and grading criteria. Include a small public fixture where possible. Keep the names and contents of private sources out of the dataset. If correcting a finding, document the reason and add a regression check.
