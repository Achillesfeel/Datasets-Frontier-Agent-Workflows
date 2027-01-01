# The map

Every script and hook behind the Frontier Loadout: what it does, how it was tested, where it broke, and where to read it. Click any name.

```text
 YOU
  │  ask
  ▼
 CLAUDE BOOST ──► full speed for Claude's work on a busy PC
  │                                        (gone: nothing does it)
  ▼
 1 RUN ────► many commands in one call
  │
  ▼
 2 HOLD ───► the project in memory, searched on the graphics card
  │
  ▼
 3 PACK ───► everything a job needs, in one file
  │
  ▼
 4 SEND ───► bare agents, many at once
  │
  ▼
 5 CHECK ──► a script proves what they said
  │
  ▼
 6 BUILD ──► Haiku, Sonnet, Opus, Fable, round until right
  │                 ▲                │
  │                 └── not right ───┘
  ▼
 ONE FINISHED THING
  │
 7 TRACK ──► what it cost, and what worked
 8 REMIND ─► gets a chat to use all of this by itself
```

## The stages

| Stage | In one line | Scripts |
|---|---|---:|
| [1 Run](stages/1-run.md) | Send many commands or look-ups in one go, so the chat waits once. | 13 |
| [2 Hold](stages/2-hold.md) | Read the project off the drive once, keep it in memory, and answer from there. | 10 |
| [3 Pack](stages/3-pack.md) | Put everything a job needs in one file, so nobody goes looking. | 9 |
| [4 Send](stages/4-send.md) | Start bare agents, give each one its packet, and collect the answers. | 6 |
| [5 Check](stages/5-check.md) | Prove what came back with a script, before anyone trusts it. | 7 |
| [6 Build](stages/6-build.md) | Join the stages, cheapest model first, and go round until it is right. | 5 |
| [7 Track](stages/7-track.md) | Know what is still running, what it cost, and what worked. | 3 |
| [8 Remind](stages/8-remind.md) | Get a chat to use all of this without being told. | 2 |

## The biggest gains on record

Each one is true for its conditions, and only those.

| What | Without | With | Measured on |
|---|---|---|---|
| [Claude Boost](scripts/claude-boost.md), efficiency mode off | 2.39 s | 0.92 s | one fixed job, PC full, 5 runs each. No gain on an idle PC |
| [`worker.py`](scripts/worker.md), one call for everything | 14.3 s | 0.52 s | eight commands that wait for each other, 2 pairs |
| [`local_pool.py`](scripts/local_pool.md), workers kept running | 0.82 s | 0.15 s | 96 small made-up jobs. No gain on one long job |
| [`gh_batch`](scripts/gh_batch.md), many GitHub look-ups | 15.9 s | 2.8 s | 30 look-ups, two rounds, on its PowerShell version |
| [`packet.py`](scripts/packet.md), a full packet | 31 of 149 files | 74 of 149 files | 48 past changes in 4 projects |
| [`holder.py`](scripts/holder.md), the project kept in memory | 4.8 s | 1.2 s | 12 questions, after 5.5 s to open. Word search took 0.15 s on that small project |

## The evolution, by date

| Born | Script |
|---|---|
| 2026-10-22 | [`swarm.py`](scripts/swarm.md) |
| 2026-11-16 | [**Claude Boost**](scripts/claude-boost.md) |
| 2026-11-19 | [`worker.py`](scripts/worker.md) |
| 2026-11-20 | [`frontier_capacity.py`](scripts/frontier_capacity.md) |
| 2026-11-21 | [`gh_batch.py`](scripts/gh_batch.md), [`local_pool.py`](scripts/local_pool.md), [`gh-batch.ps1`](scripts/gh-batch-ps1.md), [`batch-local-work`](scripts/batch-local-work.md), [`batch-reads`](scripts/batch-reads.md) |
| 2026-11-26 | [`build_slice_packet.py`](scripts/build_slice_packet.md) |
| 2026-11-27 | [`chunk_packets.py`](scripts/chunk_packets.md), [`run_worker.py`](scripts/run_worker.md) |
| 2026-11-28 | [`prefetch.py 1.x`](scripts/prefetch-1.x.md), [`run_tool_worker.py`](scripts/run_tool_worker.md) |
| 2026-12-04 | [`bare.py`](scripts/bare.md), [`bridge.py`](scripts/bridge.md), [`calibrate.py`](scripts/calibrate.md), [`count.py`](scripts/count.md), [`embed.py`](scripts/embed.md), [`folder_packet.py`](scripts/folder_packet.md), [`holder.py`](scripts/holder.md), [`index.py`](scripts/index.md), [`meaning_packet.py`](scripts/meaning_packet.md), [`packet.py`](scripts/packet.md), [`reservation.py`](scripts/reservation.md), [`run_oneshot.py`](scripts/run_oneshot.md), [`save.py`](scripts/save.md), [`gitsteps.py`](hooks/gitsteps.md) |
| 2026-12-05 | [`bare_agents_note.py`](hooks/bare_agents_note.md), [`bridge_batch.py`](scripts/bridge_batch.md), [`lane.py 1.x`](scripts/lane-1.x.md), [`prefetch_nudge.py`](hooks/prefetch_nudge.md), [`run_chain.py`](scripts/run_chain.md) |
| 2026-12-18 | [`synthesis_check.py`](scripts/synthesis_check.md) |
| 2026-12-22 | [`flow_io.py`](scripts/flow_io.md), [`job_packet.py`](scripts/job_packet.md), [`questions.py`](scripts/questions.md), [`workflow.py`](scripts/workflow.md) |
| 2026-12-24 | [`around.py`](scripts/around.md) |
| 2026-12-31 | [`alive.py`](scripts/alive.md), [`apply_reviewed.py`](scripts/apply_reviewed.md), [`check_pages.py`](scripts/check_pages.md), [`do.py`](scripts/do.md), [`doc_packets.py`](scripts/doc_packets.md), [`engine.py`](scripts/engine.md), [`frontier.py`](scripts/frontier.md), [`index_compare.py`](scripts/index_compare.md), [`playbook.py`](scripts/playbook.md), [`pr_table.py`](scripts/pr_table.md), [`proof.py`](scripts/proof.md), [`rows_check.py`](scripts/rows_check.md), [`spend.py`](scripts/spend.md), [`stage.py`](scripts/stage.md), [`verify_run.py`](scripts/verify_run.md), [`burst`](scripts/burst.md) |

`frontier_capacity.py` and `local_pool.py` were lost with Claude Boost and came back on 31 December as a few lines that point at `stage.py`.

## In use today

| Script | What it does | Does it help? |
|---|---|---|
| [`batch.py`](today/batch.md) | Runs many commands in one call, so the model does not need a turn for each | only shown to run |
| [`gh.py`](today/gh.md) | Reads many things from GitHub in one go, and never changes anything there | not tested |
| [`lane.py`](today/lane.md) | It reads a project once, keeps it in memory, and answers questions about it | thin: one or a few runs |
| [`prefetch.py`](today/prefetch.md) | The first call on a job: it loads the project, runs first checks and finds the code nearest your words | only shown to run |
| [`files.py`](today/files.md) | Shows what fills a folder, and which files are the same | only shown to run |
| [`pack.py`](today/pack.md) | It gathers what one job needs into one file that a bare agent can read | only shown to run |
| [`send.py`](today/send.md) | Asks one question about many files at once, using many AI helpers that have no tools | can't tell |
| [`trace.py`](today/trace.md) | It sends small AI helpers (Haiku) to answer questions about a project's code | thin: one or a few runs |
| [`doers.py`](today/doers.md) | Sends AI helpers, each with tools and a folder, to do a whole job | thin: one or a few runs |
| [`crew.py`](today/crew.md) | It keeps bare AI helpers (no tools) loaded, so each can answer, be wiped and take the next job | thin: one or a few runs |
| [`loop.py`](today/loop.md) | You ask for one thing. Several models work on it in rounds until it passes, or it hands back the best so far | only shown to run |
| [`build.py`](today/build.md) | Takes one request and makes one finished thing, in ten steps | thin: one or a few runs |
| [`db.py`](today/db.md) | It searches what has been measured and learnt, and lists your own past runs | only shown to run |
| [`serve.py`](today/serve.md) | It starts with every chat and adds five tools beside Bash: burst, find, ask, write and fix | thin: one or a few runs |
| [`hook.py`](today/hook.md) | It fetches project facts and matching code for a chat, without being asked | only shown to run |

## The hooks, installers and helpers

| Name | What it does | Does it help? |
|---|---|---|
| [`act_notes`](hooks/act_notes.md) | It reminded a chat of the owner's rule just as it did the thing the rule covers | thin: one or a few runs |
| [`advisory`](hooks/advisory.md) | It ran four reminder checks in one go before a tool was used, adding notes but never blocking | thin: one or a few runs |
| [`agents_cap`](hooks/agents_cap.md) | Asked the owner before bare agents launched with caps totalling over USD 5 | thin: one or a few runs |
| [`apply_settings`](hooks/apply_settings.md) | A hand-run installer that changed which events set off hooks in `settings.json`. Now removed | not tested |
| [`buffer`](hooks/buffer.md) | It told a chat, once, to save its work before a compact (when the chat gets squashed to free room) | thin: one or a few runs |
| [`bus_gate`](hooks/bus_gate.md) | Hands a chat what is new on a shared bus file when its round ends, with no model call in between | thin: one or a few runs |
| [`clock`](hooks/clock.md) | It gives the chat the PC's date and time, and notes wrong time stamps | thin: one or a few runs |
| [`compact_reorient`](hooks/compact_reorient.md) | After a chat is shrunk (compacted), it reminded Claude of the count and the skill list | thin: one or a few runs |
| [`consolidate`](hooks/consolidate.md) | A helper for the three-weekly notes review, run by typed commands | not tested |
| [`consolidation`](hooks/consolidation.md) | The installer that set up a start-of-session reminder called `consolidation-due.py` | not tested |
| [`consolidation_due`](hooks/consolidation_due.md) | At session start, it reminded the owner that the three-weekly tidy-up of notes was due | thin: one or a few runs |
| [`design_prompt`](hooks/design_prompt.md) | When a request looked like design work, it added a note telling the chat to read the studio's start-up file first | thin: one or a few runs |
| [`fire_note`](hooks/fire_note.md) | An installer (not a hook) that copied in `bare-agents-note.py` and switched it on | not tested |
| [`flag_watch`](hooks/flag_watch.md) | Warns you when a hidden Claude Code setting that can change effort or model is switched on | only shown to run |
| [`freeze`](hooks/freeze.md) | An installer (`install_freeze.py`) for a hook that refused AI edits to files in skills folders | only shown to run |
| [`gate`](hooks/gate.md) | It hands a chat only what is new on a shared notes file (the "bus"), with no model call in between | thin: one or a few runs |
| [`github_rules`](hooks/github_rules.md) | It reads each code store's branch safety rules, then prints a command to set them and one to undo it | not tested |
| [`gitsteps.py`](hooks/gitsteps.md) | The push hook: it stepped in before a push to name skills and run checks | thin: one or a few runs |
| [`guess`](hooks/guess.md) | A helper that guesses up to two skills from your message, even with typos | can't tell |
| [`habit_notes`](hooks/habit_notes.md) | It showed the AI one of the owner's working rules when it used a matching tool | thin: one or a few runs |
| [`house_lines`](hooks/house_lines.md) | It reminded a chat of one of the owner's working rules just as that rule applied | thin: one or a few runs |
| [`install`](hooks/install.md) | Puts a named hook on every login, or takes it off | not tested |
| [`job_owner`](hooks/job_owner.md) | It told a chat when another chat held the job folder it was working in | thin: one or a few runs |
| [`lane_hooks`](hooks/lane_hooks.md) | A lab test script: it nudges the AI to load the right skill at the right moment | thin: one or a few runs |
| [`lanes`](hooks/lanes.md) | It names the right skill at the moment it is needed | thin: one or a few runs |
| [`lessons`](hooks/lessons.md) | A helper command that adds one dated line to a project's LESSONS.md without reading the file | only shown to run |
| [`line_notes`](hooks/line_notes.md) | It showed the AI one of the owner's own rules just as it was about to do the thing that rule covers | thin: one or a few runs |
| [`live_filters`](hooks/live_filters.md) | A live test of which commands start the bus gate's Claude Code "if" filters. It is not a hook | thin: one or a few runs |
| [`load_guide`](hooks/load_guide.md) | When a chat starts using a studio app, it hands the chat that app's guide | not tested |
| [`memory_read`](hooks/memory_read.md) | It made a chat read the whole global memory file before doing any work | did harm |
| [`milestone`](hooks/milestone.md) | At every 250,000 tokens of chat used, it told Claude to pause, review, save lessons and carry on | thin: one or a few runs |
| [`motion_notice`](hooks/motion_notice.md) | It told the owner that a motion design job was starting, by pop-up and phone-style push | only shown to run |
| [`notice_state`](hooks/notice_state.md) | A small helper (not a hook) that tried to stop the same reminder showing twice | not tested |
| [`nudge`](hooks/nudge.md) | An installer (`install_nudge.py`) that put the Prefetch nudge on each login; it is not itself a hook | thin: one or a few runs |
| [`owner`](hooks/owner.md) | An installer (`install_owner.py`) that wired the `job-owner.py` hook in. It is not a hook itself | not tested |
| [`pc_clock`](hooks/pc_clock.md) | It tells the chat the PC's date and time, so it does not guess | thin: one or a few runs |
| [`plan_skills`](hooks/plan_skills.md) | It reminds the chat to write a step list and name a skill on the steps. It never blocks or asks | thin: one or a few runs |
| [`posttooluse_checks`](hooks/posttooluse_checks.md) | A check made to run after the AI uses a tool: it reports changed originals and facts that no longer match, and fixes nothing | not tested |
| [`pre_compact`](hooks/pre_compact.md) | It saved a copy of the chat record before the chat was squashed into a summary | only shown to run |
| [`register`](hooks/register.md) | An installer that sets up the `cloud-guard.sh` safety hook, so it can ask before risky commands | only shown to run |
| [`register_compact_hooks`](hooks/register_compact_hooks.md) | A helper, not a hook: it adds the after-compaction hook to Claude's settings files | only shown to run |
| [`repo_watch`](hooks/repo_watch.md) | After a shell command, it tells Claude if protected files changed without the owner being asked | thin: one or a few runs |
| [`route`](hooks/route.md) | When your words match a skill, it suggests up to 2 of them. It never blocks | thin: one or a few runs |
| [`route_hooks`](hooks/route_hooks.md) | A lab test hook that walks one chat through its work stages, one skill at a time | not tested |
| [`session_orient`](hooks/session_orient.md) | It shows a short, read-only "where things stand" note when a session starts | not tested |
| [`session_start`](hooks/session_start.md) | Gives a new or compacted chat a few short facts so it knows where it is | only shown to run |
| [`skill_count`](hooks/skill_count.md) | It counts how often each skill was loaded, using the log made by `skill_log.py` | only shown to run |
| [`skill_freeze`](hooks/skill_freeze.md) | It refused edits to skills, so new ideas went into a notes file instead | only shown to run |
| [`skill_log`](hooks/skill_log.md) | It quietly writes one line each time a skill is loaded | thin: one or a few runs |
| [`skill_nudge`](hooks/skill_nudge.md) | Adds a note when a chat runs a skill's script without first loading the skill. It never blocks | thin: one or a few runs |
| [`speed_setup`](hooks/speed_setup.md) | An installer (`speed-setup.sh`), not a hook: it added OCR/PDF tools and GNU parallel in cloud sessions | not tested |
| [`stop_check`](hooks/stop_check.md) | When Claude says it has finished, this runs the project's quick test and sends Claude back if it fails | can't tell |
| [`stop_handover`](hooks/stop_handover.md) | When the agent stops, it drafts a facts-only handover note if a fresh, complete one is missing | not tested |
| [`switch`](hooks/switch.md) | It checks whether the owner has switched a hook off | thin: one or a few runs |
| [`watch_gate`](hooks/watch_gate.md) | It watched a shared message file and woke the chat when new text arrived | not tested |
| [`windows_slips`](hooks/windows_slips.md) | It catches common Windows command mistakes as an AI agent works | thin: one or a few runs |
| [`work_notes`](hooks/work_notes.md) | Four hooks that leave warning notes or save a chat copy. They never block | thin: one or a few runs |

## How to read "Does it help?"

It is the best result on the page, out of 126 pages.

| Word | What it means | Pages |
|---|---|---:|
| proven | a measured gain, with something to compare it with | 2 |
| thin | one or a few runs | 62 |
| can't tell | tested, but the conditions were not written down | 7 |
| only shown to run | its checks or a fix were proven. Nobody measured whether it helps | 21 |
| did harm | it was measured making things worse | 1 |
| not tested | no test on record | 33 |

"Proven" belongs to the test named on the page, not to every use of the script.

## What changed, measured

[Before and after, with every number](WHAT-CHANGED.md), for the fixes of 1 January 2027.

## Good ideas one setting spoiled

[The ones found so far](TIGHT-SETTINGS.md), what the setting did, and the small change that gives each a fair go.

## What is still to be written up

- **Stage 1, Run, has its whole story:** how it evolved, each choice and why, and every stat. Stages 2 to 8 have the drawing and the cards, and get the same when each is looked at.
- **Scripts on record with no card yet:** `ledger.py`, `workflow_adoption.py`, `launcher_origin.py`, `witness.py`, `verify.py`, `prepare.py`, `score.py` and `replay.py`. They belong to stages 5 to 7, and most were made to run or mark a study.

## How these pages were made

Bare agents wrote each card from that script's own code, history and records. Other bare agents then checked all 135 cards, ten of them private, against the same evidence: 59 had nothing wrong, and the other 76 were corrected. The full record under each card was copied in by a script. A claim with no test conditions behind it is marked "can't tell", because one such claim about Claude Boost was repeated for weeks as if it were proof.
