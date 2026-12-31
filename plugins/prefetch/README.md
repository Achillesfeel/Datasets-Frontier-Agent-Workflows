<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.png">
  <img src=".github/assets/banner-light.png" alt="Datasets Frontier Prefetch" width="100%">
</picture>

# Datasets Frontier Prefetch

**Collect the code and tests behind a question in one file.**

Start from a file, a function or a description of the problem. Prefetch includes the original paths and line numbers so you can check the result. Repeated searches can share a local index. The Python scripts make no paid model calls. One script, `stage.py`, runs the commands you list for it. The others only read. A packet can still contain private text, so read it before sending it to a worker.

[Install](#install-in-claude-code) · [Fetch a whole job](#fetch-a-whole-job) · [Search by question](#search-by-question) · [Cut a whole tree](#cut-a-whole-tree-into-parts) · [Stage commands](#stage-the-output-of-commands) · [Choose a route](#choose-the-shortest-route) · [Keep a project in RAM](#keep-a-project-in-ram) · [Pair with Bare Agents](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/plugins/bare-agents)

[Development history](docs/HISTORY.md) · [Claude project notes](.claude/CLAUDE.md) · [How the two plugins fit together](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/architecture.md) · [Shared evidence](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/evidence.md)

## Install in Claude Code

Add the Agent Workflows marketplace once, then install Prefetch.

```text
/plugin marketplace add Achillesfeel/Datasets-Frontier-Agent-Workflows
/plugin install datasets-frontier-prefetch@datasets-frontier-agent-workflows
```

If you already use Prefetch, check the source of your installed plugin before switching. The earlier standalone Prefetch repository was its own marketplace, so a copy from there is listed as `datasets-frontier-prefetch@datasets-frontier-prefetch`. The earlier Bare Agents repository listed Prefetch too, so a copy from there is `datasets-frontier-prefetch@datasets-frontier-bare-agents`. Keep one enabled copy, counting those and any older `prefetch` installation. [How to switch](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/docs/architecture.md#using-an-existing-installation). The commands and job format are unchanged.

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

A brief can also name an exact range, such as `skills/datasets-frontier-prefetch/scripts/prefetch.py:1-40`. The packet shows those lines as asked. Add `--depth 2` to a `--for` command to see who uses the users and what the called code calls. Each hop is matched by name, so treat it as where to look.

The move into `plugins/prefetch` changed the file paths. To see earlier changes to `packet.py`, run `git log c1da3da -- skills/datasets-frontier-prefetch/scripts/packet.py` from the repository root. The [development history](docs/HISTORY.md) links earlier release notes to the measurements that changed the code.

On 48 past changes, with one changed line named, `--for job` held 74 of the 149 other files those changes went on to touch, against 31 without it. [What it finds and misses](skills/datasets-frontier-prefetch/references/packets.md#a-head-start-on-a-job)

### Search by question

When you don't know which file to name, ask in plain words:

```sh
python -I -B skills/datasets-frontier-prefetch/scripts/meaning_packet.py --root skills/datasets-frontier-prefetch/scripts --report benchmarks/question.md --out-dir ../../../demo-packets --keywords-only --code-first --max-bytes 8000 --wide-bytes 24000
```

Expect one row with `"ok": true` and `"method": "keywords"`. The question in `benchmarks/question.md` is about rate limits, so look in `../../../demo-packets/question.md` for the numbered code that handles one. If the small packet misses it, open `../../../demo-packets/wide/question.md`. Both come from the same search.

Keywords need no model. On twelve test questions, the small packet held the right line for 9 and the wide one for 11. [Method and results](benchmarks/README.md)

### Cut a whole tree into parts

When every line must reach some reader, cut the files by line count. The output folder must be new or empty, and outside the folder you cut.

```sh
python -I -B skills/datasets-frontier-prefetch/scripts/chunk_packets.py --root skills/datasets-frontier-prefetch/scripts --chunk-lines 300 --include "*.py" --out-dir ../../../demo-chunks
```

Expect one row per packet and a last row with `"summary": true` that counts the files, packets, lines and bytes. `--slice FILE:START-END --out FILE` packs one exact range instead. [Chunk packets](skills/datasets-frontier-prefetch/references/chunk-packets.md)

### Stage the output of commands

A reader with no tools cannot run `git log`. `stage.py run` runs a list of read-only commands once and writes what they printed as one packet. It refuses a list that plainly deletes, pushes or installs, but it is not a sandbox, so list only commands that read. `--plan` shows what would run and runs nothing.

```sh
echo '[{"name": "recent commits", "argv": ["git", "log", "-5", "--oneline"]}]' > ../../../demo-commands.json
python -I -B skills/datasets-frontier-prefetch/scripts/stage.py run --commands ../../../demo-commands.json --cwd . --plan
python -I -B skills/datasets-frontier-prefetch/scripts/stage.py run --commands ../../../demo-commands.json --cwd . --out ../../../demo-staged.md
```

Read `../../../demo-staged.md` before you share it: command output can hold private text. [Staged commands](skills/datasets-frontier-prefetch/references/staged-commands.md)

## Choose the shortest route

| When you need | Use |
|---|---|
| A known line or two | Read the file directly |
| A head start on a fix: code, callers, tests, docs, history | [One command before you start](skills/datasets-frontier-prefetch/references/packets.md#a-head-start-on-a-job) |
| A file mentioned in a brief | [Code packet](skills/datasets-frontier-prefetch/references/packets.md) |
| A complete set of files for a patch | [Whole files and a hash manifest](skills/datasets-frontier-prefetch/references/job-packets.md) |
| Every line of a tree, or one exact line range | [Chunk packets](skills/datasets-frontier-prefetch/references/chunk-packets.md) |
| Every document of a folder whole, under ids to check answers against | [Whole documents](skills/datasets-frontier-prefetch/references/doc-packets.md) |
| The output of read-only commands for a reader with no tools | [Staged commands](skills/datasets-frontier-prefetch/references/staged-commands.md) |
| Relevant code without knowing file names | [Meaning packets](skills/datasets-frontier-prefetch/references/meaning-packets.md) |
| Many searches of one project | [An index kept in RAM](#keep-a-project-in-ram) |
| One question of a saved index, with no holder running | [`index.py query`](skills/datasets-frontier-prefetch/references/live-directory.md#search-a-saved-index-once) |
| A large tree and its likely copies | [Count and inspect the gaps](skills/datasets-frontier-prefetch/references/live-directory.md#count-first) |
| Which files of one folder are also in another, or in a Git clone | [Compare folders](skills/datasets-frontier-prefetch/references/index-compare.md) |
| Several independent GitHub reads | [Batch read-only requests](skills/datasets-frontier-prefetch/references/github-reads.md) |
| Every open pull request, with merge state and checks | [Pull request table](skills/datasets-frontier-prefetch/references/pr-table.md) |
| A finished page checked for missing files and wrong quotes | [Check pages](skills/datasets-frontier-prefetch/references/check-pages.md) |
| Commit subjects already on disk | [Local Git](skills/datasets-frontier-prefetch/references/local-git.md) |
| Several known local steps in few tool calls | [Batch local work](skills/datasets-frontier-prefetch/references/batch-local-work.md) |
| Short questions answered by several agents | [Grouped questions](skills/datasets-frontier-prefetch/references/meaning-packets.md#grouped-questions) for [Bare Agents](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/plugins/bare-agents) |

Prefetch never launches an agent. Read each packet before you share it: exclusions check file names, so they can miss sensitive text inside an ordinary file.

## Keep a project in RAM

For repeat searches of one project, a lane keeps its index in RAM. The process that keeps it there is the holder. This part is not free to try as typed: it needs a local model. Install the [optional local model and runtime](skills/datasets-frontier-prefetch/references/meaning-packets.md#add-meaning-ranking) first and put its folder in place of `MODEL`. Keep the lane folder outside the project it indexes.

```sh
python -I -B skills/datasets-frontier-prefetch/scripts/lane.py open skills/datasets-frontier-prefetch/scripts ../../../demo-lane --model MODEL --gpu-idle 30
python -I -B skills/datasets-frontier-prefetch/scripts/lane.py status ../../../demo-lane
```

`--gpu-idle 30` frees the graphics card after 30 idle seconds. That is also the default.

`open` can exit 0 with only a count. Search the index when both `held` and `live` are true. If neither is true, read `why_not_held`. If they disagree, inspect `notice` and confirm ownership before acting. The keyword search above works without a holder.

```sh
python -I -B skills/datasets-frontier-prefetch/scripts/meaning_packet.py --root skills/datasets-frontier-prefetch/scripts --live-index ../../../demo-lane/index --report benchmarks/question.md --out-dir ../../../live-packets --code-first
python -I -B skills/datasets-frontier-prefetch/scripts/bridge.py ../../../demo-lane/index confirm PATH LINE "the quoted words"
python -I -B skills/datasets-frontier-prefetch/scripts/lane.py changed ../../../demo-lane
python -I -B skills/datasets-frontier-prefetch/scripts/lane.py close ../../../demo-lane
```

- `confirm` checks a quote against the file on disk now. Search alone can miss an edit that keeps a file's size and time.
- `changed` lists the files that changed since the lane opened.
- After `close`, `index.py query ../../../demo-lane/index "plain words" --top 8 --model MODEL` still searches the saved index once. It prints ranked `path:first-last` pointers, not code.
- `close` frees the RAM. Close your own lane when its last reader has finished, unless you were asked to keep it warm. Ending a single search leaves the holder running. The index on disk stays for reuse and holds source text, so keep it private.

[Refresh, compare, close and limits](skills/datasets-frontier-prefetch/references/live-directory.md)

## When to use it

For one known line, open the file. If a report gives you a symptom and no filename, search by question. On a set of 54 bug reports with 24,000-byte packets, preferring implementation files (`--code-first`) raised keyword hits from 37 to 48. Adding a small local model brought that to 49. A hit means the faulty line appeared in the packet. These are reported results: some of the source trees are private, so they cannot be rerun from here. [The full comparison](skills/datasets-frontier-prefetch/references/meaning-packets.md#what-ranking-found)

For repeated queries, compare the cost of opening a saved index with the cost of building it. On a smaller 12-question fixture, reusing an open index took 1.215 s per batch after a 5.525 s open. Keywords alone took 0.151 s. Each batch time is the median of three. [The recorded runs](benchmarks/observations.json) and [the benchmark limits](benchmarks/README.md)

## Codex

The plugin carries a Codex manifest and skill card. Nobody has loaded it in Codex. [What is untested](docs/CODEX.md)

## Run the tests

From `plugins/prefetch` in a development checkout, use a Python environment with the test dependencies.

```sh
python -m pip install pytest numpy
python -m pytest -q -rs tests
```

There is one test file for each script, and one each for shared rules, the replay benchmark and the guides. They need nothing from the rest of the repository. They work offline. `-rs` lists each skipped test and why, such as a check that needs Linux.

**1.16.0** · [Skill](skills/datasets-frontier-prefetch/SKILL.md) · [Full guide](skills/datasets-frontier-prefetch/references/full-guide.md) · [Development history](docs/HISTORY.md) · [Changelog](CHANGELOG.md) · [MIT licence](LICENSE) · [Both plugins](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows#readme) · [Contributing](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/CONTRIBUTING.md#offline-checks)
