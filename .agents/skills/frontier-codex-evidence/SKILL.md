---
name: frontier-codex-evidence
description: Look up what Loadout has proved, which script a current or old skill name points to, or what a past comparison actually covered.
---

# Frontier Codex evidence

From the Loadout checkout, look up a current part or a past finding:

```powershell
python -B plugins/frontier-loadout/scripts/db.py --script bare-worker-ask
python -B plugins/frontier-loadout/scripts/db.py --script tracers
python -B plugins/frontier-loadout/scripts/db.py "warm lane"
```

Use an exact script or skill name to find the live entry point and any historical names. Use plain words for comparisons and findings. Open the cited source and check its revision, conditions and limits before applying the result to this job.

When a plan or pickup note and the checkout differ, read the named checkout with `frontier-codex-preload` and check the claim against the result actually recorded. [Resume a stopped job](../../../docs/codex-entry-points.md#work-at-risk-and-resuming)

If there is a gap, keep the observed result with its source or label the question open. For a local comparison, record the input, what came back, any skipped material and what a second part actually added. Use [Evidence](../../../research/EVIDENCE.md) for measured outcomes and [Architecture](../../../docs/ARCHITECTURE.md) for current script behavior.
