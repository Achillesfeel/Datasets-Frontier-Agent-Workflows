# skill_freeze
**What it was for:** To stop any chat editing a skill once the skills were rebuilt; ideas go to the job's CANDIDATES.md instead (the docstring calls this the owner's decision, December 2026, number 4050). The packet quotes no words of the owner's for the purpose.

**Fires on:** PreToolUse for Write, Edit and NotebookEdit (number 4050). **Does:** Blocks (`deny`) when the target file is a frozen folder or inside one (number 4050).
- Frozen folders come from `skill-freeze.json` beside the script, or from the built-in list if there is no file (number 4050).
- Built-in list, all under the user's home folder (number 4050):
  - `marketplace`
  - `ready-skills`
  - `repo`
  - a restored-skills folder
  - a private repository
  - `triggers`
- Paths ignore case and slash direction, resolve `..`, read relative paths from `cwd`, and match whole folder names only (number 4050).

**The words it says:** Only one version exists (number 4050). `{folder}` is the matched frozen folder.
> Skills are frozen: no chat edits a skill. \`{folder}\` is a frozen folder, so this edit was refused.
> Add your idea to this job's CANDIDATES.md instead, under the heading "Skill ideas", at the end of that section.
> [the owner] lifts the freeze with the switch ("skill-freeze": "off" in switches.json in the hooks folder).

**Its settings and switch:**
- Off switch: `"skill-freeze": "off"` in `switches.json` beside the script (number 4050).
- A missing or broken `switches.json` leaves the freeze on (number 4050).
- `skill-freeze.json` is a JSON list of folders; if it is broken or not a list, the hook says nothing and allows the edit (number 4050).
- Any other failure exits 0 silently (number 4050).
- The installer has `--check` to preview and `--remove` to take it out.

**How it went:** The card and Lessons entries carry no dates, so their order is partly inferred.
- Undated, 13:38: planned as "soon the skill freeze", to go into the private setup repository with the other hooks after the builds.
- Undated, 15:29: built; the owner chose to turn it on after the other-tool skill edits shipped, on all four logins.
- Undated: passed its checker but was held back because it is a block.
- 2026-12-05: first seen (number 4050); hook sources went into the hooks source folder (commit 37ac7c82, merged in 25d1bb32).
- Undated: went live at 3:54 pm and the owner had it removed by 4:28 pm.
- 2026-12-11: freeze hook source removed, with the compact and owner-next hooks, in an archive move staged 8 Dec (commit 68b3d0c2, merged in 6bf8db8d).
- No change to its code is recorded; it never grew, was weakened or was split.
- Conflict: two Lessons entries call it not installed, with no yes on file; another says it went live. The packet does not date either state.

**What was measured:**
- 49 checks passed, on the hook before it was installed.
- How often it fired or blocked while live: not measured.

**What they ruled:**
- Date not given, 13:38: tapped "All at once, after the builds (Recommended)", about when hooks go into the private setup repository.
- Date not given, 15:29: tapped "After the other-tool edits ship (Recommended)".
- Date not given: the owner said to make flywheel impossible to invoke, and a slash command only. This is about flywheel; the owner's words for removing the freeze are not quoted.
- The Lessons entry "Notes before rules, blocks last" lists the skill freeze as a block the owner picked that stays unless they say otherwise. The removal is recorded in the entry above.

**State at the end:** Removed. The owner had it taken off about 34 minutes after it went live, and its source was removed on 2026-12-11 (commit 68b3d0c2). No replacement hook is recorded. The standing lesson is not to lock skill editing with a freeze hook.

**Worth keeping:**
- Worked: it passed its checker and 49 checks. This shows the code did what was tested, not that it helped in use.
- Worked by design: the refusal names the folder, gives another place for the idea and states the off switch (number 4050).
- Worked by design: one switch lifts it, and most failures allow the edit (number 4050; the 15:29 card).
- Went wrong: the owner had it removed within the hour, although the 15:29 card said "The freeze is never lifted in its first hour". The reason is not recorded.
- Gap: it cannot stop shell writes (number 4050), links, short path names or edits outside Claude Code.
- For new hooks: prefer a one-time note, block only when absolutely necessary, and do not lock skill editing.

**Where:** first number 4050; best number 4050; last number 4050 (the only version).
