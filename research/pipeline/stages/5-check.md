# Stage 5: Check

**Prove what came back with a script, before anyone trusts it.**

```text
 WHAT THE AGENTS SAID
   │
   ├─► rows_check        is the quoted line really in the file?
   ├─► synthesis_check   does the summary match the findings?
   ├─► check_pages       do the files and quotes on a page exist?
   ├─► verify_run        did the model we asked for do the work?
   └─► proof             what changed on the drive?
   │
   ▼
 flow_io ──► puts the edits in a copy and runs your test
   │ pass
   ▼
 apply_reviewed ──► puts it in the real place
```

A true quote does not make the finding right. It only proves the line is there.

## The scripts, in the order they were born

| Script | What it does | Born | Its job today | Does it help? |
|---|---|---|---|---|
| [`synthesis_check.py`](../scripts/synthesis_check.md) | It checks that each claim in a summary points to a real finding, with the same place and the same short verdict | 2026-12-18 | nothing | thin: one or a few runs |
| [`flow_io.py`](../scripts/flow_io.md) | It packs the input files, applies a model's line edits, shows the changes and runs local checks | 2026-12-22 | loop.py | can't tell |
| [`rows_check.py`](../scripts/rows_check.md) | Checks the rows and quotes that agents hand back against the source documents, offline | 2026-12-31 | nothing | not tested |
| [`check_pages.py`](../scripts/check_pages.md) | It checks that files named on a page exist, and that its quotes match their sources | 2026-12-31 | nothing | not tested |
| [`proof.py`](../scripts/proof.md) | It records a fingerprint of your files before a helper runs, then names what changed | 2026-12-31 | nothing | not tested |
| [`verify_run.py`](../scripts/verify_run.md) | It checks that each worker in a run got the model and effort it was asked for | 2026-12-31 | nothing | not tested |
| [`apply_reviewed.py`](../scripts/apply_reviewed.md) | Copies reviewed files over the live ones, only if their fingerprints (hashes) match | 2026-12-31 | nothing | not tested |

## What does it today

| Script | What it does |
|---|---|
| [`loop.py`](../today/loop.md) | You ask for one thing. Several models work on it in rounds until it passes, or it hands back the best so far |

[Back to the map](../THE-MAP.md)
