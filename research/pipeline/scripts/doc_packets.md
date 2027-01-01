# `doc_packets.py`

**Packs a folder's text files into bundles for an AI reader that has no tools to open files.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-31 | 676 lines at first, 676 at most | 2 | `pack.py --fill` does its job (`loop.py --read` also packs whole files) |

## How it works

```text
A folder or repository (read only, never changed)
  │
  ▼
List the files ─► name secret-looking, empty, non-text ones
  │
  ▼
Keep one copy of matching text ─► trim older near-copies
  │
  ▼
Hide secret values ─► give each document an id
  │
  ▼
Group by top folder ─► cut anything over the size limit
  │
  ▼
Bundle files (p1, p2 ...)  +  a list of ids (ids.tsv)
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

Keeping one copy of matching text and trimming near-copies. Its benefit was not measured.
Reach for the idea when a reader with no tools needs a whole folder.
For that job today, start with `pack.py --fill`.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 676 | 11:21: whole deduplicated documents under ids, near-copies trimmed, packed by folder |
| 2026-12-31 | bloat | 676 | 12:32: only the URL password masking pattern changed; no speed or output gain |

### Every version on record: 2

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2248 | 2026-12-31 | 676 | `git show 8e03727315:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/doc_packets.py` |
| 2340 | 2026-12-31 | 676 | `git show 291d4f97bf:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/doc_packets.py` |

### What the old guides said about it: 7 lines

Commands here are the old ones, kept to read.

- **rule:** ids.tsv (from doc_packets.py or by hand) is tab-separated, needs `id`, `path`, should have `sha256` of each document at packet build; other columns ignored; paths relative to its folder (rows-check.md, number 2313)
- **procedure:** `python -I -B .../doc_packets.py project --tracked --out WORK/doc-packets` (or `--index INDEX`, `--include`, `--area-depth 2`, `--json`); run `--plan` first and agree budget. For no-tool readers with traceable ids (doc-packets.md, number 2336)
- **procedure:** Ask readers for `DOC \| D07 \| keep \| reason` rows and check against ids.tsv (id, path, bytes, sha256, packet, shown); Bare Agents rows_check.py does it. Outputs NAME--pN.md with `===== D07 \| path \| bytes \| WHOLE TEXT =====` to `===== END D07 =====`; not-shown.tsv only if table exceeds 20,000 bytes (doc-packets.md, number 2336)
- **rule:** --max-bytes default 170,000 text per packet (table extra); --max-packets N refuses more. Top-folder files stay together if they fit. Oversize document cut at line end and flagged (raise limit or use chunk_packets) (doc-packets.md, number 2336)
- **rule:** Duplicates (line endings ignored) shown once. Older near-copy ≥5,000 bytes with ≥85% lines in a newer file shows only missing lines, up to 140; with --tracked age goes by last commit (clones share times) (doc-packets.md, number 2336)
- **rule:** Secrets masked `<h:HASH len=N>` by shape (also hides commit ids, hashes, some code; --no-mask only if no secrets; mask incomplete, inspect). Non-UTF-8/16 bytes shown as �; sha256 is of disk file. Named not shown: empty, lock, minified, non-text, links, submodules, secret names (doc-packets.md, number 2336)
- **rule:** No agents, model, network or deletion; does not check answers. Exit 0 written, 1 written with unreadables, 2 refused (doc-packets.md, number 2336)
