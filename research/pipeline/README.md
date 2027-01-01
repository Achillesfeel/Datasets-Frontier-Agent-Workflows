# The pipeline, in one place

Everything found about Claude Boost, the shell and GitHub batchers, Prefetch, Bare Agents, and the hooks that told a chat to use them. Gathered on 1 January 2027, from ten weeks of work.

**Building or changing a hook? Read in this order:**

1. [hooks/prefetch_nudge.md](hooks/prefetch_nudge.md): the one that told a chat to fetch in one go. Its words, its versions, and how it was weakened and switched off.
2. [RULINGS.md](RULINGS.md), the parts on hooks, Prefetch and Bare Agents: what the owner asked for, and what was later overtaken.
3. [originals/2026-12-05-prefetch_nudge.py](originals/2026-12-05-prefetch_nudge.py), 102 lines: the hook before it grew.
4. The page of any hook below that fired on the same event. [WHAT-HAPPENED.md](WHAT-HAPPENED.md) when you need what was built, dropped and brought back.

**To see how it all fits together,** open [THE-MAP.md](THE-MAP.md): every script and hook on one drawing, a page for each stage, and for each script what it was tested on, against what, by which model, and where it broke.

**What changed, with the numbers:** [WHAT-CHANGED.md](WHAT-CHANGED.md).

**Good ideas that one tight setting spoiled:** [TIGHT-SETTINGS.md](TIGHT-SETTINGS.md).

Search all of it: `python research/pipeline/find.py three files by hand`

## What is here

| | How many | Where |
|---|---:|---|
| Lines drawn from the records: rulings, asks, faults, lessons, measurements | 7,269 | `pipeline.db`, table `lines` |
| Procedures, rules, numbers, branches and ideas from the old guides | 1,889 | table `guides` |
| The scripts themselves, as they were | 11 | [originals/](originals) |
| Hook pages, each with its card on top | 59 | [hooks/](hooks), and below |
| Script pages: the card, every step, every version, and what the old guides said | 52 | [scripts/](scripts) |
| Pages for the scripts in use today | 15 | [today/](today) |
| Stage drawings | 8 | [stages/](stages) |
| Versions of files, with where each can be read | 5,028 | table `versions` |
| Steps in the life of 49 scripts | 231 | tables `scripts` and `family` |
| Findings with their limits | 199 | table `numbers`, and [EVIDENCE.md](../EVIDENCE.md) |

A **number** in these pages, such as number 4057, is one version of one file. `find.py --number 4057` says what it is. Where it prints a `git show` line, the text is in this repository's own history. Where it says *private original*, only the owner has it.

## How far to trust it

- Each line in `lines` came with a quote. A script looked for that quote in its source: 5,130 of 5,146 were there word for word, and the other 16 were left out. That proves the quote, not that the line sums it up well.
- A second set of readers then went through every record again for what the first had missed. They found 3,179 more, marked `found on the second read`. A third read would find some too.
- The hook pages were written by agents from the versions, commits and records of each hook. Their version numbers were checked to exist. **"On" and "off" are what each record said on its own day, and several were overtaken.** Where the pages differ, [WHAT-HAPPENED.md](WHAT-HAPPENED.md) has the later word.
- Names, paths and private work were taken out, so a few lines are vaguer than their source.

## Hooks that were about this pipeline

| Hook | What it was for | How it ended, by its own record |
|---|---|---|
| [prefetch_nudge](hooks/prefetch_nudge.md) | The owner wanted Prefetch made a task that is picked automatically and very easily, and is always known to the accounts. | Prefetch note off since 23 Dec and retired on 24 Dec: followed 0 times in 29, and its hook still started on every read, search, command and message. |
| [bare_agents_note](hooks/bare_agents_note.md) | The owner asked for a hook for bare-agents to be wired in before firing it, following the latest recommended approach, and for these bare agents to be used once there is a plan or one is bei | retired. |
| [skill_nudge](hooks/skill_nudge.md) | A note when a chat runs a skill's script without having loaded the skill, because the owner said that no skills were ever being used; on 12 Dec 2026 the owner said yes, to build it. | On. |
| [agents_cap](hooks/agents_cap.md) | Ask the owner before a run of bare agents whose caps total more than USD 5. | Retired on 23 Dec 2026. |
| [route](hooks/route.md) | to start the right skill from the owner's words: "Descriptions did not start skills in the measured runs; the push hook did." That is the commit message, not the owner's quote. | on, as far as the packet shows. |
| [lanes](hooks/lanes.md) | "Names the right skill at the moment it applies". | Off by default. |
| [lane_hooks](hooks/lane_hooks.md) | Testing skill-lane hooks in trials: "Evidence for the lane hooks: the results and the lab that produced them". | A lab script, kept as evidence for ADR-0009. |
| [plan_skills](hooks/plan_skills.md) | On 24 Dec 2026 the owner asked for a plan always to be made for all working tasks that cannot be resolved quickly, for a certain expected tool call to invoke a plan with skills, and said thi | not approved for any login. |
| [memory_read](hooks/memory_read.md) | The owner said these were the 2 hooks they wanted for the CLAUDE.md global file, and that it should keep drift from happening. | **Off and retired**. |
| [load_guide](hooks/load_guide.md) | No words from the owner in the packet. | Removed from this repo on 2026-11-25 with the cut to artwork and one plugin. |
| [milestone](hooks/milestone.md) | The owner asked (7 Dec) that at every 250k of context used, a hook fire and force a quick review and update: quickly review the statistics, run self-eval, update the Lessons.md file with the | Retired and off. |
| [windows_slips](hooks/windows_slips.md) | The owner said it helps prevent backslash slips and other odd Windows slips that happen often in programming. | On. |
| [skill_log](hooks/skill_log.md) | A hook logs every load. | on, going by the latest records: listed "Live". |

## The other hooks

| Hook | What it was for | How it ended, by its own record |
|---|---|---|
| [act_notes](hooks/act_notes.md) | "says the owner's own line at the moment a chat does the act the line is about" (the script's description, not a quote from them). | retired 23 Dec 2026 after the hook audit, and deleted on 24 Dec. |
| [advisory](hooks/advisory.md) | One PreToolUse process for four independent, note-only reminder handlers. | Retired. |
| [buffer](hooks/buffer.md) | the owner asked for a note in the autocompact buffer hook to make sure all outputs are collected (H0868). | Retired. |
| [bus_gate](hooks/bus_gate.md) | Handing a chat what is new on a shared bus file at the end of its round, with no model call in between. | On. |
| [clock](hooks/clock.md) | A chat takes date and time from the PC's clock, not a guess. | On, as far as the packet shows. |
| [compact_reorient](hooks/compact_reorient.md) | After a compaction, it put back the compaction count and the skill map. | Retired. |
| [consolidation_due](hooks/consolidation_due.md) | the owner said they would rather set it to 30 days, with a scheduled reminder to run the consolidation of the md files across all projects, which then decides the global MD changes. | retired on 28 Dec by the owner. |
| [design_prompt](hooks/design_prompt.md) | pointing a chat at the design studio "when [the owner] asks for UI or design work" (docstring, number 1931). | retired on 2026-11-25. |
| [flag_watch](hooks/flag_watch.md) | warn when a cached Claude Code feature flag that touches effort or model is switched on. | unclear whether it was running. |
| [gate](hooks/gate.md) | the owner said to keep bus-gate because it stops excessive cached reads. | On and kept, not replaced. |
| [habit_notes](hooks/habit_notes.md) | It said "one of [the owner]'s working rules at the tool call it is about", taken "from his old memory". | Retired on 23 Dec 2026 and removed on 24 Dec 2026. |
| [house_lines](hooks/house_lines.md) | "says one of [the owner]'s working rules, in their words, at the moment the act it covers comes up." (the file's own description, not a quote from the owner) | retired and removed (f9371123). |
| [job_owner](hooks/job_owner.md) | Telling a chat that another chat holds the job folder it is working in. | Retired on 8 December on the owner's word. |
| [line_notes](hooks/line_notes.md) | "says [the owner]'s own line at the moment the act it is about is called." | Retired and removed on 24 Dec 2026. |
| [motion_notice](hooks/motion_notice.md) | The owner asked that item 4 come with a hook that sends them a notification that it is starting, saying what it is doing and the expected time it will take. | retired. |
| [pc_clock](hooks/pc_clock.md) | stop chats writing dates and times from memory. | on, as the rebuilt `clock.py`, which replaced the 8 Dec version. |
| [posttooluse_checks](hooks/posttooluse_checks.md) | "PostToolUse checks: drift check + original-file fingerprint check." (file header, number 1768). | unknown. |
| [pre_compact](hooks/pre_compact.md) | To copy the transcript before a compact, "so the pick-up point survives the summary" (file header, not the owner's words). | Retired on 8 Dec, replaced by the milestone hook on the owner's word. |
| [repo_watch](hooks/repo_watch.md) | to judge a shell command by what it did to protected repos, not by its text. | not shown as on. |
| [route_hooks](hooks/route_hooks.md) | test hooks for the "lane-into-lane test": each lane is its own chat, run as a chain of stages with skills. | a lab hook, kept in lane-lab and carried over on 2026-12-23. |
| [session_orient](hooks/session_orient.md) | To print "a short read-only orientation block" at session start. | Unknown. |
| [session_start](hooks/session_start.md) | So a new session starts oriented and skips the first look-around tool calls. | The bash version was removed on 27 Nov with the old start files. |
| [skill_freeze](hooks/skill_freeze.md) | To stop any chat editing a skill once the skills were rebuilt; ideas go to the job's CANDIDATES.md instead (the docstring calls this the owner's decision, December 2026, number 4050). | Removed. |
| [stop_check](hooks/stop_check.md) | Run a repo's quick test when Claude says it is finished, and send it back if the test fails. | Removed on 12-08 as bloat. |
| [stop_handover](hooks/stop_handover.md) | If there is no fresh, complete handover note, write a facts-only draft. | Off: built, and not installed as of the wrap-up (Lessons). |
| [work_notes](hooks/work_notes.md) | 4 note-only hooks from card C10. | on. |

**Installers, helpers and tests, a few lines each:** [apply_settings](hooks/apply_settings.md), [consolidate](hooks/consolidate.md), [consolidation](hooks/consolidation.md), [fire_note](hooks/fire_note.md), [freeze](hooks/freeze.md), [github_rules](hooks/github_rules.md), [guess](hooks/guess.md), [install](hooks/install.md), [lessons](hooks/lessons.md), [live_filters](hooks/live_filters.md), [notice_state](hooks/notice_state.md), [nudge](hooks/nudge.md), [owner](hooks/owner.md), [register](hooks/register.md), [register_compact_hooks](hooks/register_compact_hooks.md), [skill_count](hooks/skill_count.md), [speed_setup](hooks/speed_setup.md), [switch](hooks/switch.md), [watch_gate](hooks/watch_gate.md).

**Left out of this public copy:** 10 pages on security guards and on one private project's hooks, and the lines about them, because they say where those guards fail. The owner has them.
