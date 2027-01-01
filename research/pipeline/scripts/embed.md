# `embed.py`

**Turns pieces of text into number lists, fast, so they can be searched by meaning.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 4 Dec 2026 | 101 lines at first, at most 124 | 7 | `lane.py` (class `Model`) does its job today |

## How it works

```text
texts + model folder
  │
  ▼
pick card or processor (or use the one named)
  │
  ▼
cut into tokens (word pieces), trim to the limit
  │
  ▼
group by length: 64 │ 128 │ 256 │ 512
  │
  ▼
run in batches ─ short pieces get bigger batches
  │
  ▼
one number list per text, in the order given
```

## The numbers

"Pieces" means pieces of text. The records do not say these runs went through `embed.py` by name.

| What | Before or without | After or with |
|---|---|---|
| Batch budget, 512-token pieces, 8 GB laptop card, one small model | 4,096: 55.8 pieces a second | 8,192: 59.5 pieces a second |
| Longer limit, 128 to 256 tokens, one card, one small model | 385 a second, 30 of 54 bugs | 174 a second, 35 of 54 bugs |
| Longer limit, 256 to 512 tokens, same setup | 174 a second, 35 of 54 bugs | 56 a second, 41 of 54 bugs |
| Index build on one laptop, files already in memory | not recorded | about 190 new pieces a second; drive 97% idle |
| Processor against card, `bge-small`, batch 16, padded to 512 tokens, about 1 GB of card memory | processor: 10 pieces a second | card: 95 pieces a second |
| Processor against card, `jina` code model, batch 16, about 1.7 GB | processor: 1.1 pieces a second | card: 33 pieces a second |
| Processor batch size, `bge-small`, 96 pieces of up to 128 tokens, laptop processor; one run, not repeated, other work running | batches of 4, 8 and 32: 8.8, 9.9 and 17.9 pieces a second | batch of 1: 47.0 pieces a second |

## How it was tested

**1. Piece length against bugs found, date not recorded**
- **Tested on:** real code pieces, one small model, one card, 4,096 tokens a call
- **Against:** limits of 128, 256 and 512 tokens
- **Run by:** not recorded
- **Judged by:** pieces a second, and bugs placed out of 54
- **Result:** longer pieces were slower but placed more bugs (30, 35, 41)
- **Falls short:** ranking by meaning alone. It compares settings, not this script against another method.
- **Verdict:** thin
- **Source:** `live-directory.md` lines 149 and 169; `CONVENTIONS-AND-FAILURES.md` lines 611–613

**2. Batch budget, date not recorded**
- **Tested on:** 768 real 40-line pieces, 512 tokens, one small model, 8 GB laptop card
- **Against:** a budget of 4,096 tokens
- **Run by:** not recorded
- **Judged by:** pieces a second
- **Result:** 8,192 was fastest, at 59.5 against 55.8 (also recorded as 60)
- **Falls short:** one card and one model
- **Verdict:** thin
- **Source:** `CONVENTIONS-AND-FAILURES.md` line 694; `live-directory.md` lines 170 and 190

**3. Matching documents to job folders, date not recorded**
- **Tested on:** current documents and 226 job folders, on the graphics card
- **Against:** nothing
- **Run by:** not recorded. `embed.py` was one of five scripts named for reuse.
- **Judged by:** time taken
- **Result:** about 3 minutes
- **Falls short:** does not show the matches were right, or that it was faster than anything else
- **Verdict:** only shows that it runs
- **Source:** lesson record "Prefetch GPU matching and warm index"

**Not measured on record:** the speed gain from grouping by length, compared with padding every piece to 512 tokens.

## Where it broke

- 23 Dec 2026: reading memory on machines with several cards was wrong. Fixed.
- 23 Dec 2026: the marking of empty rows in a batch was wrong. Fixed.
- The card did not load, and the run fell back without a word. The fallback was relabelled.
- 31 Dec 2026: meaning search needed a shared loader to load again with `tokenizers` 1.0. Fixed.

## Worth keeping

Group texts by length, and give short ones bigger batches. Reach for it when text lengths vary a lot; its speed gain still needs measuring.

On a processor, run only the real rows, with no filler rows.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-04 | born | 101 | Length buckets, token-budget batches, fixed shapes and automatic device choice. |
| 2026-12-22 | same | 99 | Moved into the Prefetch 1.9.0 launch. |
| 2026-12-23 | better | 103 | 06:49: processor batches hold only real rows; multi-card memory reading fixed. |
| 2026-12-23 | same | 103 | 09:35: empty-row mask fixed. |
| 2026-12-23 | same | 107 | 14:43: cuda:N selection added, along with device-name validation. |
| 2026-12-23 | bloat | 124 | 17:33: stricter device checks, fallback relabel and empty-batch width probing. |
| 2026-12-31 | better | 120 | Shared tokenizer loader makes meaning search load again with tokenizers 1.0. |

### Every version on record: 7

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 191 | 2026-12-04 | 101 | private original |
| 3533 | 2026-12-22 | 99 | `git show 70ccd2136a:skills/datasets-frontier-prefetch/scripts/embed.py` |
| 2910 | 2026-12-23 | 124 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/embed.py` |
| 3176 | 2026-12-23 | 107 | `git show 16ac0908d4:skills/datasets-frontier-prefetch/scripts/embed.py` |
| 3254 | 2026-12-23 | 103 | `git show a49cc0d741:skills/datasets-frontier-prefetch/scripts/embed.py` |
| 3432 | 2026-12-23 | 103 | `git show b17f8a3c28:skills/datasets-frontier-prefetch/scripts/embed.py` |
| 2435 | 2026-12-31 | 120 | `git show 0badbef96b:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/embed.py` |
