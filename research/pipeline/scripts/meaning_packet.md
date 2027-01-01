# `meaning_packet.py`

**It picks the code a plain-words bug report is probably about, when the report names no file.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 4 Dec 2026 | 384 lines at first, 1,267 at most | 16 | `pack.py` does its job today, with words (`--each` for several) |

## How it works

```text
report in plain words + project folder
   │
   ▼
cut files into 40-line pieces
   │
   ├─► rank by matching words ───────────────┐
   └─► rank by meaning (if models are there) ┤
                                             ▼
                                   join the two rankings
                                             │
                                             ▼
                        packet: best pieces, up to a size limit
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Faulty line in packet (54 bugs, 24,000 bytes, version 1.3) | 33, words only | 47, words + 2 models |
| Haiku named file and line (same 54 bugs) | 31, words only | 45, words + 2 models |
| Bigger packet (54 bugs, words + 2 models) | 47, at 24,000 bytes | 51, at 60,000 bytes |
| One model alone (54 bugs, first run) | 38, jina code | 41, bge-small |
| Code files first (54 bugs, words only, rebuilt code, 24 Dec) | 37 | 48 |
| Small model added (same setup, code files first) | 48 | 49 |
| Version 1.13.2 (54 bugs, 24,000 bytes, 25 Dec) | not recorded | 48, in 3 seconds |
| Saved model results, second run | 372 texts processed | 2, identical packets |
| Text ranking on graphics card (one laptop) | processor | 10 times faster |
| Token length, 128 to 256 (meaning alone, 54 bugs) | 30 placed, 385 chunks a second | 35 placed, 174 chunks a second |
| Token length, 256 to 512 (same test) | 35 placed, 174 chunks a second | 41 placed, 56 chunks a second |
| Commit-title replay (197) | 83, keywords, about 2 s | 102, meaning search, about 24 s |

## How it was tested

**1. Words against words + models, 4 Dec 2026**
- **Tested on:** 54 real bugs, file names removed, one laptop with an 8 GB card
- **Against:** matching words only
- **Run by:** Haiku with no tools, as the reader
- **Judged by:** was the faulty line in the packet, and did Haiku name it
- **Result:** 33 rose to 47 in the packet, and 31 rose to 45 named
- **Falls short:** one measured example. Not compared with an agent searching for itself
- **Verdict:** thin, but it does show the models helped on this set
- **Source:** `references/meaning-packets.md` lines 158–160, commit `c31aa989`

**2. Code files first, 24 Dec 2026**
- **Tested on:** the 54 bug reports on rebuilt code, 24,000 bytes
- **Against:** the same search without `--code-first`
- **Run by:** not recorded
- **Judged by:** was the faulty line in the packet
- **Result:** 37 rose to 48 on words only. A small model took it to 49
- **Falls short:** no reader result. Some code is private, so others cannot rerun it
- **Verdict:** thin
- **Source:** `docs/HISTORY.md` line 35

**3. Version check, 25 Dec 2026**
- **Tested on:** 54 bugs from the owner's own code, 24,000 bytes
- **Against:** other versions only (1.13.1 gave the same figures)
- **Run by:** not recorded
- **Judged by:** bugs found, and time
- **Result:** 48 of 54, in 3 seconds
- **Falls short:** does not show it beats working without the script
- **Verdict:** can't tell whether it helps
- **Source:** record of 25 Dec 2026, private code

**4. Graphics card speed, date not recorded**
- **Tested on:** text ranking on one laptop
- **Against:** the processor
- **Run by:** not recorded
- **Judged by:** speed
- **Result:** 10 times faster for ranking. GPU tests overall showed 9 to 27 times
- **Falls short:** number of runs and how busy the PC was are not recorded
- **Verdict:** thin
- **Source:** conventions record, line 524

**5. Reusing saved results, date not recorded**
- **Tested on:** a second run with `--vector-cache`, project not stated
- **Against:** 372 texts processed without reuse
- **Run by:** not recorded
- **Judged by:** texts processed, and whether packets matched
- **Result:** 2 texts processed, packets identical
- **Falls short:** one run. Time saved not recorded
- **Verdict:** thin
- **Source:** `CHANGELOG.md` line 149

**6. Release checks, early Dec 2026**
- **Tested on:** the whole prefetch tool set, not this script alone
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** tests passing
- **Result:** 96 tests passed
- **Falls short:** does not show the packets help
- **Verdict:** only shows that it runs
- **Source:** pull request #39

**7. Token length, date not recorded**
- **Tested on:** 54 bugs, meaning ranking alone, 4,096 tokens a call
- **Against:** 128, 256 and 512 tokens against each other
- **Run by:** not recorded
- **Judged by:** chunks a second, and bugs placed
- **Result:** 128 gave 385 a second and 30 bugs. 256 gave 174 and 35. 512 gave 56 and 41
- **Falls short:** one card, one small model
- **Verdict:** thin
- **Source:** not recorded

**8. Commit-title replay, date not recorded**
- **Tested on:** a replay of changes from commit title only
- **Against:** keywords
- **Run by:** not recorded
- **Judged by:** number found, and time
- **Result:** meaning search found 102 in about 24 seconds. Keywords found 83 of 197 in about 2 seconds
- **Falls short:** some repositories are private
- **Verdict:** thin
- **Source:** not recorded

Also on record: a count of 1,657 chat records found no chat had run this script directly (date not recorded). The 54-bug tests are separate from that count.

## Where it broke

- 7 Dec 2026: the `dml` graphics card option is Windows only. Fixed, other systems now use another device (pull request #58).
- 24 Dec 2026: a busy or failing graphics card needed a fallback. Fixed: a busy card falls back to the processor, a failed device is retried, and a device override was added.
- 31 Dec 2026: meaning search broke with `tokenizers` 1.0. Fixed.
- 31 Dec 2026: live answers could go to the wrong report. Fixed.

## Worth keeping

Matching words plus two models, joined into one ranking, did the work.
Putting code files first gave a big lift on words alone.
Reach for it when a report names no file, through `pack.py` today.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-04 | born | 384 | Index once; BM25 plus GPU meaning; fastest device timed and cached; shared chunk rule. |
| 2026-12-05 | better | 447 | Two models merged, length-bucketed padding, automatic model finding; 12-08 adds Linux device fallback. |
| 2026-12-22 | better | 757 | Live index, code-first, batched requests, cached word counts, overlap removal. |
| 2026-12-23 | better | 966 | Vector cache embeds only new chunks; smaller chunks fill leftover packet space. |
| 2026-12-23 | bloat | 1154 | Mostly file-identity, temp-file and path guards; some real fixes and faster matrix scoring. |
| 2026-12-24 | same | 1190 | Model loading made reusable; best_places returns likely file and line. |
| 2026-12-24 | better | 1249 | Busy card falls back to processor; failed device retried; device override added. |
| 2026-12-31 | better | 1267 | Fixes meaning search broken by tokenizers 1.0, and misassigned live answers. |

### Every version on record: 18

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 169 | 2026-12-04 | 384 | private original |
| 203 | 2026-12-04 | 380 | private original |
| 1517 | 2026-12-04 | 390 | private original |
| 143 | 2026-12-05 | 447 | private original |
| 4403 | 2026-12-05 | 444 | private original |
| 1282 | 2026-12-08 | 450 | private original |
| 3502 | 2026-12-22 | 757 | `git show 290e729b48:skills/datasets-frontier-prefetch/scripts/meaning_packet.py` |
| 3539 | 2026-12-22 | 633 | `git show 70ccd2136a:skills/datasets-frontier-prefetch/scripts/meaning_packet.py` |
| 3068 | 2026-12-23 | 1154 | `git show 78a7b077ff:skills/datasets-frontier-prefetch/scripts/meaning_packet.py` |
| 3182 | 2026-12-23 | 1124 | `git show 16ac0908d4:skills/datasets-frontier-prefetch/scripts/meaning_packet.py` |
| 3260 | 2026-12-23 | 1059 | `git show a49cc0d741:skills/datasets-frontier-prefetch/scripts/meaning_packet.py` |
| 3438 | 2026-12-23 | 966 | `git show b17f8a3c28:skills/datasets-frontier-prefetch/scripts/meaning_packet.py` |
| 3477 | 2026-12-23 | 899 | `git show 7a522b7c68:skills/datasets-frontier-prefetch/scripts/meaning_packet.py` |
| 2916 | 2026-12-24 | 1249 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/meaning_packet.py` |
| 3035 | 2026-12-24 | 1190 | `git show e721caf013:skills/datasets-frontier-prefetch/scripts/meaning_packet.py` |
| 2249 | 2026-12-31 | 1267 | `git show 8e03727315:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/meaning_packet.py` |
| 2267 | 2026-12-31 | 1266 | `git show ba8a3dd2bc:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/meaning_packet.py` |
| 2436 | 2026-12-31 | 1266 | `git show 0badbef96b:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/meaning_packet.py` |

### What the old guides said about it: 54 lines

Commands here are the old ones, kept to read.

- **number:** Early advice for bigger GPU batches lasted one release, and remeasuring on the same card favoured the smallest batch. Later, on one laptop, the fastest budget was 4,096 tokens for short chunks and 8,192 for 512-token chunks, and the largest budget was slowest at every length (HISTORY.md, number 2300)
- **number:** 1.3 trial, 54 bug reports with file names stripped, 24,000-byte packets: faulty line in 33 with keywords, 47 adding two models. A reader named the right file and line in 31 and 45 (HISTORY.md, number 2300)
- **number:** 24 December, same reports on a rebuilt source tree: keyword hits rose from 37 to 48 with --code-first, and to 49 adding a small model. Compare only within one snapshot, and a hit measures packet content, not reader correctness (HISTORY.md, number 2300)
- **procedure:** One report per question in reports/NAME.md; `meaning_packet.py --root project --reports-dir reports --out-dir packets --code-first --max-bytes 8000 --wide-bytes 24000` gives packets/NAME.md and packets/wide/NAME.md; `--live-index LANE/index` or `--keywords-only`; keep in private folder and read failed rows (full-guide.md, number 2410)
- **procedure:** Ask with `meaning_packet.py --live-index LANE/index --max-bytes --wide-bytes` (one run for both sizes), or query `bridge.py` for a known line (live-directory.md, number 2413)
- **procedure:** `python -I -B scripts/meaning_packet.py --live-index LANE/index --root project --reports-dir reports --out-dir packets --code-first --max-bytes 8000 --wide-bytes 24000`; confirm a line from one packet before adding reports (live-directory.md, number 2413)
- **rule:** With `--live-index`, `--keywords-only`, `--model-dir`, `--device`, `--batch`, `--vector-cache` are refused (holder uses its own model) (live-directory.md, number 2414)
- **rule:** A live batch refreshes once: finish edits first and rerun after later edits (live-directory.md, number 2413)
- **rule:** `--live-index` rereads `LIVE.json` on each call, so a changed notice redirects later calls (live-directory.md, number 2413)
- **rule:** Use when a plain-language report names no file: ranks code per report, one numbered packet each; for one job `packet.py --for job` adds users, tests, docs, history (meaning-packets.md, number 2414)
- **rule:** Keep reports, packets, jobs outside the project: a live holder would search them as code (one-off excludes this run's reports and earlier packets) (meaning-packets.md, number 2414)
- **rule:** Free: keyword packets, local meaning packets, live holder, `--probe`, `pack`, `check`, `run_oneshot.py --plan`; ask first before installing packages, downloading a model or launching agents (sends code, uses allowance); scripts never download (meaning-packets.md, number 2414)
- **procedure:** Trial: one question in `REPORTS/one.md`; `python -I -B "${CLAUDE_SKILL_DIR}/scripts/meaning_packet.py" --root PROJECT --report REPORTS/one.md --out-dir PACKETS-trial --max-bytes 8000 --wide-bytes 24000`; expect exit 0, `"ok": true`, `method` `keywords+meaning` or `keywords`, `ran_on`; open `out` file to confirm relevance (weak match can be `ok`); larger packet in `PACKETS-trial/wide` (meaning-packets.md, number 2414)
- **rule:** Keep reports well below `--max-bytes` (packet includes report); broaden only once the trial shows the asked symbol, else add a symbol or code word and rerun in a new folder; pass related reports together (indexed once) (meaning-packets.md, number 2414)
- **procedure:** Batch: `meaning_packet.py --code-first --root PROJECT --reports-dir REPORTS --out-dir PACKETS --max-bytes 8000 --wide-bytes 24000` (meaning-packets.md, number 2414)
- **rule:** `--code-first` only for implementation questions (skips common tests, prose, config); omit for docs/settings/tests and keep those reports separate, since grouped questions take implementation packets only; each source line shows once (meaning-packets.md, number 2414)
- **rule:** Chunks of 40 lines starting every 30; model reads first 512 tokens but packet shows all 40; data files (`.json`, `.jsonl`, `.csv`, `.tsv`, logs) and files over 400,000 bytes never searched (meaning-packets.md, number 2414)
- **rule:** New empty output folder every run: a failed report writes no new main packet, so a stale one can look current (meaning-packets.md, number 2414)
- **rule:** Exit 1 = some report failed (read `error`): empty → write question; no implementation keywords → add symbol or drop `--code-first`; `no_match` → add symbol/code word; no implementation files → check `--root` or drop flag; doesn't fit → shorten or raise `--max-bytes`; exists and not a meaning packet → new folder; exit 2 = input refused, fix message (meaning-packets.md, number 2414)
- **procedure:** Retry only failed report in new folder (`--report REPORTS/failed.md --out-dir PACKETS-retry`); pack `PACKETS-retry` as its own new JOB, `PACKETS-retry/wide` for its second pass (meaning-packets.md, number 2414)
- **procedure:** Meaning ranking needs Python packages and a local ONNX model; with approval, in a separate environment install one runtime: Windows GPU `numpy tokenizers onnxruntime-directml` (about 20 MB, no driver kit, worked on a 50-series NVIDIA where older CUDA builds may not), CUDA `onnxruntime-gpu`, CPU `onnxruntime` (meaning-packets.md, number 2414)
- **rule:** Model folder needs `tokenizer.json` and `model.onnx` or `onnx/model.onnx`; `BAAI/bge-small-en-v1.5` (133 MB) is a good first model; user downloads it or approves your command (meaning-packets.md, number 2414)
- **procedure:** `meaning_packet.py --probe --model-dir MODEL` with that environment's Python; expect empty `missing` and a `fastest` device (exit 0 alone proves nothing); timing saved beside model; rerun after hardware/runtime changes (meaning-packets.md, number 2414)
- **procedure:** Before a batch: one report with `--model-dir MODEL --device auto --batch low --max-bytes 8000 --wide-bytes 24000`; expect `"method": "keywords+meaning"`; check `ran_on` and `note` (meaning-packets.md, number 2414)
- **rule:** `--device auto\|cpu\|cuda\|dml:N` (else exit 2; DirectML Windows only); `auto` skips an NVIDIA card another program keeps ≥40% busy (says so in `note`); set `PREFETCH_DEVICE` to override (holder re-asks on each model load); other cards' load unknown, name `cpu` if busy; sleeping card can take about 1 s (meaning-packets.md, number 2414)
- **rule:** A failed card is retried after a day (`--probe` tries now); prefer `auto` timing (laptops often list built-in `dml:0` before real `dml:1`) (meaning-packets.md, number 2414)
- **rule:** On a GPU keep `--batch` at default `middle` or lower (largest was slowest at every length; full memory stalled it); keep card memory under about 3/4 (meaning-packets.md, number 2414)
- **rule:** Repeat `--model-dir` to merge models; `@mean` for mean pooling; missing parts or a model failing at run time (e.g. out of memory) fall back to keywords with a `note` (meaning-packets.md, number 2414)
- **rule:** `--batch` `low`/`middle`/`upper` = 8/16/32 or a number, counting 512-token rows (16 = 8,192 tokens/call); shorter text padded to 64/128/256/512, more per call; probe doesn't compare batches, use `index.py tune` 512 rows (4,096/8,192/16,384 = low/middle/upper) (meaning-packets.md, number 2414)
- **number:** 8 GB laptop: `low`–`middle`, one small model, about 1 GB, 95 chunks/s vs 10 CPU; `middle`, one larger code model, about 1.7 GB, 33/s vs 1.1 CPU; `upper`, three models, 6.3 GB ran well, twice that filled card and stalled (meaning-packets.md, number 2414)
- **number:** On GPU `low` was fastest for chunks up to 128 and 256 tokens; at 512 (packet length) `middle` beat it, hence the default (meaning-packets.md, number 2414)
- **number:** CPU, chunks up to 128 tokens, other work running: batch 1 = 47 chunks/s; 4, 8, 32 = 8.8, 9.9, 17.9; time both ends before long runs (meaning-packets.md, number 2414)
- **number:** GPU: 226 reports against 6,163 chunks took 3 min (e.g. matching drafts to docs); counting/hashing is disk-limited so GPU doesn't help (meaning-packets.md, number 2414)
- **rule:** Keys: `missing` (empty = can run), `will_use` (model folders merged or `keywords only`), `chunks_per_second` per working device, `fastest` (what `auto` uses, saved beside model) (meaning-packets.md, number 2414)
- **rule:** Model search order: `--model-dir`, `PREFETCH_MODEL_DIR`, folders under `~/.cache/prefetch` and `PREFETCH_MODEL_PLACES` roots (`;` Windows, `:` Linux) (meaning-packets.md, number 2414)
- **rule:** Merges `bge-small-en-v1.5` and `jina-embeddings-v2-base-code` automatically if both found; uses one without warning, so check `will_use` after moving models (meaning-packets.md, number 2414)
- **rule:** Use `--vector-cache DIR` for repeat runs (else each one-off re-embeds whole project per model): one file per model/device/batch/runtime, vectors and digests only; keep as private as project, delete anytime; rows show `vectors` `embedded`/`reused`; unchanged project ranks identically, GPU may round edited vectors differently (near-ties can swap); text always from disk (meaning-packets.md, number 2414)
- **rule:** `--vector-cache` refused with `--keywords-only`, `--live-index`, no DIR name, or DIR inside `--root` (could be committed) (meaning-packets.md, number 2414)
- **number:** 54 real bugs, file names stripped, 24,000-byte packets, 8 GB laptop; faulty line in packet / no-tools Haiku named file and line: keywords 33/31; keywords + two models 47/45; same at 60,000 bytes 51/54 in packet (meaning-packets.md, number 2414)
- **number:** 24 December 2026, same 54 reports on a rebuilt code copy (don't compare with v1.3), 24,000 bytes, without/with `--code-first`: keywords 37/48; keywords + one small model 44/49 (meaning-packets.md, number 2414)
- **rule:** For a code bug `--code-first` helped more than a model; two models with `--code-first` unmeasured (meaning-packets.md, number 2414)
- **number:** First run: bge-small alone placed 41, jina code 38 (of 54); merged was best measured; two small models fit in 8 GB (meaning-packets.md, number 2414)
- **number:** Readers gave 2 wrong answers in 270 and said when code was missing (meaning-packets.md, number 2414)
- **rule:** Ask readers to end `ANSWER: path:line` or `ANSWER: not in packet`, which makes a second pass work (grouped questions use `needs_context`) (meaning-packets.md, number 2414)
- **rule:** One-off (default) reads and embeds per run, stores no index; `--keywords-only` loads no model; if no report can get a packet nothing is embedded; live (`--live-index`) asks a holder, which refreshes once per command by size and mtime with its single model (meaning-packets.md, number 2414)
- **rule:** Live run exits 2 if holder not live, another root, or still refreshing after 240 s; never falls back to one-off; read live-directory before starting or repairing a holder (meaning-packets.md, number 2414)
- **procedure:** Live: `meaning_packet.py --live-index LANE/index --root PROJECT --reports-dir REPORTS --out-dir PACKETS-live --code-first --max-bytes 8000 --wide-bytes 24000` (meaning-packets.md, number 2414)
- **procedure:** Trial: one question in REPORTS/one.md, `--keywords-only --root PROJECT --report REPORTS/one.md --out-dir PACKETS-trial --max-bytes 8000 --wide-bytes 24000`; expect exit 0, "ok": true, "method": "keywords"; open `out` file (weak match can still be ok); wide copy in PACKETS-trial/wide; then `--reports-dir REPORTS --code-first` (meaning-packets.md, number 3565)
- **rule:** Writes one numbered packet per report, two widths from one ranking; --code-first only for implementation questions (skips tests, prose, config); keep reports/outputs/jobs outside project; new output folder each time (failed row can leave old packet); use wide packet only when evidence is missing (meaning-packets.md, number 3565)
- **rule:** Exit 1 = some report failed (read `error`; retry only it in a new folder); exit 2 = input refused. Empty report: write question; no matching keywords: add symbol or drop --code-first; no implementation files: check --root or drop flag; doesn't fit: shorten or raise --max-bytes; exists and not a meaning packet: new folder (meaning-packets.md, number 3530)
- **rule:** Free: keyword and local meaning packets, --probe, pack, check, --plan. Ask before installing, downloading a model, starting a holder or launching (sends code to model); scripts never download (meaning-packets.md, number 3530)
- **procedure:** Meaning ranking: separate Python env with numpy tokenizers and onnxruntime-directml (Windows GPU), onnxruntime-gpu (NVIDIA CUDA) or onnxruntime (CPU); model folder needs tokenizer.json and model.onnx or onnx/model.onnx; `--probe --model-dir MODEL` (want empty `missing`, a `fastest` device; exit 0 alone proves nothing; timing saved in model folder, rerun after hardware/runtime change); test one report with `--model-dir MODEL --device auto --batch low`, expect "keywords+meaning", check `ran_on` and `note` (meaning-packets.md, number 3530)
- **rule:** --device auto\|cpu\|cuda\|dml:N (DirectML Windows only); repeat --model-dir to merge models, suffix @mean for mean pooling; missing parts fall back to keywords with note; model search: --model-dir, PREFETCH_MODEL_DIR, ~/.cache/prefetch, PREFETCH_MODEL_PLACES (PATH-style); can use BGE small and Jina code together (see `will_use`); a held lane uses one model; --keywords-only skips embeddings (meaning-packets.md, number 3565)
- **rule:** Default one-off: reads and embeds each run, stores no index. --live-index LANE/index asks the holder (refreshes once per batch, its model; omit --keywords-only, --model-dir, --device, --batch); exit 2 if not live, wrong root or refreshing, never falls back (meaning-packets.md, number 3529)
