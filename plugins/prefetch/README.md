<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.png">
  <img src=".github/assets/banner-light.png" alt="Datasets Frontier Prefetch" width="100%">
</picture>

# Datasets Frontier Prefetch

**Collect the code and tests behind a question in one file.**

Start from a file, a function or a description of the problem. Prefetch includes the original paths and line numbers so you can check the result. Repeated searches can share a local index. The Python scripts make no paid model calls. A packet can still contain private text, so read it before sending it to a worker.

[Install](#install-in-claude-code) · [Fetch a whole job](#fetch-a-whole-job) · [Search by question](#search-by-question) · [Choose a route](#choose-the-shortest-route) · [Keep a project in RAM](#keep-a-project-in-ram) · [Pair with Bare Agents](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/plugins/bare-agents)

## Install in Claude Code

Add the Agent Workflows marketplace once, then install Prefetch.

```text
/plugin marketplace add Achillesfeel/Datasets-Frontier-Agent-Workflows
/plugin install datasets-frontier-prefetch@datasets-frontier-agent-workflows
```

If you already use Prefetch, check the source of your installed plugin before switching. Keep one enabled copy, including any earlier `prefetch` installation. The commands and job format are unchanged.

In Claude Code, try `/datasets-frontier-prefetch:datasets-frontier-prefetch Find where this project handles a rate limit.` The plugin and skill share a name.

[Bare Agents](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/plugins/bare-agents) is optional. Install it separately from the same marketplace.

## Use it without the plugin

You need Git and Python 3.10 or later. If `python` is not found, type `python3` in every command on this page.

```sh
git clone https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows.git
cd Datasets-Frontier-Agent-Workflows/plugins/prefetch
```

From `plugins/prefetch`, use a fresh private location outside the entire checkout for the example outputs. Adjust the example paths if needed.

### Fetch a whole job

Write what you want in a line or two, and name a function or a `path:line` if you know one:

```sh
echo "Explain and test read_one() in prefetch.py" > ../../../demo-brief.md
python -I -B skills/datasets-frontier-prefetch/scripts/packet.py --root . --brief ../../../demo-brief.md --out ../../../demo-job.md --for job
```

Open `../../../demo-job.md` to inspect the function, callers, tests, docs and any Git history found at the current paths. For a small change, `--for slice` fetches only the code, its users and its tests.

The move into `plugins/prefetch` changed the file paths. To see earlier changes to `prefetch.py`, run `git log c1da3da -- skills/datasets-frontier-prefetch/scripts/prefetch.py` from the repository root.

On 48 past changes, with one changed line named, `--for job` held 74 of the 149 other files each change went on to touch, against 31 without it. [What it finds and misses](skills/datasets-frontier-prefetch/references/packets.md#everything-a-job-needs)

### Search by question

When you don't know which file to name, ask in plain words:

```sh
python -I -B skills/datasets-frontier-prefetch/scripts/meaning_packet.py --root skills/datasets-frontier-prefetch/scripts --report benchmarks/question.md --out-dir ../../../demo-packets --keywords-only --code-first --max-bytes 8000 --wide-bytes 24000
```

Expect one row with `"ok": true` and `"method": "keywords"`. The question in `benchmarks/question.md` is about rate limits, so look in `../../../demo-packets/question.md` for the numbered code that handles one. If the small packet misses it, open `../../../demo-packets/wide/question.md`. Both come from the same search.

Keywords need no model. On twelve test questions, the small packet held the right line for 9 and the wide one for 11. [Method and results](benchmarks/README.md)

## Choose the shortest route

| When you need | Use |
|---|---|
| A known line or two | Read the file directly |
| Everything for a fix: code, callers, tests, docs, history | [One command before you start](skills/datasets-frontier-prefetch/references/packets.md#everything-a-job-needs) |
| A file mentioned in a brief | [Code packet](skills/datasets-frontier-prefetch/references/packets.md) |
| A complete set of files for a patch | [Whole files and a hash manifest](skills/datasets-frontier-prefetch/references/job-packets.md) |
| Relevant code without knowing file names | [Meaning packets](skills/datasets-frontier-prefetch/references/meaning-packets.md) |
| Many searches of one project | [An index kept in RAM](#keep-a-project-in-ram) |
| A large tree and its likely copies | [Count and inspect the gaps](skills/datasets-frontier-prefetch/references/live-directory.md#count-first) |
| Several independent GitHub reads | [Batch read-only requests](skills/datasets-frontier-prefetch/references/github-reads.md) |
| Commit subjects already on disk | [Local Git](skills/datasets-frontier-prefetch/references/local-git.md) |
| Short questions answered by several agents | [Grouped questions](skills/datasets-frontier-prefetch/references/meaning-packets.md#grouped-questions) for [Bare Agents](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/plugins/bare-agents) |

Prefetch never launches an agent. Read each packet before you share it: exclusions check file names, so they can miss sensitive text inside an ordinary file.

## Keep a project in RAM

For repeat searches of one project, a lane keeps its index in RAM. Install the [optional local model and runtime](skills/datasets-frontier-prefetch/references/meaning-packets.md#add-meaning-ranking) first and put its folder in place of `MODEL`. Keep the lane folder outside the project it indexes.

```sh
python -I -B skills/datasets-frontier-prefetch/scripts/lane.py open skills/datasets-frontier-prefetch/scripts ../../../demo-lane --model MODEL --gpu-idle 30
python -I -B skills/datasets-frontier-prefetch/scripts/lane.py status ../../../demo-lane
```

`open` can exit 0 with only a count. Search the index when both `held` and `live` are true. If neither is true, read `why_not_held`. If they disagree, inspect `notice` and confirm ownership before acting. The keyword search above works without a holder.

```sh
python -I -B skills/datasets-frontier-prefetch/scripts/meaning_packet.py --root skills/datasets-frontier-prefetch/scripts --live-index ../../../demo-lane/index --report benchmarks/question.md --out-dir ../../../live-packets --code-first
python -I -B skills/datasets-frontier-prefetch/scripts/bridge.py ../../../demo-lane/index confirm PATH LINE "the quoted words"
python -I -B skills/datasets-frontier-prefetch/scripts/lane.py changed ../../../demo-lane
python -I -B skills/datasets-frontier-prefetch/scripts/lane.py close ../../../demo-lane
```

- `confirm` checks a quote against the file on disk now. Search alone can miss an edit that keeps a file's size and time.
- `changed` lists the files that changed since the lane opened.
- `close` frees the RAM. Close your own lane when its last reader has finished unless its owner wants it kept warm. The index on disk stays for reuse and holds source text, so keep it private.

[Refresh, compare, close and limits](skills/datasets-frontier-prefetch/references/live-directory.md)

## Run the tests

From `plugins/prefetch` in a development checkout, use a Python environment with the test dependencies.

```sh
python -m pip install pytest numpy
python -m pytest -q -rs tests
```

There is one test file for each script, and one each for shared rules, the replay benchmark and the links in the guides. They work offline. `-rs` lists each skipped test and why, such as a check that needs Linux.

**1.15.4** · [Skill](skills/datasets-frontier-prefetch/SKILL.md) · [Full guide](skills/datasets-frontier-prefetch/references/full-guide.md) · [Development history](https://github.com/Achillesfeel/Datasets-Frontier-Prefetch/blob/deda53b596e8a40a501a53f97aededf629657fe0/docs/HISTORY.md) · [Changelog](CHANGELOG.md) · [MIT licence](LICENSE)
