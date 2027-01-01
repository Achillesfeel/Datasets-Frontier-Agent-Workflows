# What was built, dropped and brought back

Gathered on 1 January 2027. Oldest first in each part. Every version of a script, with what it gained and lost: `python research/pipeline/find.py --script packet.py`.

## Claude Boost (dates are 2026 unless marked; "undated" lines follow the dated ones)

- **21 Nov** Claude Boost 1.5 was installed, running and merged on main, covering all Claude and Codex tool work. (overtaken 10 Dec: listed as retired)
- **28 Nov** The private handoff repository for Claude Boost was given the role of before-and-after test template.
- **28 Nov** The Boost Task Helper, `batch-reads`, was retired because Prefetch replaces it, to keep one name per tool. It was said to be installed nowhere.
- **6 Dec** The Claude Boost logo task was retired.
- **10 Dec** Claude Boost is listed as retired.
- **Undated** `batch-reads` was set off everywhere except the Boost project.
- **Undated** Claude Boost was retired with no replacement. 32 runs showed no speed-up, and after two rebuilds and 159 of 159 checks it still showed none and ran 0.63 s slower under load, so the owner wiped it. (can't tell: no record gives the task, the model or how busy the PC was in those 32 runs. On a full PC it took a fixed job from 2.39 s to 0.92 s, and on an idle one it changed nothing. See [its page](scripts/claude-boost.md))
- **Undated** Its folders went to the Recycle Bin, the owner ran the GitHub delete, and only the logos were kept. Another line says the purge was still waiting.
- **Undated** Standing: it should stay retired, and remaining mentions are leftovers to purge.

## Batching (local shell work)

- **21 Nov** Claude's batching entry point was the global skill `batch-local-work`, with a short rule in the user CLAUDE.md.
- **24 Nov** The skill tells a chat and workflow workers to do local shell work in as few round trips as possible.
- **25 Nov** Version 1.2.1 was live. It groups known shell steps into few calls, stops on the first error and keeps hard-to-undo steps in their own call.
- **25 Nov** Only steps that need no judgement of the previous output are batched together.
- **25 Nov** Reserved steps, such as deleting, paid runs and hook or setting changes, are never put in a batch.
- **Undated** Version 1.2.0 was installed. (overtaken 25 Nov: 1.2.1 was live)

## GitHub batching

- **21 Nov** The helper `gh-batch.ps1` was built and tested but not installed. It runs read-only lookups 8 at a time, returns one ordered JSON array and refuses write flags.
- **28 Nov** `batch-reads` was retired in favour of Prefetch (see Claude Boost).
- **Undated** `batch-reads` 1.0.3 says it is not for one work project's chats, because `batch-local-work` does that job. (overtaken 28 Nov: `batch-reads` retired)
- **Undated** `prefetch.py` runs up to 16 read-only GitHub GET requests in parallel, with ordering, retries, paging, size caps and a deadline. Each failure stays on its own row and does not sink the batch.
- **Undated** Three or more GitHub REST reads go in one call, up to 16 at once.
- **Undated** A response over the size cap becomes a failed row.
- **Undated** The batch stops at a deadline and marks unfinished requests as exit 124 rows.
- **Undated** Rows are streamed as they finish, so a caller that times out keeps the finished ones.
- **Undated** A spent GitHub rate limit stops a read batch at once and names the reset time.
- **Undated** The owner's script library reads every open pull request through Prefetch's reader.
- **Undated** The `merge` and `prs` tools were later cut.

## Prefetch

- **28 Nov** Prefetch, a fixed batch reader and public plugin, replaced `batch-reads` and was added to the marketplace install path.
- **1 Dec** A one-line backslash warning was added to the packet, and its tests pass.
- **3 Dec** 1.2.0 added context packets for code and tests, and whole-folder packets for tool-less agents. It was merged with Bare Agents 1.3.0.
- **3 Dec** 1.4.0 added a tokenless count, a warm index, and a holder and bridge that keep a directory live in RAM, and corrected the batch guidance. It was merged with Bare Agents 1.5.0 and is recorded in the plugin cache.
- **4 Dec** The Prefetch and Bare Agents pages were rewritten and the Playbook removed.
- **4 Dec** An instruction was given to take 6.8 GB of the graphics card. (overtaken 13 Dec: replaced by a later choice, which the lines do not describe)
- **4 Dec** The plugin's display name was given a brand prefix.
- **4 Dec** The graphics card is freed when idle, and a stalled card is force-shut.
- **4 Dec** The unused `index.py query` and some flags were cut.
- **4 Dec** The rebuilt Prefetch and Bare Agents passed tests (96 and 158) and were reported merged.
- **5 Dec** Earlier GPU and chain work from unmerged branches was brought in: the two-model merge, lane and bridge batch tools and per-key wave caps. It shipped as Prefetch 1.7.0 and Bare Agents 2.2.0, merged and installed on four logins.
- **5 Dec** `lane.py` shipped with the holder and bridge to four logins. It holds a big run's folder open so a second set of agents can check findings, closes with one short page and never deletes anything.
- **5 Dec** A later lane run confirmed 202 of 235 reader lines for 1.29 dollars.
- **5 Dec** Scripts now say when a reading merits a Bare Agents run.
- **5 Dec** Meaning packets merge two models by default, falling back to one, then to keywords.
- **5 Dec** Graphics-card indexing was sped up by padding chunks by length bucket.
- **7 Dec** Every login now loads Prefetch and Bare Agents from a private plugin repository. (overtaken 24 Dec: public marketplace)
- **12 Dec** The graphics-card route was restored by copying its models, giving 77.5 against 13.0 chunks per second.
- **12 Dec** The Bare Agents page required running the Prefetch skill first.
- **16 Dec** GPU meaning matching and a warm index were in Prefetch 1.8.2 on three logins.
- **16 Dec** The reference page now says how batch size behaves on the processor, with no code change.
- **20 Dec** The rule to use Prefetch in every process was dropped, with approval reported by Claude. (partly overtaken 23 Dec: memory lines on using Prefetch, and on it as step 1, were restored)
- **22 Dec** Prefetch and Bare Agents live in one combined repository as separately installable plugins. (overtaken 31 Dec: joined into one plugin)
- **22 Dec** Prefetch 1.10.0 and Bare Agents 2.6.0 were delivered through a private marketplace. Prefetch 1.10.0 numbers lines as git does, returns `no_match` for empty results and refuses comment or test lines as evidence.
- **22 Dec** 1.11.0 allows only one writing process per index folder. It was delivered with Bare Agents 2.7.0.
- **22 Dec** The count report now groups by folder only.
- **22 Dec** Two briefs that would write one packet are refused.
- **22 Dec** Counting no longer opens online-only cloud files.
- **22 Dec** A no-refresh option was added to the changed-files command.
- **23 Dec** The Prefetch repository was archived by this date; whether the skill was replaced is left unanswered. (settled 1 Jan 2027: Frontier Loadout replaced it)
- **23 Dec** Prefetch 1.11.1 and Bare Agents 2.7.1 were delivered.
- **23 Dec** The keywords-only flag was removed from example commands but kept in the README demo.
- **23 Dec** The skill page again says to rank text on the GPU. 1.11.2 made the graphics card the default for searches again, and was delivered.
- **23 Dec** RAM index and GPU use no longer need approval; reserve still does.
- **23 Dec** Chats searching one tree are told to share one lane.
- **23 Dec** Job packets refuse characters that can forge numbered lines.
- **23 Dec** A lane writes its closing page only after the holder stops.
- **23 Dec** Folder packets fence each file and continue past one that does not fit.
- **23 Dec** Prefetch 1.11.3 and Bare Agents 2.7.2 were delivered.
- **23 Dec** Prefetch's own checks now run on GitHub.
- **23 Dec** Prefetch 1.11.4 and Bare Agents 2.7.3, both guide updates, were delivered.
- **23 Dec** Memory v1.2.5 restored lines on using Prefetch and Bare Agents and on Prefetch as step 1. Memory also says Prefetch searches are not a heavy GPU program, and its lines on scripts, Prefetch, GPU and Bare Agents were reworded as facts.
- **23 Dec** One command now fetches what every step of a slice or job needs before it starts.
- **23 Dec** Prefetch 1.12.0 with Bare Agents 2.8.0, then 1.12.1 with 2.8.1, were delivered.
- **24 Dec** Each account got both plugins from the public marketplace, with synced copies switched off on the PC. (overtaken 1 Jan 2027: Prefetch came off every login)
- **24 Dec** By the owner's decision, `--device auto` leaves a busy NVIDIA card alone and uses the processor.
- **24 Dec** A failed card is retried after a day.
- **24 Dec** Prefetch 1.12.2 and Bare Agents 2.8.2 were delivered.
- **24 Dec** Tests were consolidated from 251 files to 16 and meta-tests removed.
- **24 Dec** 1.13.0 restored what the 1.9.0 rewrite dropped (141 lines, with no Bare Agents comparison on record). It was delivered with Bare Agents 2.8.4.
- **24 Dec** Guidance returned on batch sizes, memory, budgets, eight options, one reader without Bare Agents, token sizing, two passes and two grabs.
- **24 Dec** A tuner names the fastest token limits and budgets for a machine.
- **25 Dec** Lane close clears the note of a confirmed-ended holder instead of asking for manual removal.
- **25 Dec** Another chat's out-of-date holder is left running and a new lane opened.
- **25 Dec** Prefetch 1.13.1 and Bare Agents 2.8.5 were delivered.
- **25 Dec** A replay benchmark counts how many touched files were in the packet.
- **25 Dec** Prefetch 1.13.2 and Bare Agents 2.8.6 were delivered.
- **27 Dec** After a miss in a named repository, Prefetch widens the search to the owner's other repositories instead of leaving that to the owner.
- **27 Dec** The quick-start guidance on lane location, closing and checking was lost.
- **27 Dec** With Bare Agents missing, "stop and ask" was replaced by offering a plain reader after asking.
- **27 Dec** Tests were removed from Prefetch and Bare Agents, along with a direct-run helper and the no-NumPy promise.
- **27 Dec** The migration steps lost the check of the reported version in a fresh session.
- **28 Dec** Close refuses pages inside the project and replaces only its own earlier closing pages.
- **28 Dec** Close stops only the holder its own open started, refusing other computers or logins.
- **28 Dec** Holders from 1.13.2 or earlier are no longer stopped by close.
- **28 Dec** A holder-ended flag records the user's word that the holder has ended, and ends no process.
- **28 Dec** 1.14.0 released the three lane-close fixes with a new flag. Bare Agents stayed at 2.8.7.
- **28 Dec** A lane gets no holder on a drive without file locks.
- **28 Dec** Lane status, check and changed ask only the lane's own holder.
- **28 Dec** Reopening a lane during a close, or opening a folder that cannot be locked, is refused.
- **28 Dec** Widening a packet accepts only a passed `needs_context` answer or a person's strict JSON answer.
- **29 Dec** All records of the 28 December review and build were put on GitHub so they are not on one PC only.
- **30 Dec** 1.15.2 documented the earlier releases, the move to a held index and the packet selection measurements.
- **30 Dec** Grouped check reports are kept inside each job's private folder.
- **31 Dec** Sixteen working instructions dropped by the 1.15.2 rewrite were restored, including "Fetch first, then work" and one lane per tree.
- **31 Dec** The plugin was removed because Frontier Loadout replaced it.
- **1 Jan 2027** Prefetch came off every login and its repository was archived.
- **Undated** Prefetch was brought in house as an internal plugin, with the public repository a copy updated by hand; 30 bare workers fixed 22 known faults.
- **Undated** A later line says Prefetch and Bare Agents are updated in their own repositories, with one installed copy each.
- **Undated** Duplicate copies of both plugins were removed so each method has one owner. Historical names must be resolved before counting.
- **Undated** A 1.0.3 test fix was only staged, because the run was read-only.
- **Undated** One Fable chat was iterating Prefetch and Bare Agents; another had the Prefetch tool and was working on a safe project with bare agents.
- **Undated** 1.3.0 added `meaning_packet.py` and was merged with Bare Agents 1.4.0.
- **Undated** The holder's start-up pass was renamed in a merged pull request.
- **Undated** The indexer survived a hard kill, and the holder and bridge shipped in 1.4.1.
- **Undated** 1.4.3 got its front door back and timings were tuned. It was merged with Bare Agents 1.5.3 and the main skills plugin 1.4.2.
- **Undated** 1.5.0 and Bare Agents 2.0.0 were merged as a back-to-basics release.
- **Undated** The bridge was made to print any character.
- **Undated** `test_direct_run.py` was carried over from the public repository so CI runs it on every pull request. (overtaken 27 Dec: the direct-run helper was removed)
- **Undated** A merge made both plugins work on Linux as well as Windows.
- **Undated** The owner's sorted rules went into the skills, with Prefetch at 1.8.0 and Bare Agents at 2.3.0.
- **Undated** 1.8.1 took private details out of 4 skill pages.
- **Undated** 1.8.7 flags clipped input even in small files. Prefetch also keeps whole characters.
- **Undated** The folder-punctuation fix went into the source without a release.
- **Undated** 1.9.2 checks a quotation against the current file even when length and timestamp are unchanged.
- **Undated** Live batches share keyword work across questions to cut round trips.
- **Undated** The guides show how to tell a live index from a file count, and when a cached quote can be stale.
- **Undated** 66 lines of operating guidance removed by a tidy were restored.
- **Undated** Pull request 22, with 14 reviewed fixes, was merged while 1.14.0 was still the installed version.
- **Undated** 1.15.0 is out and installed on all 4 logins, with no separate install check shown.
- **Undated** 1.15.4 (pull request 29) must merge with Bare Agents 2.8.13; it was still open.
- **Undated** A later batch of fixes has only partial test proof.
- **Undated** A slow test was copied into the private skills repository as a safety net and caught a planted bug.
- **Undated** Prefetch fetches everything a job will read before work starts. Whoever launches the agents runs it, and the reading agents need no skill or tool.
- **Undated** Prefetch never starts an agent. It only recommends bare agents when the named files pass 60,000 bytes; the note was tried on 198 kB and 3.2 MB folders, and the two stayed separate skills.
- **Undated** A research page says a Prefetch reference gives no permission to launch agents. (overtaken, undated: that rule was replaced)
- **Undated** Packet scripts give a doer named code and a one-shot a whole folder.
- **Undated** Packet building never opens files or folders whose names suggest secrets.
- **Undated** Whole-drive scans ran too long and were replaced by the `count.py` index, which also made the knowledge-base index.
- **Undated** Tools read Prefetch's index instead of walking folders, with identical results.
- **Undated** The live directory is for trees too big to refetch, trees many agents ask about, or exact checks of a finding.
- **Undated** Only the conducting chat opens a lane, not the launchers or bare agents. A plan to open one on every launch and have bare agents use the bridge was corrected.
- **Undated** A second chat on another login can check the same findings in a lane and compare.
- **Undated** One `lane.py` run confirmed 6 findings and rejected 1; a with-and-without trial is owed.
- **Undated** The chain's optional bridge check confirms each pick against the live directory.
- **Undated** Installing packages or a model for meaning ranking is left to the user. The libraries are installed on the owner's PC.
- **Undated** Extra model folders come from an environment variable, with no machine path in the code.
- **Undated** The reader is resolved from the active registration, with the cache only as a fallback.
- **Undated** `folder_packet.py` with a steps prompt sorted old folders, with UNSURE a fair answer.
- **Undated** `proof_stacked.py` gives a four-run proof for stacked patches; moving it to the kit was only suggested.
- **Undated** The one-pass sentence lives in the one-shot race script.
- **Undated** The scheduler got up to 2 warming agents and pre-made working copies; the separate gain is unmeasured.
- **Undated** A build of 5 scripts and a replay page was rejected as drifted.
- **Undated** The owner's script library was cut to five tools, with Prefetch among the listed replacements.

## Bare Agents

- **27 Nov** The `slicing-code-context` worker runs as a headless `claude -p` with no tools, settings or skills, at about 1,500 tokens of overhead.
- **27 Nov** Mass runs gained spend caps, confirmation above 10 workers, a stop on usage limits and resume.
- **27 Nov** A probe worker runs first, and the run is refused if a worker would load more than 3,000 tokens.
- **27 Nov** The skill became method only, because a bare worker starts with nothing. It had a wait for a yes, never the Agent tool, and a Playbook that grows from confirmed use. (overtaken 4 and 5 Dec: Playbook and asking removed)
- **28 Nov** `slicing-code-context` was renamed `bare-agents` and became its own plugin. It was kept because its script alone builds bounded, cited source packets for small or local workers.
- **28 Nov** The rename dropped Trailmark slicing and kept the rule never to use the Agent tool. 1.0.1 dropped the old name.
- **28 Nov** The launcher gained an optional `--effort`, and the skill describes staging a job across models.
- **28 Nov** 1.0.2 went to a release branch because pytest was missing, then to main after 49 of 49 tests passed. It made guards reach every worker.
- **29 Nov** 1.1.0 asks with agent count, model and cap, and stops new readers on a usage limit.
- **30 Nov** ADR-0006 and pull request 24 put a "Before you start" question on about 35 costly skills and on Bare Agents, which waited for a yes even on a typed command. (overtaken 4 and 5 Dec: asking removed)
- **1 Dec** `waves.py` began with 4 at a time, 30 seconds apart, one per project. The owner later asked for more speed.
- **2 Dec** `ba-launch.sh` was added to start one bare agent from a `BRIEF.md`; it passed 31 tests.
- **3 Dec** 1.1.3 was merged, allowed to start on its own with asking first. It added a launch card and launcher pulse, and puts skills given with `--skill` in the prompt so an agent skips the ask. No real agent run had been made. (asking overtaken 5 Dec)
- **3 Dec** Bare workers keep six named `CLAUDE_*` values. 1.1.4 made this cut, deliberately stopped passing the owner's `CLAUDE_CODE_*` settings and addressed the review notes on pull request 32.
- **3 Dec** 1.4.0 added `calibrate.py` and a detached orchestrator.
- **4 Dec** Ask-first blocks came out and the page was rewritten from 305 lines to 115.
- **4 Dec** The plugin's display name was given a brand prefix.
- **4 Dec** The one-shot default time limit was cut to 900 s, because no recorded good answer took longer. (kept 30 Dec)
- **4 Dec** `run_worker.py` was removed, leaving one-shots and doers; readers became one-shots with a contract flag.
- **4 Dec** The Trailmark slicer, `chunk_packets.py`, `build_slice_packet.py` and several flags were cut, because Prefetch's packets, sized in bytes, replace them. Cut flags include only-skills, system, the token limits and stagger, which became a control-file key. Unchanged docs may still state them.
- **5 Dec** The ask-first step was removed and replaced by a 5 dollar cap: a wave starts itself up to that per run.
- **5 Dec** The loosened skills went live with Bare Agents at 1.1.5.
- **5 Dec** With the guards deleted, a doer gets only the login's remaining PreToolUse hooks, and nothing blocks writes by doers.
- **5 Dec** A chain confirms its picks in one process, loading the Prefetch bridge once.
- **5 Dec** The page says what a doer's report holds and when it stops BLOCKED.
- **5 Dec** The packet limit was lowered to 2.4 MB. `run_oneshot.py` warns above 1.3 MB and refuses above 2.4 MB.
- **6 Dec** At 2.2.0, a wave starts itself up to 5 dollars a run; above that needs the owner's command.
- **8 Dec** `run_tool_worker.py` takes guard hooks from the login's own settings when `CLAUDE_CONFIG_DIR` is set.
- **12 Dec** The word "codex" returned to Bare Agents and was gone on 13 December.
- **12 Dec** A Codex rule on recording models and no automatic retry was copied in; it is no longer on the live page.
- **12 Dec** A doer whose last tool call was refused by a guard hook or permission check is reported failed. The launcher never adds a hook's missing step.
- **12 Dec** Having the launcher add the memory read was rejected.
- **12 Dec** Skilled doers exclude memory files from folders above their own; `run_tool_worker.py` passes these as `claudeMdExcludes`.
- **12 Dec** 2.2.2 made all-refused workers exit 10, but was unmerged and not deployed. (overtaken 13 Dec: the fix was merged; 2.3.1 carries it)
- **12 Dec** The owner's working rules were added to skill pages including Bare Agents and Prefetch. (overtaken, undated: the new live page carries none of the memory-line rules)
- **12 Dec** An example agentic job from the owner was added as a guide, in a request that was closed.
- **13 Dec** The fix that reports a blocked worker as failed was merged.
- **16 Dec** The plugin description's claim that it asks first was corrected to match self-start up to 5 dollars. The README followed on 18 December.
- **16 Dec** `run_oneshot.py` and `run_tool_worker.py` were fixed, with a test seen failing first.
- **17 Dec** A planted-row check paragraph was added without a version bump.
- **17 Dec** 2.3.4 was released with the merged skill fixes.
- **17 Dec** The `bare-agents` clause was cut from the `agent-run-forensics` description to get it under 600 characters.
- **17 Dec** A personal launcher sentence (`run_oneshot.py` with 30 packets) was removed from the `cli-ops` page.
- **17 Dec** Card OA-13 added 2 lines to "Rules for every wave".
- **17 Dec** A pass now checks each synthesis claim against the finder row it cites before the verdict is trusted.
- **20 Dec** Doers use git worktrees of one clone instead of a full clone each.
- **22 Dec** Some skill and reference text was cut; the lines do not say which.
- **22 Dec** A workflow check file may hold only one bare check function.
- **22 Dec** A timed-out check has its process tree stopped and is recorded as failed.
- **22 Dec** A tool worker refuses a linked `.claude` folder.
- **22 Dec** A chain carries on after a bridge failure, counting the dropped pick.
- **22 Dec** Bridge batch request headers end with a per-run token.
- **22 Dec** Only Claude Code's own refusal messages count as refusals.
- **23 Dec** Task cards and a launcher refusal for briefs were drafted, then dropped with the lane work.
- **23 Dec** The live agent lane was called built with only scripts standing in for agents. (overtaken, undated: dropped after the owner disliked the rule-heavy build, though the idea was never withdrawn)
- **23 Dec** Workers are told which lines of an unconfirmed brief are guesses.
- **23 Dec** A chain edit's before text must match whole lines.
- **23 Dec** A witness approves only on an exact whole last line.
- **23 Dec** A chain tier's jobs value must be a whole number.
- **23 Dec** Build-review and read-write two-call pairs were added for small jobs.
- **23 Dec** A context job key gives every stage the Prefetch packet.
- **24 Dec** Only one one-shot run may use an answers folder at a time.
- **24 Dec** A challenger's quote needs a whole line or at least 8 characters.
- **24 Dec** The synthesis check flags paths differing only by case.
- **24 Dec** The description was reworded so the skill loads on budgets, swarms or agent counts.
- **24 Dec** Tests moved out of the skill, from 183 files to 12.
- **24 Dec** 2.8.3 was delivered, then 2.8.4 to pair with Prefetch 1.13.0.
- **25 Dec** With 2.8.5, applying a checked patch needs no asking when it was requested, passes and can be undone. This replaced approval before applying `selected.patch`.
- **25 Dec** A wrong check or clash is settled from the user's earlier words; the owner is asked only if there are none. Redrafting still needs spend approval.
- **25 Dec** A skipped chain edit may be placed by hand only when it has plainly moved. Before, the run stopped and left it to the owner.
- **25 Dec** Old budget figures are used until newer ones exist.
- **25 Dec** Spending, sending and publishing still need approval.
- **27 Dec** Skilled workers stopped inheriting the rules folders above them. An undated line puts this in 2.8.6, checked with real workers.
- **27 Dec** 2.8.7 was delivered. Both launchers detect a model swap, marking `ok: false` with a `model_swap` list, and no flag accepts a swapped run automatically.
- **28 Dec** A `--login` check was unreleased, and `workflow.py` and `run_chain.py` had none.
- **30 Dec** Workers keep early child processes in their job, receive the user's deny rules and name a billed API key.
- **30 Dec** The guides require an accepted `needs_context` receipt and a built packet before a fresh reader is sent.
- **30 Dec** 2.8.11 documented earlier versions, failed experiments and the cost of worker discovery.
- **30 Dec** 2.8.12 corrected the retry, cost and timeout guidance and kept the 900-second default.
- **31 Dec** The plan and launch warn when a prompt file, brief or wider packet is among the packets.
- **31 Dec** Fourteen working instructions dropped by the 2.8.11 rewrite were restored.
- **31 Dec** The plugin was removed because Frontier Loadout replaced it.
- **1 Jan 2027** The Bare Agents repository was archived.
- **Undated** 1.0.1 uses exit codes 10, 11 and 12 and can resume after a limit stop.
- **Undated** After a fix, an over-budget probe stops with exit 12 and no worker starts.
- **Undated** A launcher kept in a scratch folder carries the guards to every worker.
- **Undated** A setup script installs Bare Agents, Prefetch and the main skills plugin, and notes in memory when a repository is missing.
- **Undated** The 34 typed-only skills and Bare Agents start from their description and ask before running unless named. (overtaken 5 Dec: Bare Agents' asking removed)
- **Undated** The skill asks before launching a wave because it spends the user's usage. (overtaken 5 Dec: self-start up to 5 dollars)
- **Undated** A page line let bare agents start only on the user's typed command. (overtaken 5 Dec: same change)
- **Undated** Close-out work goes to bare agents only on the user's typed command.
- **Undated** A headless run proceeds only when its task names the skill.
- **Undated** The owner accepted Fable's review wave using Bare Agents with Sonnet readers on a second login. This was for that job.
- **Undated** The prose now says bare agent, reader or agent instead of "worker".
- **Undated** The cloud-chat wrapper was removed from `SKILL.md` as no longer needed.
- **Undated** 1.2.0, the wide-waves build, was still running at the end of its record.
- **Undated** 1.3.0 added tool-less one-shot agents and wide-wave controls.
- **Undated** 2.0.0 put one launcher core in `bare.py`, which holds the secret-keeping environment filter in one place.
- **Undated** 2.0.0 moved the prompt to stdin after long or dash-starting tasks failed. The pull request 45 cut fixed the 32,000-character Windows prompt limit and the calibrate fault.
- **Undated** The rebuild added the `run_chain.py` chain with a reference page and made Prefetch step 1, always run first to build each agent's packet.
- **Undated** Six fixes were committed but not pushed on a branch.
- **Undated** 2.3.1 marks an all-refused doer as failed with exit 10, stops skilled doers loading the parent memory file, and stops nested folders with exit 5. Its two launcher fixes never got their first re-check.
- **Undated** 2.5.2 limits concurrent skill discovery to four folders and stops child processes on exit.
- **Undated** 2.6.0 added brief and check drafting, and a gated recipe that climbs a model ladder only on a failed check.
- **Undated** A stopped run can be resumed, and a chain with no edits stops before paying reviewers.
- **Undated** Every claude start is stopped as a whole process tree on timeout or Ctrl+C. An `entry()` wrapper makes Ctrl+C exit 130 with empty stderr.
- **Undated** `--stop-with-parent` stops runners when their shell goes away.
- **Undated** The launcher shows a progress pulse, every 120 s by default.
- **Undated** `--contract` forces each one-shot answer into one checked JSON shape.
- **Undated** A bare agent gets a short system prompt and none of the user's settings or MCP servers.
- **Undated** Tools are granted by name so permission checks stay on; launchers never skip those checks.
- **Undated** The launcher passes the user's PreToolUse hooks, including guards, to every agent.
- **Undated** Fan-out goes through the launchers, not the Agent tool, whose subagents carry full context.
- **Undated** Doers need a per-agent budget, and over 10 packets need a confirm count.
- **Undated** Both launchers take a login and a required budget and print a plan line.
- **Undated** Launches need one `run_id` on probe and result rows, as the old `run_oneshot.py` wrote none.
- **Undated** `run_chain.py` runs a review in four tiers of one-shot agents with script checks between tiers. One line says it had not been run against real models.
- **Undated** The chain adds up every tier's agents times budget and starts nothing (exit 3) above `--cap-usd`, default 5 dollars.
- **Undated** `workflow.py` has seven recipes, free planning, spend caps and resume, and never applies its patch.
- **Undated** A screen in `workflow.py` catches AI-drafted checks that can never fail.
- **Undated** Workflow accounting keeps reported charges, reserves uncertain amounts and stops on inconsistent receipts.
- **Undated** The guides separate free plans from commands that start paid workers.
- **Undated** `calibrate.py` measures the machine, gives safe agent widths, covers Linux and says when it cannot measure.
- **Undated** The tool worker can change width or pause a running wave without stopping running agents.
- **Undated** A wave runner starts reader or doer agents on the main login from a second login.
- **Undated** A job ledger caps total spend across launches, but its proofs ran on unmerged work.
- **Undated** A Purse spend gate in `bare.py` exists for paid launches, proven only on uncommitted changes.
- **Undated** Launcher fixes and offline tests for hooks and environment were written.
- **Undated** The worklist fixes were rebased, tested and merged as pull request 20.
- **Undated** An index of a whole job run by bare agents produced `WORKLIST.md` for 1.29 dollars.
- **Undated** A delivery of either plugin into the private plugin repository leaves out 5 source files.
- **Undated** The rule that bare agents get no tools was replaced for one piece of edit work, not shown as general.
- **Undated** The owner stopped a `/deep-research` run that had started 44 in-session Opus agents.
- **Undated** `swarm.py` and the `typical-workflow`, `shard-review` and `scoped-lanes` routes were replaced by the Bare Agents launchers, the routes with `--jobs 4`. (overtaken: Frontier Loadout is named as the later replacement)
- **Undated** Trigger words were restored to the description. One line says the turn limit came back too; another says there is no max-turns.
- **Undated** 99 lines of operating guidance removed by a tidy were restored.

## Hooks in general

- **25 Oct** Shared guards and rules were carved into a shared core submodule so projects would not copy them.
- **25 Oct** The owner asked for a lane-consent guard (G13). (overtaken 6 Nov: removed by C-185)
- **8 Nov** Context-save hooks were added. (overtaken 10 Nov: ordered deleted; the context save is parked and no lane wires it)
- **11 Nov** The 400K and 650K compaction windows that came with the older handover rule were refused.
- **26 Nov** The `hooks-integration` item was last seen. It documented three sample hooks and was dropped.
- **26 Nov** `block-no-verify-hook` was last seen. Its folder was dropped on 27 November, the day after being judged KEEP. It was merged into `git-guardrails`, which went later, leaving no hook blocking `--no-verify`.
- **27 Nov** A rule told chats to stop when a hook blocks a push, give the user the command and not work around the hook. (overtaken 27 Nov: removed the same day)
- **30 Nov** Guard hardening and GitHub hooks were parked to keep that job on parity.
- **30 Nov** A report listed where each hook is registered and which settings differ.
- **1 Dec** Every hook got an on/off switch, drafted on 30 November and tested on 1 December. ADR-0018 keeps states in `switches.json` beside the hooks, because Claude Code has no per-hook switch.
- **4 Dec** `setup-doctor` flags a hook pointing at a missing script.
- **5 Dec** "Hooks in, guards out" landed in the private setup repository. Every live PC hook got source, tests and an installer there.
- **5 Dec** Ten hooks were live on four logins, each with tests, installer and off switch.
- **5 Dec** The owner chose page-only or report-only versions of several skills, without their old scripts and hooks. `agent-run-forensics` came back as method only.
- **8 Dec** Hook commands must work on Windows and Linux from the same files with python3.
- **8 Dec** Copying hooks and settings into each login was dropped, because one login got them with nothing copied. A script now loads the main settings.
- **8 Dec** The owner removed six hooks as bloat or replaced (pull request 46): pre-compact, stop-check, clock, fire-note, job-owner and motion-notice. Seven were kept. Logins still registering a removed hook keep running it.
- **8 Dec** Note-only hooks still need the owner's yes.
- **8 Dec** An uncommitted change in the private setup repository deleted 21 hooks, edited 12 and added 22 new files.
- **11 Dec** Eight tested hook fixes, including prefetch-nudge and bus-gate, were marked not installed, and the approval words were left alone.
- **11 Dec** The retired compact, freeze and owner-next hook sources and `apply-settings.py` were deleted.
- **11 Dec** The line in `hook-ops` saying early blocks stop debugging and loops was removed.
- **17 Dec** The repeated-correction scan was built as an optional step, not wired to any hook or schedule.
- **17 Dec** `probe_guard.py` proves a guard: it reports BLOCKS only when the must-trip input is blocked and the must-pass input allowed.
- **17 Dec** The `setup-doctor` check may only propose a hook, with an observation window and a written undo. It installs nothing itself.
- **17 Dec** That check reads user, project, local and enabled-plugin settings, reports how many hook paths it judged and left unjudged, and never says all clear on unchecked items.
- **17 Dec** Rule staleness, the ECC installer, a `--pretool` mode and a third path root were not adopted.
- **23 Dec** Five advisory note hooks were removed because they almost never told a chat something it could not know.
- **23 Dec** Memory gained wording on what hooks and skills are each for.
- **23 Dec** Removing a library line left the protected-document hook line unchanged.
- **24 Dec** Skills are handed down from the plan stage instead of a hook repeating the list each turn.
- **24 Dec** One installer, `install.py`, replaced 13 near-copies. An earlier pull request proposing this had closed unmerged.
- **24 Dec** Seven retired hooks left the repository, none registered on a login.
- **24 Dec** The settings template lists 64 entries after two retired hooks were removed.
- **24 Dec** The PC setup script still cannot copy a hook without a yes.
- **25 Dec** The installer keeps one last copy of each changed file instead of dated copies.
- **27 Dec** The GitHub rules writer, `github-rules`, returned after being wrongly deleted as unused. It is run by hand and registers no hook.
- **28 Dec** A memory and hooks plan was parked in an unmerged pull request.
- **28 Dec** A setup check, a memory guard and fewer false questions were partly built and not merged.
- **1 Jan 2027** Six small hooks were installed on all 4 logins on the owner's go, and each login was tried in a real chat. The lines name `lost_work.py`, `kb_guard.py`, `windows_slips.py`, `clock.py`, `after_compact.py` and `skill_log.py`.
- **1 Jan 2027** Read-only commands such as git status, git log and ls start none of the hooks.
- **1 Jan 2027** The bus hooks, flag-watch, nudge, plan-skills, key-lanes, half of repo-guard, parts of work-notes and the PowerShell start-up hook were retired to history, with no reason given.
- **Undated** The guards that check tool calls were listed as repo guard, bus gate, key lanes, windows-slips and a cloud guard. (overtaken 1 Jan 2027: several retired)
- **Undated** The hooks were made to run on Windows and Linux.
- **Undated** Eight shared hooks with off switches were live on four logins, following one pattern: check, remove, backup and off switch.
- **Undated** Four hooks were built with a tested installer pattern without touching real logins.
- **Undated** An inventory lists installed hooks and scripts to read before building.
- **Undated** All hook tests were merged into one suite of 697 cases. `conftest.py` stopped full pytest runs erroring on 14 standalone hook test files.
- **Undated** Five new guard test cases were staged but not shown merged.
- **Undated** A single hook-registration module was built and tested but not wired in.
- **Undated** All five plugins load from a private plugin repository with no hook failures in new chats.
- **Undated** Four advisory checks were merged into one pre-tool process, `advisory.py`, with independent switches, cutting starts from 20 to 8.
- **Undated** The web reminder got a fallback, repeated clock and flag messages were cut, and the Prefetch note kept the two commands.
- **Undated** A slow PowerShell hook was ported to Python and passed the same 18 tests.
- **Undated** Hook fixes covered the archive guard, bus gate, notes, key lanes, clock, memory read, agents cap and cloud start-up.
- **Undated** `hook-ops` designs, tests and adopts hooks with a switch and stop condition, proved on planted and real commands. It adopted an exit-code contract and a guard probe.
- **Undated** The main skills plugin gained `hook-ops`, `cleanup-ops` and `job-close-out`, plus a `BRIEFS.md` page for launched agents. Old memory procedure lines moved onto skill pages.
- **Undated** Lines the owner struck were removed from skill pages, including hook lines in retro and `hook-ops`.
- **Undated** A merge took out the rule requiring a fresh reviewer and live trials before a hook change.
- **Undated** The owner struck the warn-over-block line from memory. Do not treat it as a standing rule without asking.
- **Undated** A personal-data block hook was held back under the owner's ruling against added guards.
- **Undated** The owner rejected an ask-hook proposed after a login blew its budget.
- **Undated** The owner refused a new-script reminder hook because it could block debugging and loop. (a non-blocking note was built 11 Dec; see prefetch-nudge)
- **Undated** The mandatory script-library reminder and its obsolete memory question were removed.
- **Undated** A start-gate hook was retired (D34) after the owner asked for start-process rules to go during development, though the owner once spoke of turning it back on.
- **Undated** Boot and health-check hooks were dropped, cutting 11 hooks to 3.
- **Undated** One account removed the auto-loading hooks. The owner said the skill-loading and plugin-loading hooks were being taken out.
- **Undated** The pre-tool guard has been unwired since C-080, so its checks are conduct only.
- **Undated** A deny-list command guard that let all 27 reserved commands through was changed to an allow list.
- **Undated** The owner's seven guard picks were built and tested, narrowing a write gate that had asked on the whole code folder.
- **Undated** Five ladder hooks guard key files, gate rule edits and git discards, and name tools and handovers.
- **Undated** A hold hook fires on a hold word in the owner's first six words, with exclusions.
- **Undated** A PostToolUse bulletin hook shows posted notes to each agent at its next tool call, since SendMessage strands results.
- **Undated** A stray Bash launching fault was closed with a facts note and a hook.
- **Undated** Five new Windows shell warnings fired on one login and let the commands run.
- **Undated** Console review hooks: the SessionStart hook and Stop handover were built, PostToolUse is partial, PreToolUse is only a spec, and nothing was installed.
- **Undated** The stop-point hook's output trace was still not run.
- **Undated** A payer-switch message hook was dropped on an untested belief that photos would be lost.
- **Undated** The "earlier go still stands" line was removed from `newest_handover` on the owner's pick.
- **Undated** A packaging decision excluded bundled hooks from the plugins; script-level runtime hooks run by a separate path.
- **Undated** The audit edition shipped with no prompt hook, startup hook or worker launcher.
- **Undated** A private repository dropped its start files and hooks in pull request 23.
- **Undated** `another plugin` no longer keeps the old studio's hooks; git history holds them.
- **Undated** `agent-memory` was dropped because its extractor and hooks never shipped.
- **Undated** `secrets-management` was dropped for weak practice and a hook that never blocks.

## Outside hook packs turned down (all undated)

- **Undated** claude-damn: its variants and hooks overlap what the owner has.
- **Undated** devrunway: installs many commands and hooks user-wide by default.
- **Undated** softspark ai-toolkit: its constitution and hooks come with an overlapping toolkit.
- **Undated** claude-workflow-v2: a generic agents and hooks starter that overlaps.
- **Undated** claude-code-superkit: a big kit with 42 hooks.
- **Undated** cto-toolkit: too broad and invasive, with hooks on several events.
- **Undated** aurakit: a hype-heavy all-in-one with 10 hooks.
- **Undated** peepshow: a duplicate tool that adds a hook.
- **Undated** Self-hosted github-mcp: its SessionStart hook sends an install ping.
- **Undated** gh-dash: a hook after every PR creation, terminal merging and no licence noted.
- **Undated** promptarc: runs an unpinned package every session and shares sessions to a cloud.
- **Undated** zforge: hooks inject and rewrite a memory profile every session.
- **Undated** dailybot: reports work without waiting for permission.
- **Undated** worktale: its SessionEnd hook parses the transcript and sends usage to its own service.
- **Undated** clover: hooks send plan text to an outside server and fail open silently.
- **Undated** Hardstop: same job as ccguard, keeping at most one guard.
- **Undated** AgentOps: heavy, with 44 hooks.
- **Undated** AgentKeeper (clawkeeper): scanning hooks overlap ccguard and Agent Guard.
- **Undated** mcp-yoshi: the MCP traffic inspection hook is experimental.
- **Undated** pownie: hooks auto-extract credentials.
- **Undated** aport: an agent-guardrails service, not an enforcing hook, and overkill.
- **Undated** cchooks: hookify covers custom rules without code.
- **Undated** Third-party cc-boost: rewrites commands, auto-updates dependencies and has no licence.
- **Undated** the-safety-net: auto-commits with `--no-verify` after every edit.
- **Undated** writ: very heavy setup for rule injection.
- **Undated** blue-collar-governance: can auto-approve permission requests.
- **Undated** llm-dark-patterns: regex Stop hooks add overhead; one or two worth mining.
- **Undated** claude-alert: auto-approving inside a notification tool is unsafe.
- **Undated** claude-code-templates: a huge mixed pack, to be mined for individual hooks only.
- **Undated** memstack: dropped; its secret-read-guard idea is worth mining.
- **Undated** A showcase repository: reference only; its skill auto-activation idea is worth mining.
- **Undated** claude-mods: dropped; its pre-install-scan and unicode-scan hooks are worth mining.
- **Undated** cc-thingz: dropped; its hook-policy document is worth mining.
- **Undated** promptup: rewriting every prompt adds tokens and drift.
- **Undated** cc-suite: multi-CLI only, with a long Stop gate.
- **Undated** pith: rewriting tool output is risky, and it is unmaintained.
- **Undated** A development kit: overlaps; its review-on-stop idea is worth mining.
- **Undated** pro-workflow: too invasive and unlicensed.
- **Undated** hipocampus: runs unpinned npx in its hooks.
- **Undated** session-normalizer: auto-deletes session files on every start.
- **Undated** project-pilot: no licence, many hooks and duplicate functions.
- **Undated** token-optimizer: its licence and very heavy hook surface.
- **Undated** claude-performance: telemetry ping and auto-edits to the global CLAUDE.md.
- **Undated** context-bench: silently injects guessed context.
- **Undated** velixar: cloud memory that costs tokens every turn.
- **Undated** claudetokensap: very invasive hook stack with uncertain gains.
- **Undated** contextstellar: noise on every tool call and no licence.
- **Undated** windows-screenshot-paste: Windows-only, hooks Ctrl+V globally and duplicates another tool.
- **Undated** codeledger: an equivalent needs no hooks.
- **Undated** supertool: its command-redirecting hook fights the built-in tools for little saving.
- **Undated** A beginner guide with gamification hooks: hooks on every tool call were not worth it.
- **Undated** claude-eta: a novelty with nine hooks on every turn.
- **Undated** alfred: a Stop hook that pushes telemetry, and no licence.
- **Undated** thank-you-claude: its SessionStart hook spends quota automatically.
- **Undated** frontend-craft: dropped, noted as shipping hooks.
- **Undated** aiocean: piped shell installs in docs and hooks.
- **Undated** Get Design Done: many hooks and SessionStart injection.
- **Undated** The Angular plugin: dropped, noted as shipping a hook.
- **Undated** Softlight: auto-approves permissions and spawns Claude with permissions skipped.
- **Undated** Fusengine: piped shell installs, hooks and a permission bypass mention.
- **Undated** dx-aem-flow: permission bypass mentions and hooks.
- **Undated** claude-project-context-manager: heavy-handed, with hooks on every write.
- **Undated** hit-em-with-the-docs: very heavy, with many hooks.
- **Undated** chub: a duplicate with a riskier auto-update hook.
- **Undated** ix-memory: heavy dependency, and hooks intercept every search, command and prompt.
- **Undated** snipara: an auto-provisioning network call at start, and sprawl.
- **Undated** humwork: paid, with intrusive hooks.
- **Undated** halyard: uploads every transcript to a third party.
- **Undated** The outside fact-force page (fact-gate hook): per-edit denials clash with the owner's per-call cost rule.

## Hook: session-start

- **22 Nov** A shared SessionStart hook emits a private unread handover pointer on startup or resume. Codex wrote a shared coordination plugin that day with skills, a start hook and scripts.
- **25 Nov** One private repository's hook was edited to drop routes to the deleted `improve-a-process` and another skills.
- **29 Nov** A hook reran the setup from the private setup repository and printed a SETUP CHECK, GO or STOP, to open the first reply as advice only. The private skills repository gained a read-only checker run the same way. (overtaken 1 Dec: turned off)
- **1 Dec** Repository start hooks were turned off "for now" in three private repositories (pull requests 3, 27 and 28). They reset project settings in parity tests, overwrote user files and added output to every session. The script was kept in the skills repository.
- **1 Dec** Session-start says so when a guard is off. (overtaken 23 Dec: no longer asks for a report)
- **3 Dec** ADR-0028: it only names the pick-up note, any guard that is off and one repository line. This replaced re-feeding up to 6,000 characters of note, which restarted chats on paraphrase.
- **3 Dec** The private setup repository gained a start hook that only prints the setup and installs nothing.
- **4 Dec** It names the nearest pick-up note in the login's work folder. (overtaken 4 Dec: pull request 21 stopped naming any note, because project memory loads by itself)
- **7 Dec** `session-start.ps1` and `quick-tests.json` were brought up to the newer installed copies.
- **8 Dec** Session start no longer writes `settings.json`, so hooks are registered by hand.
- **11 Dec** It names the command-line tools at every start.
- **23 Dec** It stopped asking Claude to report switched-off hooks, because every new chat repeated it.
- **1 Jan 2027** The PowerShell start-up hook was retired to history.
- **Undated** `session-start.ps1` prints the branch and uncommitted files to save first look-around calls. It reports switched-off hooks and repository state, and restores direction after compaction. (overtaken 23 Dec and 1 Jan 2027)
- **Undated** The startup banner points the user to the right setup check.
- **Undated** With hooks on, the project hook runs `start.sh`; in cloud, `session-start.sh` refreshes memory.
- **Undated** The cloud copy of `session-start.ps1` was retired because nothing called it.
- **Undated** The pointer hook for cloud memory without the private setup repository was replaced by the claude.ai Instructions box.
- **Undated** Early session, compact and stop hooks were written with no test or switch-on shown.

## Hooks: git-guard, scratch-guard and `guard-lib.ps1`

- **Nov** There was a plan to harden both guards. (overtaken 5 Dec: deleted)
- **1 Dec** A failing guard blocks the tool call instead of letting it through. (overtaken 2 Dec: an error asks)
- **2 Dec** After review, an error inside a guard asks, more writers ask, and the setup check reports an unquoted hook path. (overtaken 3 Dec: guards that asked now block)
- **3 Dec** Guards that asked now block and tell Claude the allowed route. An undated line says ADR-0030 made them block silently and left the cloud guard unchanged.
- **3 Dec** The owner switched the guards off and removed the hooks, after fixes and 115 attack cases had been built and before GitHub rulesets were set up.
- **3 Dec** Proposed record 0032 drops the scratch rule, one-folder-per-repository and the two PC guards.
- **5 Dec** The guards were deleted on the owner's word with their tests, in favour of GitHub rulesets and a push hook that names skills. Local deny rules catch only `--force` and `-f`.
- **5 Dec** Only the live shared copies and switches were removed at first, leaving copies in the private setup repository; the three scripts were later deleted.
- **5 Dec** Standing: the guards must not return through a fresh setup, be rewired or be offered back.
- **5 Dec** `guard-lib.ps1` stays for other hooks' on/off switch.
- **13 Dec** The command reader in `guard-lib.ps1` was removed because nothing had called it since the guards went. Only the switch used by `session-start.ps1` remains.
- **Undated** A one-line crash fix for each guard was packaged but not live. (overtaken 5 Dec: deleted)
- **Undated** `git-guardrails-claude-code` was dropped from the packaged skills because git-guard did the job. (overtaken 5 Dec: git-guard itself deleted)

## Hook: cloud-guard

- **5 Dec** Built because PC hooks do not run in cloud chats, where review-before-action rested on memory.
- **8 Dec** It had been listed for removal by mistake and stays because it is live.
- **Undated** It asks before default-branch pushes or merges, force pushes and recursive deletes outside scratch. Another line describes these as the four actions that cannot be undone.

## Hooks: repo-guard and `kb_guard.py` (the archive guard)

- **12 Dec** repo-guard asks, never denies, before a GitHub repository is made, deleted or forked, or a delete goes to the API, even if the command is only quoted. In a headless run, asking means refusal.
- **12 Dec** It is a hook because ASK rules reach a normal chat but not a bare agent.
- **18 Dec** A guard for the protected local knowledge base was added as a second part of `repo-guard.py`, not a new file. It asks before any call deletes, moves or renames anything there; adds and edits pass.
- **1 Jan 2027** `kb_guard.py` asks before the knowledge base loses or moves anything. Half of repo-guard was retired.
- **Undated** repo-guard was written and tested but not installed. (overtaken: later installed)
- **Undated** Once installed, it stopped a chat whose note only quoted a repo-create command.
- **Undated** `GH` slipped past it live; after filtering all 4 spellings its tests passed 90 of 90.
- **Undated** Bare agents inherit the archive guard through their launcher and are refused because they cannot ask. It works only while hooks are on.
- **Undated** The owner has a switch that turns the archive guard off while the GitHub part stays on.

## Hook: push hook (`gitsteps.py`, git-steps)

- **3 Dec** A live check was reported to show the hook filter catches chained git push.
- **5 Dec** When the owner asks to push, the hook names the push skills in order. It now acts on a push in place of scratch-guard.
- **7 Dec** One project's push hook runs a short quick test.
- **15 Dec** One quick-test entry runs six fast test files of a private project by name, tracked files only, in about 3 seconds.
- **15 Dec** It finds a quick test by folder name first, then by repository name from the remotes, so clones and worktrees get it.
- **15 Dec** The list's note says how names are found, the 15-second limit and the fallback.
- **1 Jan 2027** The main skills plugin's push hook was retired because GitHub now runs the tests.
- **Undated** `gitsteps.py` runs the git steps in order so nothing depends on Claude remembering them.
- **Undated** The prepush hook runs before every git command and finds real pushes.
- **Undated** The send script runs tests, password scan, push, draft pull request and check watch, and also checks Claude's own pushes.
- **Undated** The hook keeps only the key scan and force-push ask, with a timer set before the limit that would let a push through silently.
- **Undated** A 6.5-second quick test was added after the hook stopped tests on every push that morning.
- **Undated** The send reminder was shortened and made conditional on authority for both the push and the draft pull request.
- **Undated** The new push chain passed its tests but was not tried in a live session.

## Hook: `route.py` (skill router, words hook)

- **30 Nov** Version 1.4.2 starts skills from matched words through `routes.txt` and `route.py`, with no reason shown.
- **3 Dec** A hook reads each message and offers at most two skills when the words fit, without blocking, because only 16 skills stay listed.
- **4 Dec** Skill starting moved from the list into the hook and the list was cut. It costs about 60 tokens, has an off switch and raised skill loads from 12% to 28%.
- **4 Dec** It starts Prefetch on finding copies, folder contents, report code, a live directory and confirming a finding.
- **5 Dec** ADR-0008 ruled that every skill starts by itself and no hook picks skills. The router was unhooked by the owner's card, then deleted from the repository. (overtaken 7 Dec: ADR-0010)
- **7 Dec** After the owner's yes, the router returned under ADR-0010, naming up to two skills per message, never typed-only ones, `merge` or `flywheel`. It runs after the git-steps and lane prompt hooks.
- **7 Dec** A check of the memory branch noted the router and its test as off main at that time.
- **8 Dec** The owner approved restoring the router after unprompted skill loads fell, and a new word router was merged.
- **12 Dec** ADR-0012 kept the naming hook. It still never offers `merge` or `flywheel`, although chats may now start them.
- **17 Dec** The chrome-pool pattern requires logins, accounts or chats next to "tab", in either order, and accepts "chrome devtools" with a space or hyphen. Test cases cover what must and must not start it.
- **17 Dec** Route lines were removed for wizard (skill retired), code-to-prd, team-communication-protocols, mutation-testing, agentic-actions-auditor, security-model, human-gate, llm-wiki and semgrep.
- **17 Dec** Patterns moved: claude-handoff to session-handoff; `improve-codebase-architecture` (3) to `codebase-design`; `variant-analysis` to `debugging`; `software-factory` (2) to `loop-ops`; sharp-edges (6) to security-audit.
- **17 Dec** In pull request 116, later closed, `secret-serialization` patterns moved to `security-audit` and two start cases were added for it.
- **17 Dec** Three cases were added for the harsh-review trigger, which had no route; all start `review-pr`.
- **17 Dec** Stocktake requests now reach `skill-retro`, with 2 test cases.
- **17 Dec** The router follows a folded skill to its target and never lets a dead name take an offer slot. Names are resolved across the whole candidate list before it is cut to 2.
- **17 Dec** A folded skill names its target in a one-line `FOLDED-INTO` file; a plain retire has none.
- **17 Dec** That rule lives in `route.py`. `guess.py` stays standard-library only and takes it as a parameter.
- **17 Dec** CI gained a step for the folded-name tests, which the suite runner would not have found.
- **24 Dec** The plugin's skill-suggestion hook, skill-words, was switched off on the PC.
- **Undated** `skill_router.py` was written after two rounds of description rewrites failed to make skills fire.
- **Undated** A candidate router that reads the named brief passed 18 of 18 checks and awaited the owner's yes. Another line says a tested candidate was shelved.
- **Undated** The router drops excluded clauses before suggesting, and stays advisory with its existing switch.
- **Undated** It resolves both historical plugin names before counting suggestions.
- **Undated** When the router was unhooked, a check was added that fails on a dollar sign before a digit.

## Hook: `lanes.py` (skill lanes)

- **7 Dec** Skill-lane hooks ship switched off in five parts, with no risk gate. They name the right skill at the right moment.
- **7 Dec** The word-matching risk gate was cut after its first run and review: it allowed a destructive command and blocked a harmless one.
- **13 Dec** Lane hooks were built as a production set after lab trials and ship off (ADR-0009). The owner chose to keep them off, and only the owner may turn them on.
- **Undated** The main skills plugin wired `lanes.py` to events including start, prompt, skill, failed test and stop.
- **Undated** Putting the hooks in each login's settings file was rejected in favour of the plugin and one switch.
- **Undated** 272 tests passed before the work was committed, pushed or re-measured. (overtaken: later merged, off by default)
- **Undated** A lab tests how skills and hooks steer chats, with no paid run after the December edits.
- **Undated** Four opt-in close-out hooks passed fake tests, were left off and were never seen firing live.
- **Undated** The old lane triggers were unregistered, and a switch alone cannot restore them.

## Hook: key-lanes

- **11 Dec** Built so that a key that stops working stops its lane, with no timers.
- **11 Dec** Only a refused saved key reported by `connect.py` writes a note and stops the lane. A lone 401, 403 or similar only tells the chat to run the check and carry on. This replaced writing a note on any sign.
- **11 Dec** It can be switched off, and a fault or missing file in it blocks nothing.
- **12 Dec** Merged and installed on 4 logins with 170 tests passing. Earlier notes of 125 checks and waiting for a yes are overtaken.
- **1 Jan 2027** Retired to history.
- **Undated** It refuses calls only in the failed key's lane and tells the chat to ask the owner for the key and wait.
- **Undated** For key-lanes and work-notes, Python looks for the script before running it, so a missing script blocks no call.

## Hooks: bus-gate and bus-watch

- **11 Dec** The gate refuses a bus entry whose stamp is ahead of the clock (1 minute by one line) or ten or more minutes behind.
- **11 Dec** `watch_gate.py` was retired because `gate.py wait` replaced it.
- **12 Dec** The bus-watch hook was retired on the owner's word because `bus-gate.py wait` does its job.
- **12 Dec** The gate snapshots before a shell command naming a bus file and reports wrong new stamps after. Stale stamps are found by count.
- **13 Dec** It holds a bus to one hand-back round.
- **14 Dec** `closing` and `closed` were added to the resting states.
- **15 Dec** The wait has no time limit by default, retries failed looks and exits 5 with the reason if it cannot continue.
- **1 Jan 2027** The bus hooks were retired to history.
- **Undated** It hands a chat what is new on a bus at the end of its round, with no model call.
- **Undated** It was installed on all 3 logins and caught a wrong time live.
- **Undated** In `gate.py`, `named()` follows each cd, after the check missed files named after one.
- **Undated** One unfiltered hook per shell was replaced by extra filters (pull request 82).

## Hook: bus-heartbeat

- **12 Dec** An idle chat is sent back once to wait, and a side quiet for 30 minutes is named. It has its own off switch and fails silently with exit 0.
- **13 Dec** Headless runs are never sent to wait, because nobody could wake them.
- **1 Jan 2027** Retired with the bus hooks.
- **Undated** It leaves a chat alone once its work is finished.
- **Undated** It passed 61 checks, and one Stop call took 0.12 s.
- **Undated** Pull requests 88, 75 and 71 merged cleanly in scratch, but merges and installs were waiting. (overtaken: clock and heartbeat were later seen working on three logins)

## Hook: clock (pc-clock, `clock.py`)

- **8 Dec** An earlier clock hook that spoke every 5 minutes and checked nothing was removed on the owner's word. (overtaken 12 Dec: a new one built)
- **12 Dec** A hook gives the PC date and time with each prompt and notes a wrong stamp without blocking. It has an off switch.
- **1 Jan 2027** `clock.py` is among the new small hooks and gives the time.
- **Undated** It was installed after guessed times ran two and a half hours fast.
- **Undated** An earlier version passed 80 checks, but review said not to merge it because it told chats to overwrite correct times.
- **Undated** It skips identical prompt clocks and keeps warnings for future or stale stamps.
- **Undated** It skips bus files, leaving those to the bus gate.
- **Undated** It now speaks at a chat's first prompt and then after 15 minutes.

## Hook: windows-slips

- **6 Dec** It sends back Python heredocs holding a backslash, because Git Bash halves them, and names files whose line endings alone changed. It passed 18 tests, caught a real slip and was live on four logins.
- **13 Dec** It notes Git Bash slash-path rewrites without blocking, with a false-alarm fix.
- **14 Dec** That note is given once a tool call, on any error too, using a marker file per call; old markers are cleared.
- **20 Dec** It names 4 tested shell slips with their fixes and stops nothing for them.
- **24 Dec** It skips its third git read when the first two agree.
- **1 Jan 2027** `windows_slips.py` catches two slips that do silent damage.
- **Undated** It starts only for commands that mention python.
- **Undated** Wrong-login fixes for windows-slips and flag-watch passed 7 of 7 and 6 of 6 but were not installed.

## Hook: agents-cap

- **12 Dec** A go word counts only in text the owner typed and not inside a path.
- **22 Dec** The README text showing a hook asking approval for a chain run over 5 dollars was removed.
- **Undated** It asks the owner when launcher caps total over 5 dollars, unless the owner's last typed message asked for the run. It never refuses. The reason was seven skills starting large runs themselves.
- **Undated** It passed 73 checks but was first held back without the owner's yes, because it asked instead of refusing. (overtaken: later installed at the owner's pick)
- **Undated** A fix (pull request 77) passed 107 tests but was not installed.

## Hook: bare-agents-note

- **5 Dec** Installed on the logins. It tells a chat once to have a plan and how to brief bare agents, and never blocks.
- **Undated** The related GitHub chain and close-out hooks are not shown built.

## Hook: prefetch-nudge

- **5 Dec** Installed on the logins at the owner's request. Once a turn, at the third file read by hand, it notes the commands that fetch the rest by script. It blocks nothing and passed 51 tests.
- **11 Dec** A new script gets one non-blocking note a turn to search the owner's script library first, with its own off switch.
- **23 Dec** The Prefetch half was switched off on the owner's word after being followed 0 times in 29.
- **24 Dec** The hook was retired. Its useful half became skill-nudge.
- **Undated** Three working files or searches in one turn trigger it; five calls alone do not.
- **Undated** The owner's half-the-tool-calls figure was not measured.

## Hook: skill-nudge

- **12 Dec** A note-only nudge fires when a skill's script is run unloaded or a busy turn loads no skill.
- **24 Dec** Narrowed to a note when a skill's script runs without the skill.
- **25 Dec** It replaced prefetch-nudge, noting once.
- **1 Jan 2027** "Nudge" is among the hooks retired to history.
- **Undated** The owner approved a note once per skill per chat. It never blocks and has an off switch. It was first in a pull request, not installed.

## Hook: plan-skills

- **24 Dec** Built to make real work start from a step list with skills, without blocking.
- **24 Dec** It speaks on a 4-step list without skills, on unloaded skills and on real work with no list. It stays silent on questions, quick fixes, short lists and agents.
- **24 Dec** Merging did not switch it on; installing needs the owner's yes. Its own installer was removed for the shared one.
- **1 Jan 2027** Retired to history.
- **Undated** A planner note hook went live on 3 logins and passed 7 cases each, with no shown gain.

## Hook: skill-log

- **1 Jan 2027** `skill_log.py` counts skill loads.
- **Undated** An earlier hook logged each skill load. A UserPromptExpansion hook logged typed slash commands and passed 63 fake-input checks.

## Hooks: act-notes, habit-notes, house-lines and line-notes

- **10 Dec** `act_notes.py` says the owner's own line when a chat does the act it is about. `house-lines.py` says one of the owner's rules when its act comes up. Both are note-only.
- **12 Dec** `habit_notes.py` states one working rule at the relevant call and stops nothing. All four were built from the owner's sorted lines.
- **Undated** House-lines holds 22 lines from old memory. Line-notes shows 24 rules, and was never given a yes or run live.
- **Undated** One line says there was no independent review or live trial; another says three were tested and reviewed but never installed.
- **Undated** All four were retired using the audit's numbers.

## Hooks: work-notes (repo-notes, place-notes, parity-notes), compact-backup and `lost_work.py`

- **16 Dec** repo-notes names uncommitted files, unpushed commits and stashes at risk before a destructive git or delete command.
- **16 Dec** place-notes fires on writes inside a live checkout or a scratch-like new file inside a repository.
- **16 Dec** parity-notes warns at start when a login's shared settings or memory differ from the main login's.
- **16 Dec** compact-backup, a PreCompact hook, copies the chat to a per-login backup folder and stops past 5 GB.
- **25 Dec** The repo note stays quiet on merged work and still never blocks.
- **28 Dec** The parity note compares 9 settings by JSON text and still never blocks.
- **1 Jan 2027** Parts of work-notes were retired to history.
- **1 Jan 2027** `lost_work.py` stops a git or delete command once when it would lose work held only locally, and lets a rerun through.
- **Undated** The four 16 December hooks and a GitHub rules script passed a live trial.

## Hook: memory-read

- **11 Dec** A SessionStart hook tells a chat, in the owner's wording, to read the whole global memory file at start and after compaction.
- **12 Dec** A PreToolUse gate refuses tool calls until the file has been fully read since the last compaction, letting subagents through. Installed on 4 logins.
- **23 Dec** The owner took the gate off every login. An undated line says it was ordered off after firing inside every bare worker.
- **24 Dec** The hook was retired.
- **Undated** A plan to let bare agents skip the gate was replaced.
- **Undated** `chrome_check.py` still sets its switch.

## Hooks: milestone and compact-buffer

- **6 Dec** Every 250,000 tokens a chat takes a short self-review and writes tagged lines to `LESSONS.md`. It replaced the compact buffer, which the owner had removed from all four logins, and its installer also takes the buffer off. It went live on four logins and fired live. (overtaken 8 Dec: switched off)
- **7 Dec** The compact-buffer work from an old branch was brought into the repository with its test.
- **8 Dec** The milestone hook was switched off.
- **13 Dec** It was taken out of settings on the owner's card.
- **31 Dec** It was removed because it ran a retired skill. An undated line calls it retired but still installable.
- **Undated** `compact-buffer.py` warned at about 300,000 tokens, after one chat read 62 million cached tokens.
- **Undated** `compact-buffer.py` and `session-start.ps1` were changed to say keep working, then asked for on every account.
- **Undated** A change sets the buffer stop point to 900,000 when auto-compact is off, with no pull request opened.

## Hooks: compact-reorient and other compaction hooks

- **2 Dec** compact-reorient counts compactions, offers a handover from the 20th and puts the skill map back. (overtaken 3 Dec: deleted)
- **2 Dec** The 100k warning hook (`compact-cost.ps1`) was built at the owner's request, then dropped under ADR-0026 because it would have fired every time and added delay. One date given is 3 December.
- **3 Dec** The handover hook was deleted under ADR-0032, never switched on.
- **3 Dec** The pre-compact hook no longer appends to the pick-up note.
- **4 Dec** Dropping the compaction hook and skill map was advised: never installed, map stale, and the words hook does the job.
- **8 Dec** The PreCompact and Stop hooks were removed; the milestone hook was named as pre-compact's replacement.
- **16 Dec** Auto-run and its save hooks, private-project-gate and pre-compact, are retired and were found on no login.
- **1 Jan 2027** `after_compact.py` carries on after a compaction.
- **Undated** The limit of 20 was put in `compact-limits.json`. The hook counts only at 19 and offers from 20.
- **Undated** compact-reorient passed 23 of 23 cases but was not installed or seen firing.
- **Undated** `register-compact-hooks.py` backs up settings before registering and passed 13 tests.
- **Undated** Three compaction hooks passed all 747 tests but were only staged, one running at 295 to 306 ms.
- **Undated** `autorun.py` pre-compact, post-compact and boot-note were built for the compaction save.

## Hooks: job-owner, fire-note and motion-notice

- **5 Dec** `design-motion`'s motion-notice hook passed 47 tests and was later reported live on four logins, with the pop-up and push unconfirmed and the skill change not committed. (overtaken 8 Dec: removed)
- **8 Dec** job-owner was removed on the owner's word. The fire-note job-owner was judged unnecessary with proper setup.
- **Undated** job-owner replaced a memory line about three chats doing one job. It warned another chat once and never blocked; in live tests its note showed on the first write only.
- **Undated** An earlier line says job-owner was built but not installed or tested live. A holder list was to replace the single "Held by" line.

## Hook: flag-watch

- **11 Dec** The sources of the installed hooks, including the new flag-watch, were brought into the private setup repository with proof tests.
- **1 Jan 2027** Retired to history.
- **Undated** At start it warned when a cached feature flag touching effort or model was on, changing nothing.

## Hook: never-open

- **11 Dec** Installed as a one-week trial to end 18 December, refusing on one login only. It refused a made-up `.env` there and stayed quiet elsewhere. This was a trial, not a standing rule.
- **Undated** `never-open.txt` lists places agents must not open, matched from the root only by the owner's choice.

## Hooks: outside-service_guard and prefix_guard

- **29 Oct** outside-service_guard denies page-changing actions in an outside work system unless a write window was opened on the owner's word.
- **Undated** Writes to that system and to a file-storage service are blocked in code, because written rules alone were not enough.
- **Undated** The write-window bind moved to PostToolUse after approval, removing a 15-minute pending gap, with 133 tests OK.
- **Undated** prefix_guard, a preflight hook for the file-storage service, refuses writes and unknown calls but is not an account permission.

## Hook: skill freeze

- **Undated** A hook refusing writes to skill folders was built and checked but held back because it blocks; it cannot catch shell writes. It was to wait for the size note to ship and the cards on 141 steps.
- **Undated** It went live and was removed about half an hour later. (sources deleted 11 Dec)

## Hook: consolidation reminder

- **11 Dec** The consolidation-due command names the newest installed Bare Agents `run_chain.py`.
- **28 Dec** The three-weekly consolidation and its reminder were removed on the owner's word, with script, tests and settings entry.
- **Undated** It had been installed on all four logins, first due 26 December. An old repository and a settings backup still hold it.

## Codex hooks

- **25 Oct** The Codex hook adapter and pairing index passed all 21 tests and were merged. A review zip recorded the pairing and passed apply and undo checks.
- **26 Oct** A note has Codex hooks enabled. (overtaken, undated: lifecycle hooks and agents disabled through settings and now kept off)
- **Undated** Decided on the owner's behalf: Codex hook code leaves core only through a named, gated pull request.
- **Undated** Decided on the owner's behalf: the Codex guard hook is retired from active design, the disabled file kept and hooks left off.
- **Undated** The cross-lane plumbing, including the hooks template and guards, travels in core's release.
- **Undated** The Codex notify callback should be left in place, not removed, wrapped or swapped for a Stop hook.

## Frontier Loadout

- **22 Dec** A start-to-finish operating guide was written but put into neither skill.
- **31 Dec** About 30 working instructions dropped by the 30 December rewrite were restored to both skills.
- **31 Dec** The skill wording was redefined from two readers, including one single rule for applying a result, but the pull request was closed.
- **31 Dec** Prefetch and Bare Agents were joined into one plugin of eight skills on 13 scripts, replacing both.
- **31 Dec** Giving a bare agent a skill was restored after the rebuild had lost it.
- **31 Dec** The private setup repository's memory, cloud setup and PC scripts were switched to Frontier Loadout.
- **1 Jan 2027** Frontier Loadout is one plugin from its own public repository. All 4 accounts had its marketplace and a second one linked.
- **1 Jan 2027** `hook.py` holds a project in memory on chat open and adds the code a message is about, never blocking.
- **1 Jan 2027** A helper started with each chat puts burst, find, ask, write and fix beside Bash, with paid ones capped at US$2 a chat.
- **Undated** Version 1.1.1 is on all 4 logins.
- **Undated** `swarm.py` on an OAuth token was replaced by the loadout on the login's own sign-in.
- **Undated** `typical-workflow`, `shard-review` and `scoped-lanes` were replaced by the loadout's `pipeline`.
- **Undated** Codex drafting through `draft.py` was replaced by `frontier-loadout:one-shot`.

## Where the lines disagree

- **Years:** some lines give no year; 2026 is assumed.
- **`batch-reads`:** installed nowhere, or off everywhere except the Boost project.
- **Claude Boost:** wiped and deleted, or purge still waiting.
- **Prefetch repository:** archived by 23 December, or on 1 January 2027.
- **Prefetch in every process:** dropped on 20 December, yet related memory lines were restored on 23 December.
- **Bare Agents versions:** 1.1.3 and 1.4.0 share 3 December; 1.1.5 and 2.2.0 share 5 December. They may come from different copies.
- **Refused doers:** the exit 10 fix is credited to both 2.2.2 and 2.3.1.
- **Bare Agents turn limit:** restored with the trigger words, or still missing.
- **Bare Agents starting:** typed command only, ask first, or self-start up to 5 dollars. Dated lines support the last.
- **Tests:** consolidated on 24 December, then "removed" on 27 December; the lines do not say whether all went.
- **Applying patches:** `workflow.py` never applies its patch, yet checked patches may be applied without asking. Who applies them is not spelled out.
- **PC guards:** switched off, removed or deleted on 3 or 5 December; an erroring guard blocks or asks, and a block is silent or names the allowed route.
- **Skill router:** ADR-0008 says no hook picks skills; ADR-0010 and ADR-0012 allow naming. Its return is dated both 7 and 8 December.
- **Milestone hook:** named as pre-compact's replacement on 8 December, the day it was switched off.
- **Motion-notice:** removed on 8 December, yet reported live on all four logins.
- **never-open:** installed on 11 December, built on 18 December, or left uninstalled.
- **Skill freeze:** never installed, or live for about half an hour.
- **Note hooks:** no independent review, or tested and reviewed.
- **plan-skills:** waiting for a yes, while a planner note hook was live on 3 logins. They may not be the same hook.
- **windows-slips:** sends back bad heredocs in some lines, "stops nothing" in others. The second seems to cover only the later notes.
- **Hook registration:** by hand, or by a script that loads the main settings; both are dated 8 December.
- **Number of logins:** three or four, depending on the line.
