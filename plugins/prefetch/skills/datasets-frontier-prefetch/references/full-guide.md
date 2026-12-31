# Prefetch operations

Start with the [short guide](../SKILL.md). For any script's options, run `python -I -B "${CLAUDE_SKILL_DIR}/scripts/NAME.py" --help`. Each command gives its script as `"${CLAUDE_SKILL_DIR}/scripts/NAME.py"`, so it runs from any folder. Claude Code fills that name in on the skill page only. When you run a command from this page by hand, substitute the skill folder's full path, or set a shell variable of that name first. In a clone the skill folder is `plugins/prefetch/skills/datasets-frontier-prefetch`. Use local commands only on authorised data.

- One or two known reads are usually quicker directly.
- Use [whole files](job-packets.md) for a change to known text. This is a complete snapshot of each listed file with a hash manifest. A Bare Agents workflow creates this snapshot for you.
- Before a fix, a review or an agent's brief, [fetch a head start on the job](packets.md#a-head-start-on-a-job) in one command.
- For only the places a brief names, use a [code packet](packets.md). It holds excerpts around the named lines, so open the file for anything beyond them. For a broad overview, use a folder packet.
- When every line of a tree must reach some reader, cut it into [chunk packets](chunk-packets.md). A folder packet shows only the start of each file.
- When a reader with no tools needs the output of a few read-only commands, write [staged commands](staged-commands.md). `stage.py` is the only script here that runs commands, so read that page's checks first. For several known local steps of your own, see [batch local work](batch-local-work.md).
- For questions with unknown locations, use [meaning packets](meaning-packets.md). Keywords alone need no model or index: use them for a few quick questions on a small tree. Use a [live directory](live-directory.md) when repeated batches should reuse one embedding index held in RAM. For one question of a saved index with no holder running, use [`index.py query`](live-directory.md#search-a-saved-index-once).
- For a small set of commits in a clone, use [local Git](local-git.md). Batch independent remote reads with the [GitHub helper](github-reads.md).
- A packet is source material. Check the coverage, freshness, permission boundary and content before use. A size warning does not start workers or approve spending.
- Release notes are in `CHANGELOG.md` and the development history is in `docs/HISTORY.md`. Both sit at the plugin root, two folders above this skill folder.

## Script first

- Count, hash and check by script before any model reads. It costs no model reading and is often the answer. Give model readers only what is left.
- Write one script that does the whole read, then look at the result once. Many small tool calls each pay for the whole context again.
- Deduplicate the reading list by content before any model reads. In one tree of 135,609 files this excluded 28.7 of 33.9 GB from the read and left 21 folders for readers. Leave the original files in place.
- When an agent would open three or more files, a folder or a brief by hand, gather them first.
- When many agents need the same lookup, run it once with one script and hand every agent the result as a file.
- Avoid any search likely to run past two minutes. Whole-drive scans ran too long, and the index from `count.py` replaced them.
- Extend an index already built rather than starting again. A second single-thread hash of 18 GB repeated `count.py`'s work.
- Search live skill folders only. Archived `SKILL.md` copies flood searches (about 10,000 of about 13,225 on one disk).

## Everything for one job

```bash
python -I -B "${CLAUDE_SKILL_DIR}/scripts/packet.py" --root "<project>" --brief "<job>/BRIEF.md" --out "<job>/PREFETCH.md" --for job --command "python -m unittest tests.test_x"
```

- Use `--for slice` for a small, targeted change and `--for job` when the work also has to check the history, correct the docs and be written up.
- The brief may name a line, a function or nothing. [What each one fetches](packets.md#a-head-start-on-a-job)
- Give the packet to an agent in its prompt, or to a [Bare Agents](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/plugins/bare-agents) workflow in its `context` key.
- Build one wider packet for a `needs_context` answer with `--missing-from NAME.answer.md`. Stop there. For an answer that Bare Agents' `run_oneshot.py` wrote, keep it in its run folder and use it only if the latest matching `results.jsonl` receipt shows a successful run and an accepted contract. The [second-pass rules](packets.md#a-head-start-on-a-job) cover standalone human answers, recovered answers and older receipts.

## Meaning packet

Write one Markdown file per question in `reports/`. Each `reports/NAME.md` produces `packets/NAME.md`. Add `--wide-bytes` to also get `packets/wide/NAME.md`, a second packet at that byte size from the same search.

```sh
python -I -B "${CLAUDE_SKILL_DIR}/scripts/meaning_packet.py" --root project --reports-dir reports --out-dir packets --code-first --max-bytes 8000 --wide-bytes 24000
```

This uses the local model on the fastest device, usually the GPU. Add `--live-index LANE/index` to search the index of an open [lane](#keep-a-live-project) instead, or `--keywords-only` to skip the model. Put reports and packets in the private folder described in [Safety](#safety). Read failed rows before continuing. Use [grouped questions](meaning-packets.md#grouped-questions) for several related lookups.

## Code packet

Without `--for`, `packet.py` holds only the places a brief names and the tests that mention those files.

```bash
python -I -B "${CLAUDE_SKILL_DIR}/scripts/packet.py" --root "<project>" --brief "<job>/BLOCK.md" --command "python -m unittest tests.test_x"
```

- `--root` is the folder the brief's paths belong to. Paths in the brief must resolve inside that root. The brief itself can live elsewhere.
- `--command` is a test or run command for the agent, copied verbatim. Repeat it for more.
- The packet is written as `PREFETCH.md` beside the brief. An earlier packet there is replaced; any other file is refused. Give `--out` to write it outside the project. For many briefs at once, pass `--list-file`.

It holds the commands, the numbered lines around each named line, and the test lines that mention each named file, under `--max-bytes` (default 24,000).

For an agent that can open files, put this line in its prompt. Replace `<job>` with the brief's folder, written as a path the agent can open.

> Read `<job>/PREFETCH.md` first: it holds the code and tests your brief names, with line numbers. Open a file only for what the packet lacks.

A reader with no tools cannot open the file. Give it the packet in its prompt and leave this line out. See [Ask a reader](#ask-a-reader).

## Folder packet

A folder packet answers "what is this and what matters in it".

```bash
python -I -B "${CLAUDE_SKILL_DIR}/scripts/folder_packet.py" --out-dir packets "<folder 1>" "<folder 2>"
```

When this chat will read the packet itself, add `--max-bytes 60000` to the command above before you run it, because a chat carries what it reads on every later call. Then open `packets/<folder name>.md`. The default 300,000-byte packet lists a two-level tree and file types. It includes up to 2,500 bytes from each eligible text file until the packet fills. Check the headings and last line for clipped or omitted files.

When you give a folder packet to [another AI reader](#ask-a-reader), add this line to its prompt file:

> Say what you could not tell from the packet.

## Ask a reader

Give the reader a packet instead of tools to search with. On the same 12 repair jobs, Sonnet passed 58% from a 24,000-byte search packet at 2.5 US cents a run. As an agent that searched for itself it passed 50% at 2.3 to 2.9 times the cost, not counting a memory file those agents carried. The agent costs more because it re-reads its context at every step. With the exact code in the packet it passed 65% at 1.9 US cents, so a narrower packet is worth the effort for its cost alone. The report names twelve jobs but omits the attempt count per condition. The percentages are historical estimates and the gaps could be chance.

The chat that launches the readers runs these scripts, or a doer does it for that chat. The readers get the packet in their prompt and need neither this skill nor a tool.

If the task needs judgement, use `run_oneshot.py` from [Bare Agents](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/tree/main/plugins/bare-agents). Ask the user for the model and the per-reader budget, then run `--plan` with both and show the user the plan. Launch a reader only after the user approves that plan. If Bare Agents is not installed, ask the user whether to install it or use [the plain command](#without-bare-agents).

**A doer that carries this skill** is a tool-using Bare Agents worker, the orchestrator. Its brief gives the full path of this skill, the one `run_oneshot.py` command it may call, the maximum batches and a time limit. Within those it may:

- build one packet per unit with one Prefetch command, without reading the project itself
- fire one no-tools reader per packet with that command
- build one wider packet with `--missing-from` for each `needs_context` answer whose receipt passed, and ask a fresh reader once
- hand back a table.

Its readers spend outside its own budget. The user approves one total first, covering the doer, its skill discovery, every probe and all reader batches. Nothing in the launchers limits how many batches it starts, so the brief must. Bare Agents' [Run it](https://github.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/blob/main/plugins/bare-agents/skills/datasets-frontier-bare-agents/references/full-guide.md#run-it) has the launch.

The rules for each kind of question:

- **One packet.** Use `--packet` with `--prompt-file`. For a single structured reply use `--contract`. Check the cited lines against the packet and current source. A job or slice can take the saved `needs_context` reply via `--missing-from`.
- **Grouped questions.** Use [`questions.py pack`](meaning-packets.md#grouped-questions) on the meaning packets. Omit `--contract` because the group returns an array. Keep the manifest and `JOB/out/results.jsonl`. Run `questions.py check PACKETS JOB --root PROJECT`. Use `--retry` with the checked result for a second group.

Drop any answer whose quote does not match and tell the user which ones. A matching quote can still support a mistaken conclusion. Recheck the behaviour. Launch a reader again only with the user's approval: a plan they approved that names the second pass and its allowance counts, and anything beyond it needs a new yes.

### Without Bare Agents

When Bare Agents is not installed and the user approves the model and the spend, the Claude Code command line can run one reader. Join the instructions and the packet into `prompt.md`. Keep every flag: each keeps something out of the reader's context.

```bash
claude -p --model haiku --tools "" --disable-slash-commands --strict-mcp-config --mcp-config '{"mcpServers":{}}' --setting-sources "" --system-prompt "You are a careful reader." --max-turns 1 --max-budget-usd 0.2 < prompt.md > answer.md
```

- In PowerShell 7.3 or later, pipe the prompt in: `Get-Content prompt.md -Raw | claude -p ... > answer.md`. Earlier versions strip the quotes, so use Git Bash there.
- Nothing here checks the start load, records the cost or saves a cut-off answer. Bare Agents does all three.
- With no command line, as in a claude.ai chat, read the packet in the chat.

### Get more from a reader

- **Size the packet in tokens, not megabytes.** Numbered code runs at about 2.4 bytes a token, and notes, tables and logs at about 1.7. Keep it under about 800,000 tokens for a model with a million-token window: about 1.9 MB of code or 1.36 MB of notes. In one run, 12 of 16 packets of notes at 2 MB were refused as too long.
- **Haiku can find things in a big packet.** It found 99 of 100 planted markers in packets of 0.5 to 2.3 MB of code. For pulling a lot of reading together, prefer Sonnet.
- **Work out the cost first** and put it in the plan.
- **Cap the answer's length in words.** A reader that runs out of budget is paid for and saves nothing.
- **Use two passes on a whole job.** The reader answers, a script runs the answer, and a second prompt carries what the script found.

## Keep a live project

Use a lane when repeated batches need one tree. The whole procedure, from opening the lane to reading its closing page, is in [work a lane from open to close](live-directory.md#work-a-lane-from-open-to-close). Put the lane in a [private folder](#safety). The same page covers the lower-level `count.py`, `index.py`, `holder.py` and `bridge.py` commands.

## Safety

Check the source root, reports, briefs and file lists before use. Keep reports, packets, other outputs, lane directories and indexes in a private folder outside the project. Private means only you can read it.

The [exclusions](packets.md#secrets) cover names such as `.env`, `*.pem`, `*.key`, `credentials*` and `token.json`, plus folders such as `credentials`, `.ssh`, `.aws`, `.gnupg` and `.kube` below the root. They do not redact the contents of reports, explicit inputs or ordinary source files. Inspect each packet before sharing it.

## GitHub reads

```bash
python -I -B "${CLAUDE_SKILL_DIR}/scripts/prefetch.py" --jq .state "repos/OWNER/REPO/pulls/NUMBER1" "repos/OWNER/REPO/pulls/NUMBER2"
```

`prefetch.py` runs `gh api` GET requests in parallel through the existing `gh` login.

- Results come back in input order by default. With `--jsonl`, rows arrive as they finish.
- Each failed request has its own row.
- `--paginate` fetches further pages.
- `--max-bytes` caps response size.
- `--deadline` sets when it stops. If the rate limit is spent, it waits only when the reset comes before the deadline.

What to do:

- Run the batch directly. See [GitHub reads](github-reads.md#read-a-batch) for what to do when `gh` is missing or logged out.
- Write the full `owner/repo` in every endpoint, and check each row before depending on it.
