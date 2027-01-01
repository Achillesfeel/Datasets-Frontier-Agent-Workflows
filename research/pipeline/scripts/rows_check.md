# `rows_check.py`

**Checks the rows and quotes that agents hand back against the source documents, offline.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 31 Dec 2026 | 561 lines at first and at most | 2 | not recorded |

## How it works

```text
agent answer files
 │
 ├─► rows mode  ◄─ id list of documents
 │    └─ right id? one row each? allowed value? time there?
 │       quote in the document?
 │
 ├─► items mode ◄─ cited file and line
 │    └─ words on that line, or within 2 lines?
 │
 ▼
counts and problems ─► exit 0 holds │ 1 problems │ 2 can't say
 │
 └─► optional new files: good rows, retry ids, rejects
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

- The quote and cited-line checks: use them to see if an agent's words are really in the source.
- The retry list: use it to re-run only the ids that failed.
- A pass on a time or date only shows one is there, not that it is right.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31T11:21 | born | 561 | Row rules, quote and cited-line checks, good-row output, retry list for failed ids |
| 2026-12-31T12:20 | bloat | 561 | One-line extra secret-path check on cited files; no speed or output change |

### Every version on record: 2

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2262 | 2026-12-31 | 561 | `git show ba8a3dd2bc:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/rows_check.py` |
| 2321 | 2026-12-31 | 561 | `git show 291d4f97bf:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/rows_check.py` |

### What the old guides said about it: 10 lines

Commands here are the old ones, kept to read.

- **rule:** Check batches by script before building on them; no agent or network; a folder means its `*.answer.md` (run_oneshot.py naming) (rows-check.md, number 2313)
- **procedure:** Agents emit `DOC \\| D01 \\| keep \\| note` for every document and `FIND \\| D01 \\| "quote" \\| why`; run `python -I -B "${CLAUDE_SKILL_DIR}/scripts/rows_check.py" "WORK/answers" --ids "WORK/ids.tsv" --once DOC --quote FIND:3 --allow DOC:3=keep,park,drop --out "WORK/good.tsv" --retry "WORK/retry.tsv"` (rows-check.md, number 2313)
- **rule:** ids.tsv (from doc_packets.py or by hand) is tab-separated, needs `id`, `path`, should have `sha256` of each document at packet build; other columns ignored; paths relative to its folder (rows-check.md, number 2313)
- **rule:** `--once` one row per id across answers; `--quote TAG:CELL` word-for-word ignoring case, quote marks, Markdown, spacing, fails if cut inside word/number (except unspaced scripts); `--allow` listed values; `--timed` clock time or date (rows-check.md, number 2313)
- **rule:** Bullets, numbers, `>`, table rows, code, bold tags read as rows; other prose unchecked (compare row count); cells count from 1 (first after id is 3); escape bars `\\|`; unknown id is a problem; `--near` accepts ≥80% of five-word runs, else `QUOTE ONLY NEAR` (rows-check.md, number 2313)
- **rule:** `--out` keeps only holding rows, never repairs; `--retry` writes failed ids with digests; changed document with `--quote` exits 2, rebuild packet (rows-check.md, number 2313)
- **procedure:** Items: `ITEM \\| src/gate.py:12 \\| exact words \\| state \\| output \\| summary` (last three optional); `rows_check.py "WORK/answers" --items --root "PROJECT" --out "WORK/items.tsv" --rejects "WORK/rejects.tsv"` (rows-check.md, number 2313)
- **rule:** Item confirmed if words within two lines of cited line; rejects: fields, loc, no file, outside root (not opened), secret (not opened), quote (rows-check.md, number 2313)
- **rule:** Exits: 0 all hold; 1 problems; 2 undecidable (unreadable input, changed document, wrong rule, no rows, output exists) (rows-check.md, number 2313)
- **rule:** Limits: no meaning check, time mark only presence, digests only for `--quote`d documents with sha256, no packets/ids/reruns/edits; never overwrites; secrets shown as `<h:` short digest; keep outputs private (rows-check.md, number 2313)
