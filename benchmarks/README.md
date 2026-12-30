# One dataset for both skills

[results.json](results.json) holds **17 study groups, 69 tables and 761 rows**. A row can describe a single verdict, a group of runs or a whole experiment. The row count is a catalogue size. The underlying populations overlap.

[Interpret the findings](../docs/evidence.md) · [Discover the tools](../catalog.json) · [Contribute](../CONTRIBUTING.md)

## Read it from Python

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

A client can start at `catalog.json`, choose a skill by `name` and follow `navigation.benchmarks`. Look up a research question by its `id`. Its `studies` array contains IDs in this dataset. All file paths are relative to the repository root.

## Format version 1

Each `studies[]` item supplies a stable `id`, `title`, `origin`, `scope`, evidence class and named `tables`. The origin can be a single source label or a list of source paths and labels. Read the scope before quoting a figure. The dataset includes these evidence classes.

- `recount` means the published observations support a calculation. It does not imply access to the original environment.
- `aggregate` provides reviewed group counts from the research archive. It excludes raw conversations and local operational records.
- `reported` preserves results from a guide or experiment note. Complete raw trials are unavailable here.

| Study ID | What to look for |
|---|---|
| `reader-trial` | Setup, seven timed answers, commands, source reads, four live searches and two blind reviews. Filter out `pilot` for the three pairs. |
| `partial-index` | An interrupted build on a larger sample. It produced no paired reader trial. |
| `paging` | Three Codex CLI configurations on an identical prompt, with token receipts and a common checker. |
| `graded` | Behavioural checks by method, wording and goal. Also includes paired tasks, lesson subsets, repeatability and two scoring rules. |
| `workflows` | Recipe verdicts, repairs, selection and selection subsets. The last two are separate controls for skill use. |
| `receipts` | Completion statuses, failure reasons, historical answers and the eight-worker cache sample. |
| `operations` | Breakdowns by day, command mention, skill, wave and return outcome. Single-run daily price and timing cells are suppressed. |
| `retrieval` | The nine batch observations and one-time open cost from the original twelve questions. |
| `reviews` | The 288 recorded verdicts. Use the [eight paired fixtures](../plugins/bare-agents/benchmarks/pairs.json) to test the underlying examples. |
| `scale` | File hashing, chunk lengths, batching, hardware and the 12 GB tree. |
| `localisation` | Finding relevant lines from natural language, versioned comparisons and commit replay. |
| `chain` | The 54-agent chain, its cost by stage and edit acceptance. |
| `load` | Startup context, tool turns, batching, input sizes, wave timing and effort. |
| `runtime` | Historical timing percentiles and rounded packet allowances. |
| `study` | Brief correction, check drafting, one-shot model comparisons and the shipped-command follow-up. |
| `casework` | Individual observations including the 20,000-input repair check. |
| `planning` | Two prototype microbenchmarks for planning and output names. |

### Counting rules

- `wall_s` spans dispatch through delivery. `helper_s` sums the measured local commands, which can overlap. `lookups` are inside those commands. `first_to_last_helper_s` includes time between commands. Never add these clocks. `reported_index_type` and `worker_reported_build_s` come from readers. The wrapper recorded the initial build **and** query together.
- Tasks 1–3 cover audio playback, frequency bands and graphics-frame timing. Each reviewer array contains four grades from 0 to 2. Each task has eight possible points. Reviewers graded the same work. Treat them as two judgements, not twice as many tasks.
- `logical_source_bytes` counts every observed file read, including repeats. `distinct_files` is per reader. It excludes the shared index and does not measure device traffic.
- In `graded`, method totals, wording, goals and repeatability describe the same attempts. A cell groups three repeats. `zero` through `three` count cells by successful attempts. `wrong` and `other_nonpass` are distinct. For blind review use `reviews.outcomes` to separate invalid replies. `behaviour` removes a line limit present in `recorded`.
- In `workflows` the repair breakdown covers 49 review jobs with a repair stage. `first_check = 1` means it passed. `object` means a reviewer objected. A fix verdict records the workflow decision. It does not establish a correct patch.
- The 20,019 earlier worker starts appear as returns, returns by day and wave counts. Newer receipt tables count recorded statuses, using file dates. Ignore missing statuses when evaluating failure rates. Never sum the historical and newer populations. `reported_usd` covers the group. All money values describe reported or estimated costs.
- `null` denotes unavailable, suppressed or inapplicable data. Preserve the unit in the source. A percentage, an exact count and a rounded estimate are different observations.

### Verify or extend

Run `python -I -B benchmarks/check.py` and `python -I -B benchmarks/chart.py`. The checks compare the combined data with the original plugin records, reconcile totals and confirm the chart. Original plugin fixtures remain in their original directories for independent use. Their observations have already been included in the combined set.

For a new trial record the tested version, source selection, method, denominator, comparison, timing boundaries, costs, lost or incomplete answers and grading criteria. Include a small public fixture where possible. Keep the names and contents of private sources out of the dataset. If correcting a finding, document the reason and add a regression check.
