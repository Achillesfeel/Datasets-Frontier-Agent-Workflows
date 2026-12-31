---
name: ladder
description: "Fix it from the cheapest model up. Load it when agents may do the work and a command can prove the fix: a failing test, several failing tests in different files, a build error, a bug you can write a check for. Haiku tries first, then sonnet, then opus, each seeing why the last one failed, and several fixes climb at once. What passes is judged, and the project stays untouched until you say. Not for a one-line edit you can already see."
---

# Ladder

```sh
python "${CLAUDE_SKILL_DIR}/../../scripts/loop.py" "WHAT IS WRONG, IN THEIR WORDS" --root PROJECT --check "python -m pytest -q tests/test_pages.py"
```

Use `python3` where there is no `python`.

1. **Get a check that fails now and passes when it is fixed.** That is what makes cheap models safe. If there is none, write a small one first. If it passes already, the ladder stops and says so, for free.
2. **Climb.** Most small fixes end on the first rung: about half a minute and 20 cents, or about a cent with `--quick`, which skips the judge. Use `--quick` only with a strong check.
3. **Look at the files it made, then `loop.py --apply FOLDER`.** It prints the line. `--undo` with it takes them out again. Run the check in the project once.
4. **Several fixes?** Start one ladder for each, all at once. Apply them one at a time.

When no rung passes, it sends out the whole crew by itself, up to `--cap-usd` (5 by default).
