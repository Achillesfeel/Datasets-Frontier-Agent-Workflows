# `engine.py`

**Keeps AI workers loaded, sends them in waves, and filters their answers to one ranked list of about 10.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 31 Dec 2026 | 1,024 lines at first, at most 1,039 | 2 | Its job is listed under `loop.py` (standing crew only in `trace.py`, fan-out in `send.py`) |

## How it works

```text
goal + project files
 │
 ▼
gather: run commands, read files, cut into slices
 │      (plain words decide the order until the Prefetch
 │      lane is up; after that, closest in meaning to the
 │      goal go first)
 ▼
30 Haiku draft ─► script check
 ▼
8 Sonnet drop wrong ones, finish the rest ─► script check
 ▼
3 Opus do the same ─► script check
 ▼
1 Fable only picks and orders
 ▼
about 10 outputs
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Memory for one loaded worker, on Linux (note in the code; how it was measured is not recorded) | not recorded | 79 MB |

## How it was tested

Nobody tested it, as far as the records show.

The speed and quality gains from the 12:32 change on 31 Dec 2026 are unmeasured.

## Where it broke

No failure on record.

## Worth keeping

No part is proven to help yet.
Worth a look for many drafts on one project: the script check drops places not found in the files, and drops repeats.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 1024 | 12:20: standing background engine, reused wiped workers, tiered waves, script gate, loops, live monitor |
| 2026-12-31 | better | 1039 | 12:32: keeps plausible findings, shows file tops and wider context, reads tests last |
| 2026-12-31 | bloat | 1039 | 12:32: adds stages.json, a record of what each stage let through |

### Every version on record: 2

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2246 | 2026-12-31 | 1039 | `git show 8e03727315:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/engine.py` |
| 2260 | 2026-12-31 | 1024 | `git show ba8a3dd2bc:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/engine.py` |

### What the old guides said about it: 38 lines

Commands here are the old ones, kept to read.

- **rule:** A process is owned only via a verified root with same UID and parent born no later than child; CPU history keyed by app, PID, start and image so recycled or exec'd processes inherit none; runs as a regular user, not root (de05427d__the private Claude Boost repository.md, number 4679)
- **rule:** Starts in observation; targets `shared` (default), `claude`, `chatgpt`; one lease only while a selected app is open; sampling failure or helper exit releases it and disarms (de05427d__the private Claude Boost repository.md, number 4679)
- **number:** Defaults: refresh every 3000 ms when armed, CPU rate needs ≥500 ms elapsed, root rediscovery every 60 s, capability probe every 10 s, 12 parallel Linux /proc scanners (de05427d__the private Claude Boost repository.md, number 4679)
- **procedure:** Read a process's disk (I/O) priority with ntdll NtQueryInformationProcess class 33 and set it with NtSetInformationProcess class 33 (0 very low, 1 low, 2 normal); lowering it for another process of the same user needs no administrator rights (the private Claude Boost repository.md, number 4679)
- **procedure:** Read idle time per logical CPU (100 ns units since boot) with NtQuerySystemInformation class 8, using 48 bytes per CPU with idle time in the first 8; return null if it cannot be read (the private Claude Boost repository.md, number 4679)
- **procedure:** Read a process's default CPU sets with GetProcessDefaultCpuSets (buffer of 256); set them with SetProcessDefaultCpuSets, passing null and 0 to clear (the private Claude Boost repository.md, number 4679)
- **procedure:** Open the thread, confirm it belongs to the expected PID, then read or set its level (-15..15, 0 normal, 2 highest; int.MaxValue if unreadable); optionally set only if the current level still equals an expected value (the private Claude Boost repository.md, number 4679)
- **procedure:** Use GlobalMemoryStatusEx to get available and total physical MB, available commit MB and commit limit MB; all zero on failure (the private Claude Boost repository.md, number 4679)
- **rule:** Every process that owns a visible top-level window is never treated as "Claude's work", because the user is looking at it (the private Claude Boost repository.md, number 4679)
- **rule:** Children born after a parent was lowered, raised or disk-braked inherit that state, so the time of each change is recorded (the private Claude Boost repository.md, number 4679)
- **rule:** A new long-running hog may lead only after the crowd check has seen it; a process seen using more than BurstCores at once never goes a notch up again (the private Claude Boost repository.md, number 4679)
- **rule:** Only observes owned app trees and holds an idle inhibitor; never changes a target's process or priority, because Windows priority policy has different privilege and restore semantics on Unix. (claude-boost.md, number 4687)
- **rule:** Ownership needs a trusted root, same UID and plausible parent birth order; recycled PIDs, changed start time or image get no CPU history; Electron `--type=` helpers are not roots; root UID or platforms other than Linux/macOS are refused. (claude-boost.md, number 4687)
- **procedure:** Find Claude (team Q6L2SF6YDW, com.anthropic.claudefordesktop), ChatGPT (2DC432GLL2, com.openai.chat or com.openai.codex), Codex (2DC432GLL2, com.openai.codex) in /Applications and ~/Applications; codesign verify bundle (cached by file stamp) and each running PID, then resample ps and drop PIDs whose start, image or uid changed. (claude-boost.md, number 4687)
- **procedure:** Roots come from OS packages claude-desktop / chatgpt (dpkg-query or rpm): ELF next to resources/app.asar or named by the .desktop Exec, root-owned, not group/other writable, executable; no PATH lookup or user paths. Sample /proc (12 parallel scanners), check exe dev/inode, re-read stat to reject changed processes. (claude-boost.md, number 4687)
- **procedure:** Inhibitor: macOS `caffeinate -i`, Linux `systemd-inhibit --what=idle --mode=block`, running `/bin/sh -c 'printf "ready\n"; exec /bin/cat >/dev/null'` so closing stdin (stop, crash, force-quit) releases it; on macOS confirm via `pmset -g assertions` (8 tries, 125 ms apart). Stop escalates stdin end, SIGTERM, SIGKILL at 1 s steps. (claude-boost.md, number 4687)
- **rule:** Starts observing; lease only while armed, capable and a selected app is open; sampling failure or helper exit releases it and disarms; unconfirmed stop stays actionable and is retried. Timings: poll 3 s, discovery refresh 60 s, capability probe 10 s, CPU advance ≥500 ms, ready timeout 5 s. (claude-boost.md, number 4687)
- **procedure:** Tests use a fake adapter to cover ownership, Linux stat parsing (parentheses, zombies), macOS parsing and signature verification, single lease and release, PID recycling, capability/OS denial, sampling failure, helper exit, command ordering and stop retry. (claude-boost.md, number 4687)
- **rule:** Claude only / ChatGPT only boost the other app while the chosen one is not running; everything an app's engine runs counts (MCP servers, plugin tools, Codex command runner, node_repl, computer use); browsers, Claude-in-Chrome bridge and browser extension hosts are left alone (R4, R5) (claude-boost-for-windows-1-5-1.md, number 4691)
- **procedure:** `engine.py fire "WHAT YOU WANT" --root "PROJECT" --cap-usd APPROVED_USD` then `engine.py show` (also `frontier.py fire\|show\|watch\|stop`); `fire` returns a wave name at once; `--wait` prints outputs when ready; `watch`, `watch --once`, `watch --json` (engine.md, number 2243)
- **procedure:** Stages: load (`up`, `--wide N`, `--lanes N`); gather (`--run "cmd"`, `--root`, `--files`, `--slice LINES`); draft haikus (first number of `--shape`); gate (places looked up in files, repeats dropped by meaning); refine Sonnets then Opuses once a few drafts are in (next two numbers); pick by Fable answering numbers only, script prints text (`--want N`, `--lines N`) (engine.md, number 2243)
- **procedure:** Shapes: idea/writing: no `--root`, each haiku its own angle; part of project: `--root PROJECT --files src/`, default 30,8,3,1; whole project: add `--loop 0` (until every slice read once; slow-worker leftovers go to a later wave); small real things: `--shape 1000,30,4,1 --slice 15` (one answer or none) (engine.md, number 2243)
- **rule:** One background process keeps loaded no-tool, memoryless workers, wiped between jobs; Lane = project Prefetch holds in memory/GPU (engine.md, number 2243)
- **rule:** Ask for one small thing and say what a good output holds (input, what goes wrong, fix) (engine.md, number 2243)
- **rule:** Models still think and it cannot be switched off; workers run at low effort, told first instinct; `up --careful` lets them take time (engine.md, number 2243)
- **rule:** Width limited by memory and processor: allow 90 MB a worker; workers are reused (engine.md, number 2243)
- **rule:** First wave on a project does not wait for the lane; uses plain words until it is up (engine.md, number 2243)
- **rule:** Never starts a wave that could pass `--cap-usd` (total while up, set at start; use the user's approval); stops sending at first usage-limit reply (engine.md, number 2243)
- **rule:** Workers cannot change anything, but file slices go to models: exclude private with `--files`; outputs/receipts in `~/.frontier/engine`; stops after 30 idle minutes and closes its lanes (engine.md, number 2243)
- **rule:** An output is a lead, not a proof (engine.md, number 2243)
- **number:** A loaded worker begins answering in about half a second (engine.md, number 2243)
- **number:** 31 Dec 2026, 4-core 16 GB Linux, no GPU: names (30,8,3,1) 6 s, 8 outputs, US$0.11; fire-assessor jobs during a loop 11 s, 10 outputs, US$0.17; looped bugs 16–25 s a wave, new about every 11 s, ~US$0.26 a wave; 1000,30,4,1 112 s, 20 outputs, US$2.37 (engine.md, number 2243)
- **number:** Of those 20 outputs, two false alarms, about a dozen fixed that day (engine.md, number 2243)
- **number:** 28 past fixes rewound (~20,000 lines), one 400,40,6,1 wave; right place = same file within 8 lines (random ≈4). Right drafts/end, same-fault drafts/end: strict "drop wrong, vague, trivial" 11/4, 2/2; strict with file tops and more lines 10/8, 3/3; "keep what could be right" 11/10, 4/4; one run each; most fixes never drafted (engine.md, number 2243)
- **branch:** Three middle-model instructions tried (strict, strict with more context, soft); no version lost a draft matching the fault, so softer wording is not shown to find more, only lets more through (engine.md, number 2243)
- **number:** `up --careful` about three times slower in one trial (engine.md, number 2243)
- **number:** 1,000 drafts went through 89 workers (engine.md, number 2243)
- **idea:** No run with a graphics card has been timed (the card speeds the lane and output comparison, not the models) (engine.md, number 2243)
