# `owner`

**An installer (`install_owner.py`) that wired the `job-owner.py` hook in. It is not a hook itself.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded | not recorded | full count not recorded. Numbers on record: #4048, #4053, #3948 | retired: was live on all four logins, removed 8 Dec (commit a3ed441c, pull request 46). The `owner-next` and `freeze` sources were removed on 11 Dec (commit 68b3d0c2) |

## How it works

```text
install_owner.py ─ options: --check, --remove
        │
        ▼
wires job-owner.py into settings
        ├─ first:  after Write or Edit (#4048)
        └─ later (#4053):
             ├─ session start
             ├─ after Write, Edit or Read
             └─ stop
        │
        ▼
switch: "job-owner": "off"
```

What `job-owner.py` itself did or said is not recorded here.

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

It was removed on the owner's word that "job owner" was not necessary if things were set up properly. That is a decision, not a test result.

## Where it broke

No failure on record.

## Worth keeping

An installer with `--check`, `--remove` and an off switch: reach for this shape when a hook must be easy to check and undo.

---

## The full record

**owner: not a hook but an installer** (`install_owner.py`) for the `job-owner.py` hook: it wired `PostToolUse` Write|Edit (number 4048), then `SessionStart`, `PostToolUse` Write|Edit|Read and `Stop` (number 4053), with `--check`, `--remove` and a `"job-owner": "off"` switch; the hook's own source and words are not in this packet.
**Fate:** live on all four logins, then removed on 8 Dec (commit a3ed441c, pull request 46) on the owner's word that job owner was not necessary if things were set up properly; the `owner-next` and `freeze` sources were removed on 11 Dec (commit 68b3d0c2).
**Where:** first number 4048; best and last number 3948 (number 4053's three-event form with the renamed login folders).
