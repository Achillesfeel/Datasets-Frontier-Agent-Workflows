---
name: bare-worker-fix
description: "Try a repair against a reproduced failure. Fits 'make this failing check pass', 'fix the broken build' or a reported bug with an observable before and after. The model ladder tries candidate changes in a copy and reports the check result."
---

# Bare worker fix

## In Codex

Keep the original failing input and its acceptance check. Run the reproduction before fixing it, then rerun it and check nearby working behavior. Use `frontier-codex-workers` if a Codex worker is doing the repair. Review the candidate and check result before going again. The loop below runs the Claude transport.

The Loadout's `fix` tool can run this route with a brief and a check.

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/loop.py" "THE BRIEF" --root PROJECT --check "python -m pytest -q tests/test_pages.py" --out FIX_RESULT
```

Use `python3` where there is no `python`.

1. **Keep the reported problem and desired behavior in the brief.** Take an unresolved choice back to the person when it would change the repair.
2. **Reproduce the reported failure.** A repeatable example or working comparison helps establish what should change. For this checked route, pass a command that distinguishes failure from success.
3. **Run the repair.** The loop tries Haiku, Sonnet and Opus and can use a larger crew if the first attempts fail. `--quick` accepts a passing check without the model review, which can suit a check that covers the full request.
4. **Review the candidate and its check.** If you apply it, verify the same behavior in the project. Undo on the current base can overwrite edits made since the candidate was applied.

**Several fixes?** Independent attempts can run together. Review any edits that overlap before applying them.

**"Can't tell" (exit 5)** is neither a pass nor a failure. The check passed, and the reviewers gave no clear word. Read the candidate yourself before paying for another go.

Open `RESULT.md` and any candidate files in the result folder. A partial result can still help a later attempt if it includes the failing check and what was tried.
