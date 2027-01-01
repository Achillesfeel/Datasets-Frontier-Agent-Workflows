# route
**What it was for:** to start the right skill from the owner's words: "Descriptions did not start skills in the measured runs; the push hook did." That is the commit message, not the owner's quote (commit 8ebf49d4).

**Fires on:** UserPromptSubmit, every message. No tools. **Does:** note only, never blocks. It names up to 2 skills when `routes.txt` patterns or the `guess.py` typo matcher fit (number 4469).
- Silent for typed `/` commands and text over 1,500 characters once pasted blocks are stripped (number 4469).
- Silent for raw text over 100,000 characters (number 4499) or with more than 50 kinds of closing tag (number 4469).

**The words it says:**
- All versions: "A ready-made method may fit this message: <skills>. Use it only if the job really is that. If it is not, carry on as normal and do not mention this note." (number 1295, number 4469)
- Each skill, first: `df:NAME (start it with the Skill tool)` (number 1295)
- Each skill, last: `datasets-frontier:NAME (start it with the Skill tool)` (number 4469)
- Typed-only skill, last: `datasets-frontier:NAME (read "[folder]/SKILL.md" and follow it; where it says ${CLAUDE_SKILL_DIR} use "[folder]")`. The first version had `df:` (number 4469, number 1295).
- Prefixed names: `NAME (start it with the Skill tool)` (number 4469)

**Its settings and switch:**
- Off: `"skill-words": "off"` in `switches.json` (number 1295, number 4469).
- It reads the home folder, not `CLAUDE_CONFIG_DIR`.
- Word lists: `routes.txt`, one `skill = pattern` per line, and `words.bin` (commit e888f6d8).
- By hand: `python route.py "..."`, or `python3` on Linux (number 4469).

**How it went:**
- 4 Dec: added with `routes.txt`, to offer skills that descriptions did not start (commit 8ebf49d4).
- 4 Dec: typo matcher `guess.py` added in df 1.5.1 (commit 05ca57b2). Number 1295 has it and number 1389 does not. From the commits, 1389's words-only form looks earlier, though it is listed second.
- 4 Dec: df 2.0.0 restored the skills in full and kept the typo matcher (commit 2bb8b961).
- 5 Dec: unhooked and went. "the switched-off skill router is out" (commit 4fa4e614).
- 7 Dec: restored on the owner's yes, after the git-steps hook. `flywheel` and `merge` are never offered (commit e888f6d8).
- 8 Dec: shipped in df 2.3.0, third UserPromptSubmit hook, ADR-0010 (commit d6be8404, commit 52ecab68).
- 8 Dec: prefix changed from `df:` to `datasets-frontier:` with the plugin rename (number 1273, commit d4d50e68).
- 8 Dec: only the by-hand `python`/`python3` line changed (number 1291). Linux work followed (commit 2490e29f).
- 17 Dec: grew. Folded skills map to their target and dead names drop before the 2 slots are cut (number 4348, commit ecfd54db).
- 17 to 21 Dec: the BOM-safe read of `FOLDED-INTO` was dropped (number 4377) and then restored (number 4281).
- 21 Dec: grew. Things the owner excludes ("don't", "without", "skip") are removed before matching (number 4281).
- 22 Dec: renamed IDs translated; guards added for `pr-writer` and `cleanup-ops` against quotes and cancellations (number 4269).
- 22 Dec: variant without the renaming (number 4275), then also without the `pr-writer` guard (number 4279).
- 22 Dec: both back, plus a long-paste limit and faster tag stripping (number 4499).
- 23 Dec: grew. Bad pattern lines, missing files and odd streams are tolerated; errors go to stderr; skill names are case-exact; exclusion and cleanup rules tightened (number 4469).
- The packet gives no commit reasons for the 21 to 23 Dec changes.

**What was measured:**
- Skills loaded unprompted per 100 of the owner's messages: 16.2 with the router on (4 to 5 Dec), 9.3 after unhooking (analysis of 7 Dec) (commit e888f6d8).
- Finished work: lab runs found no measurable gain.
- A new chat's skill load: about 900 tokens, down from 18,900, with 16 skills listed and 74 typed-only and this hook offering them.
- Re-measure target is 15 or more loads per 100 messages. No result is shown.

**What they ruled:**
- Date not given: the owner said to remove the hook itself now, and to come back to it with them to rebuild it with question cards.
- Date not given: the owner tapped to unhook it and keep the files (the recommended choice).
- Date not given: the owner tapped to move the files aside for review (the recommended choice), under "no hook picks skills".
- 7 Dec, 8:33 pm: the owner said yes, restore it.

**State at the end:** on, as far as the packet shows.
- Restored by df 2.3.0, with ADR-0010 superseding ADR-0008 (commit d6be8404).
- Some lessons still say "no hook picks skills". These appear to predate the 7 Dec restore.
- The last code seen is from 23 Dec (number 4469).

**Worth keeping:**
- Worked: offering skills by hook went with more unprompted loads, 16.2 against 9.3 per 100. This does not show better work (commit e888f6d8).
- Worked: a note that never blocks, allows "carry on as normal" and fails open (number 4469).
- Worked: tests that fail if the router is unhooked or a typed-only skill is offered (commit e888f6d8).
- Went wrong: `words.bin` still named a folded skill, so its slot was silently lost. A request to make a codebase easier to test and navigate started nothing. Fixed by `FOLDED-INTO` (number 4348).
- Went wrong: merging main left 2 `security-audit` lines in `routes.txt`. Check for one line per skill.
- Went wrong: it looks only in the default Claude config folder, which can miss the owner's per-login config. Change `route.py`, `lanes.py` and `gitsteps.py` together or not at all.
- Added late: handling for exclusions, quoted text, cancellations and bad pattern lines (number 4281, number 4269, number 4469).

**Where:** first number 1295 (number 1389 may be earlier), best number 4469 (judged as the most guarded; not measured against the others), last number 4469.
