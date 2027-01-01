# The evidence

What was measured, how, and where it stops. 50 findings from 251, joined from 1,731 results in the tests and real runs of October to December 2026. Good and bad stand side by side.

- **Strong** means many runs or a control, and it held. **Thin** means one or a few runs. **Disputed** means two results disagree.
- Each result was taken from its source with its own words beside it, and a script found those words in the file for all but one, which was dropped. A bare agent that had not written the findings then checked all 50. 14 said more than their sources, and were tightened or checked again.
- Many results come from the two plugins this one replaced. Where the loadout works differently today, the line says so.
- The rest are in the database: `python plugins/frontier-loadout/scripts/db.py "words"`.

## Look up the evidence for a part

From the checkout, search for a phrase from the job or look up the stored role, example and evidence for a named script or skill. The database opens the shipped records read-only. Search results may include older versions, so match a result to its revision, conditions and stated limits.

```powershell
python -B plugins/frontier-loadout/scripts/db.py "warm lane"
python -B plugins/frontier-loadout/scripts/db.py --script prefetch.py
python -B plugins/frontier-loadout/scripts/db.py --script tracers
```

The [current script map](../docs/ARCHITECTURE.md) has the live entry points and handoffs. The shipped catalogue covers all 17 scripts, including the helper and hooks. Earlier skill names can locate a current entry. A missing finding leaves an evidence gap that can be investigated through source readback or a reproduced observation. [Catalogue and handoff plan](../docs/plan/2027-01-01-front-door-and-evidence.md)

## Local script and handoff checks

### Quick checkout and packet commands

On Windows, at `52b2c6c`, each command ran six times on the same one-file Git fixture. The table excludes the first call and includes Python process launch. Every status returned a clean checkout and every packet contained the expected definition.

| Command | Median of five calls | Range |
| --- | ---: | ---: |
| `codex_local.py status PROJECT` | 0.092 s | 0.090–0.093 s |
| `codex_local.py payload PROJECT fees.py` | 0.135 s | 0.131–0.138 s |
| `pack.py PROJECT fees.py:1-1 --out PACKET` | 0.198 s | 0.184–0.204 s |

This fixture covers known source and checkout status. It uses no warm index, models or GitHub requests, and it measures no search quality.

A separate Windows fixture at `ee3d483` used 8,000 nested untracked files. With one warm-up and 15 alternating pairs, letting Git group untracked files for the status summary moved its median from 158.4 to 133.0 ms. Exact payload retained its per-path check and had a median of 242.8 ms in both versions. All 60 measured outputs matched byte for byte.

### Bounded lane startup

A controlled holder that published after 0.50 seconds made `lane.py open --wait 0.10` return after 0.55 seconds on the baseline. A shared deadline now returns at 0.10 seconds in the same fixture. Exit 3 reports that startup is still going. A real local holder started with `--wait 0`, then loaded all three fixture files, found the requested line and closed. A separate localhost test covered a delayed reply. These checks apply to `lane.py open`. Prefetch also performs its own checkout, packet and card work.

A Windows Prefetch fixture delayed holder publication by seven seconds. `prefetch --here` previously returned `NOT HELD` with exit 1 after 5.235 seconds. It now returns `still loading: starting` with exit 0 after 5.219 seconds. Once the holder was ready, the requested line returned through the normal route. Separate controls preserve packet output and requested batch exit codes.

A second Windows fixture started with a stale holder record. The zero-wait hook route returned for the background check, replaced the stale registration and later found the expected source line. Another zero-wait call kept the live holder's PID, port and key. A separate controlled startup had another holder win the race. The caller now reads that holder once within the original deadline when its duplicate exits successfully.

On the ready path, Prefetch now uses the state from `lane.py open`. The CLI fixture made one status call where it previously made two and still returned the exact packet and numbered read. The local holder deliberately delayed the redundant call by 2.0 s. Across three alternating Windows runs per version, median elapsed time went from 2.374 to 1.024 s. Outputs matched apart from the elapsed-time line.

### Packing without repeated reads

A Windows fixture used one 16,000-line CRLF file, about 1.5 MB, with baseline `52b2c6c`. Each case used five measured runs after a warm-up, with before and after runs alternating. All output files matched byte for byte.

| Packet request | Source opens before → after | Median before → after |
| --- | ---: | ---: |
| Two exact ranges in the same file | 11 → 1 | 0.157 s → 0.120 s |
| `--fill 60000` | 3 → 1 | 0.050 s → 0.044 s |
| `--cut 80`, 201 packets | 203 → 1 | 1.245 s → 0.160 s |

These results cover the named-file and split cases on that fixture. They do not measure search or worker speed.

### Quick batch runner shutdown

The Windows baseline wrote its success marker, then the detached runner crashed while its daemon thread was blocked in buffered stdin. The runner now reads its small control message from the descriptor and exits cleanly. On the same eight-command fixture, 15 alternating runs per version after warm-up retained every output and passed the public CLI call. The median fell from 1,384.3 ms to 389.5 ms, with ranges of 1,250.7–1,671.0 ms and 317.7–760.9 ms. A separate real deadline fixture returned partial output and recovered the rest through the continuation command. A controlled handoff also finished while the watcher was asking for a continuation. The older watcher waited five seconds and returned exit 3. It now collects the completed output and returns its exit code. The same path handles a zero-work acknowledgement that arrives before the final output flushes. On Windows, a real closed control pipe also returned EINVAL when the runner finished between the handoff write and its flush. Batch now collects that completed output and still reports unrelated I/O errors. A job held open by the fixture leaves a slot free for later jobs. That check runs a quoted command through the Windows cmd route and verifies completion and collection before releasing the held job. These Windows results are separate from the earlier Linux trial in PR #15.

The paired two-read case used the same Windows arrangement. It went from 1,200.9 ms to 168.3 ms, with both numbered lines checked on every run.

### Staged checkout and transfer timing

Wave 1 reports that the small files are usable after Git checks them out. Wave 2 reports the big files, and the final count describes the checkout. In a local Git and HTTP fixture, the 307,200-byte file stalled after 5,000 bytes with one transfer slot. The 102,400-byte file used the slot next, and the first file resumed at byte 5,000 while its original connection was still stalled. Both files matched the original bytes. A separate restart from a partly checked out folder restored the missing small file and continued the large file from byte 5,000. Existing edits survived. Repeating a completed checkout with an edited large file reported the difference without fetching over it or adding its bytes to Git as a downloaded blob. When the fixture listed a small file Git could not check out, Wave formerly reported 5 of 5 and exited 0. It now reports the Wave 1 failure and exits 1.

Wave 2 uses a per-file time estimate from the same or neighbouring binary size bands. With at least four applicable samples it uses the slower end of recent first-attempt results, preferring this run's samples over saved ones. A restarted download that already has partial bytes can still finish, but its remainder does not become a full-file timing sample. A local 128 KiB fixture verified that the final 1 KiB completed the file and only the separate whole transfer entered the cache. Otherwise it estimates from the partial clone's elapsed time and total small-file KiB. The default adds 15% to the estimate, with a one-second minimum. Each retry multiplies the allowance by another 1.10. Each body read gets the remaining time from that allowance. With a controlled 128 KiB input the clock gave 2.00 s from the fallback, then 4.00 s from supplied samples on the current and next run. The sampled estimate gives 4.60 s with the default buffer and 5.06 s on the first retry.

A local Windows HTTP fixture sent the first 5,000 bytes around 0.8 s into a 1.0 s attempt and then stalled. In three alternating pairs, median time holding the slot fell from 1.820 s to 1.000 s. All six attempts kept the same 5,000 partial bytes. These times cover the stalled attempt. The one-slot checkout fixture separately verifies the next download and resume.

The earlier [Linux stand-in in PR #15](https://github.com/Achillesfeel/Frontier-Loadout/pull/15) reported 10,000 small files ready at 3.2 s and all 10,500 ready at 23.7 s. A plain clone made files available at 24.4 s on that fixture. The current local fixture checks progress, resume and checkout accuracy.

On 2 January 2027, one Windows pair downloaded the public Loadout draft at `61cccc2`, both at depth 1. Wave reported 85 small files ready at 1.7 s and completed all 95 files at 3.796 s. Plain clone completed at 1.416 s. Both copies matched the revision and had a clean Git status. This small checkout gave plain clone the earlier first usable result on that run.

### Folder inventory and comparisons

The inventory now computes each category once per file. Across seven alternating Windows CLI runs per version after a warm-up, the median went from 0.283 to 0.166 s on 3,600 nested files. Ranges were 0.264–0.308 s and 0.159–0.178 s. Every inventory report matched byte for byte. A separate comparison checks renamed empty files, same-size files with different contents and a missing comparison folder.

### Independent GitHub owner lookups

Three independent owner lookups now use the existing batch pool. Five paired runs after a warm-up on a Windows stand-in used a fixed 120 ms delay per owner. Median time went from 363.0 to 123.1 ms, with identical result rows and ranges of 362.6–363.4 ms and 122.9–123.2 ms. Separate fixtures cover partial lookup failures and paginated results. The times are from the stand-in.

### Worker readiness and completion

A local Trace fixture replaced a stale registration while a request was waiting, then answered a repeat through the warm holder. A separate no-listener fixture returned a startup failure. Doers fixtures preserved the final report and usage when a launcher lingered and confirmed the process was reaped. A missing assignment folder left an independent worker's result available. These checks use model stand-ins. A bare worker that exits after an intermediate source lookup now leaves no final answer, and a blocked request write uses the existing silence allowance. Rootless Loop warms the one-shot worker kind its requests actually use. The repair check fixtures exercise both a live check that exceeds its allowance and a finished check whose helper still holds the output stream. The first returns exit 124 and stops its shell tree. The second keeps its successful result.

### Joining staged build files

Build now takes a staged piece file directly when it joins the checkout. In a Windows integration fixture with six 4 MiB replacements and one unchanged file, the join used 13 copies where it previously used 19. It skipped 24 MiB of old bytes that would be overwritten. Five alternating pairs had medians of 155.7 and 136.2 ms, with ranges of 146.5–164.8 and 124.3–147.7 ms. The staged and joined bytes matched and the joined check passed in every run.

An interruption between the two renames that accept a patched piece could leave it missing from integration. A resumed-build fixture restores that on-disk state and verifies that the patched piece is recovered and a live project edit remains protected. Resuming after integration now prints the handoff once. A build started by an earlier version without a saved baseline can finish staging, and Apply reports the missing baseline before writing any files.

### Earlier route comparisons

Measured on 1 January 2027 on the Windows Loadout checkout, Python 3.12.10, base `f65476c` plus the working changes. Each route ran once on the same synthetic local fixture, with a word-search lane. The times include process launch where a command was used. These are checked results for these inputs. A speed ranking would need additional runs.

### Locating a definition

The known file read returned `return days * 2` at `fees.py:2` in 0.001 s. For the version where the path was unknown, `lane.py open PROJECT` took 0.934 s and `lane.py ask PROJECT "where is late fee defined"` returned the right definition starting at `fees.py:1` in 0.354 s. The direct read finished the known-path job. The index answered the location question when the path was unknown.

### Packing a known range

`pack.py PROJECT fees.py:1-2 --out EXACT` returned the two named lines, the caller in `bill.py` and the test in `test_fees.py` in 0.743 s. With the lane already open, `pack.py PROJECT "where is the late fee defined" --out FOUND` found and packed the same definition in 0.522 s. The named command carried what the handoff needed. The word-driven version provided a way in when the file or range was unknown.

### Checking a large file

`files.py PROJECT` counted seven local files in 0.130 s. `lane.py coverage PROJECT fees.py large.txt` reported `large.txt` as `excluded-by-size` at 1,000,001 bytes, with a 1,000,000-byte limit, in 0.192 s. Indexed exact search returned no hit in 0.196 s. `lane.py read PROJECT large.txt:1-1` returned the marker in 0.130 s and `pack.py PROJECT large.txt:1-1 --out PACKET` carried the same exact line in 0.285 s. In the independent CLI test, the first completed scan reported one file above the limit. After the file shrank, Prefetch still showed one until a refresh completed. The second completed scan reported zero and search found the marker. The size count describes the last scan. Named coverage and a direct read answer whether a specific file is available for the job. In a separate growth-during-read fixture, a file changed from a short line to 1,000,020 bytes after the inventory stat. The old first scan indexed it. The bounded read records the over-limit byte count on that same scan, keeps the file out of search and leaves the exact read available. A separate test locks a file for its first read. The follow-up scan now retries and indexes it without requiring a timestamp change. The copy was already local. The comparison covers inventory, index and packet delivery. GitHub transfer and GPU meaning search were outside this run.

### Keeping each Prefetch packet with its request

At `ca9d4cf` two requests for the same checkout shared an intermediate file. In a controlled interleaving both replies carried the second request's marker. A later request could also replace the complete packet named by a shortened reply. With separate intermediate paths, the same interleaving returned each request's own marker and left the first complete packet readable after the next request. The fixture controls the order of the writes and reads. It makes no claim about how often the race occurs.

A separate `pack.py --each` run requested two files whose names shared a long prefix. It originally wrote one output and lost the first marker. Collision tests now preserve both packets, even when one original name already looks like a generated suffix.

### Prefetch reports partial outcomes

At `ca9d4cf` an explicitly requested failing command, missing file read or out-of-range packet could return success through Prefetch while its lane was held. With `--out`, the displayed summary could omit the failure. In the same synthetic Windows cases the summary now names the failed part, keeps available output, and returns a nonzero result. The batch refusal and continuation statuses remain visible. An ordinary search miss reports `NO MATCH` and otherwise successful work can still pass. Standalone batch reads keep their previous default unless `--require-reads` is used.

The combined check includes a valid exact range beside a missing one. The missing range now surfaces as a packet failure. A prose question ending in a port number retains the ordinary search behavior. A separate path collision test checks that Pack uses the requested root file and rejects a missing qualified path, even with a matching suffix elsewhere. An unqualified name that matches two nested files now asks for a project-relative path. A unique nested match still works.

### Exact ranges with wide lines

At `ca9d4cf` an exact range could lose the end of one long line despite fitting the overall reply budget. A Windows fixture above the index size limit returned its complete 3,600-plus-character UTF-8 line through `lane read` after this change. Named packet ranges also retain fitting content. Reads or packets that reach their overall budget show the limit and the route to a smaller range or a larger packet. Search previews retain their previous column limits. These are local synthetic fixtures.

When two exact requests start on the same line, either input order keeps the longer requested range.

### Undo preserves later work

The original undo command overwrote a file edited after the run, recreated a later-deleted file and removed an edited run-created file in a disposable fixture. The guarded command left all three in place or absent as found, reported their paths and returned 1. Untouched output still reverted. The new regression and the existing apply and undo checks passed.

A later independent review reproduced two more cases. After a partial Apply, the old Undo could remove a same-byte file it had never written. Apply could also recreate a deliberately removed baseline file. The current command records completed writes by destination and verifies the applied bytes before reverting. The disposable tests passed for partial apply, normal restore, replay, destination isolation and legacy runs without a completed-write record.

A redirected directory in the destination could also put an applied file outside the checkout. A Windows junction fixture reproduced that write. Apply now reports the path and leaves it alone while still writing the independent file inside the project. Undo uses the same destination check.

A repair whose check passed could overwrite an edit made while the check ran. Build could do the same after resuming work because it took its baseline when it joined the pieces. Both Windows CLI fixtures first reproduced the overwrite. They now keep the live edit, report a conflict and still let unaffected Build output apply. The comparison uses the existing files as they were at the start of a new run. File-producing jobs take one extra streaming read of their source files to record that baseline. Build keeps the baseline in its result folder across resumes. Apply and Undo also recheck the destination after staging a replacement. Fixtures saved files during that interval and verified that the edits survived, independent paths still completed, and a skipped Undo could be retried.

## Does it get more right?

- **A precisely worded request gets far more repairs right than a vague request, on every model tested.** Before: 312 of 720 vague (43%); Haiku 19%, Sonnet 44%, Opus 58%. After: 595 of 720 precise (83%); Haiku 75%, Sonnet 86%, Opus 92%. *Strong. 12 repair jobs, 1,440 tries, hidden tests; Haiku 5.5, Sonnet 5.5, Opus 5.6 one-shots. Small set of chosen jobs; precise won on 11 of 12, and the exception fell from 17 of 60 to 6 of 60.*
- **A brief the person has corrected, a check drafted from it, and models tried from the cheapest up is the best measured way to repair something. The loadout climbs the models. It does not draft the brief for you.** Before: Corrected brief one-shot: Haiku 40, Sonnet 42 of 48. After: 47 of 48 with an Opus-drafted check, 1 stopped, 0 wrong, about US$0.12 a job. *Strong. 24 repair jobs, each run twice; ladder of Haiku, Sonnet, Opus. Simulated user; study scripts, not shipped commands; drafted checks not read.*
- **On requests that are already precise, a check and ladder fix no more than a plain one-shot, but they leave sound code alone more often.** Before: One-shot: 36 of 36 needed fixes made; no-change runs left alone: Sonnet 2 of 6, Opus 4 of 6. After: Check plus ladder: 34 of 36, 2 stopped; no-change runs left alone: 6 of 6. *Strong. 18 jobs needing a fix and 3 no-change jobs; Sonnet and Opus one-shots against the ladder. Simulated user; the no-change side rests on only 3 jobs.*
- **Giving a model the code in a prepared packet does at least as well as letting it search, at lower cost.** Before: Searching agent, Sonnet: 50% at 2.3 to 2.9 times the cost; Opus: 92% at 1.6 to 1.9 times the cost. After: Packet, Sonnet: 58% at 2.5 US cents; exact code, Sonnet: 65% at 1.9 US cents; Opus one-shot: 92%. *Thin. 12 repair jobs, packet one-shots against tool-using agents. Only 12 jobs; the Sonnet gaps could be chance; the searching agents carried a memory file that bare agents no longer load.*
- **Merging keyword search with meaning models puts the faulty line in the packet more often, and a cheap reader then names it more often; this is an old version's result, from before implementation files were put first.** Before: Keywords: 33 of 54 packets held the line; 31 named. After: Keywords and two models: 47 of 54 packets held the line; 45 named. *Strong. 54 real bugs, file names stripped, 24,000-byte packets, no-tools Haiku reader. One bug set, one laptop, version 1.3; not comparable with the later rebuilt code.*
- **Putting implementation files first sharply improves plain keyword search, after which a small meaning model adds almost nothing.** Before: 37 of 54 keywords alone. After: 48 of 54 with implementation files first; 49 of 54 with a small model added. *Strong. Same 54 bug reports on rebuilt code, 24,000-byte packets. Counts only whether the line was in the packet; some source is private, so it cannot be rerun.*
- **Independent review rejects faulty small fixes that passed a quick test, and telling reviewers to attack the fix adds nothing.** Before: All 8 faulty fixes passed the quick check. After: Independent review: 68 of 72 faulty rejected, 0 accepted, 4 invalid; adversarial: 68 of 72 rejected, 1 accepted, 3 invalid; both accepted 72 of 72 correct. *Strong. 8 pairs of small synthetic changes; Haiku 5.5, Sonnet 5.5, Opus 5.6, no tools. The same 8 small changes repeated, with faults in plain sight.*
- **Haiku with a code packet fixes most bugs that have already been reproduced.** Before: 55 bugs. After: 53 of 55 passed a hidden test and the full check, about 70 seconds each. *Thin. Haiku with Bash, Read and Write on a project copy; seven projects. One real job; no control; the reported cost looked too low.*
- **Strong one-shots with a judging script find many real bugs, though not every suspicion or fix survives.** Before: 84 suspected. After: 75 proven, 65 fixes kept, $39. *Thin. Seven projects, three passes; Opus in some rows, Opus or Fable in others. One real job; a breaking fix had to be found by bisecting.*
- **On a large pile of reports, bare agents find more facts sooner but cost more.** Before: 28 and 33 of 34 facts, 124 to 169 s, US$1.50 to 2.00. After: 34 and 34 of 34, 71 to 92 s, US$2.08 to 2.39. *Thin. 366 reports, one plain request, new Sonnet chat. Two runs each way; plain Sonnet packets found all 34 for US$1.20.*

## What does it need from you?

- **A drafted brief that nobody reads mostly gives wrong patches that pass their own check.** Before: Corrected brief: 47 of 48, no wrong patch. After: Unread draft: 14 of 48 correct, 30 wrong, 4 stopped. *Strong. 24 repair jobs on the gated ladder. Each job twice; simulated user; the check was drafted from the same wrong brief.*
- **A short correction to a drafted brief helps, and many wrong patches remain.** Before: Unread draft: 14 of 48, 30 wrong. After: One 20-word line: 25 of 48, 18 wrong; a 60-word paragraph: 32 of 48, 13 wrong. *Strong. 24 repair jobs on the same gated route. Each job twice; simulated user; a full correction took about 114 words.*
- **The ladder needs a sound check, and a check drafted by Haiku makes it stop on many jobs it could have solved.** Before: Sonnet check: 46 of 48; Opus check: 45 of 48. After: Haiku check: 27 of 48, 20 stopped. *Strong. 24 repair jobs, precise requests, gated ladder. Each job twice; simulated user; study scripts.*
- **What an answer costs rises with the size of the packet and the model, so set the ceiling by both.** Before: under 20 kB: $0.01 Haiku, $0.10 Sonnet, $0.20 Opus, $0.60 Fable. After: 100 to 250 kB: $0.60 Sonnet, $1.00 Opus, $2.30 Fable; 250 to 600 kB: $1.00 Sonnet. *Thin. Cost that 99 of 100 good answers stayed within, mostly medium effort. Run counts not stated; on the high side because runs predate caching being turned off.*

## Is it cheaper?

- **A bare agent starts with far less context than an ordinary subagent.** Before: about 43,000 tokens (ordinary subagent); 60,387 (full chat). After: about 650 to 660 tokens (one-shot); about 1,550 plus its slice (reader); about 6,000 (bare agent with tools). *Thin. Start load read from first replies and probes; Haiku, Sonnet, Opus and Fable. Run counts mostly not stated and exact sizes vary by source; start load is not total job cost.*
- **A correct answer to a precise repair request costs least on Haiku and most on Opus.** Before: Opus 5.6: 7.5 US cents. After: Haiku 5.5: 0.4 US cents; Sonnet 5.5: 2.3 US cents. *Strong. Cost per correct answer on 12 repair jobs, one-shots. 36 runs per cell; precise requests only.*
- **Many questions on a large project cost far less with tracers than with a chat looking for itself.** Before: Chat looking itself: US$0.23 to 0.36. After: Ten tracers: US$0.023. *Thin. Ten questions on 17,747 files. A few runs; answers not marked; two of ten said they had not seen everything; a single question in a small project was slower with help, 39 to 64 s against 31 to 34 s.*
- **A bare agent writes small missing tests faster and cheaper than a full chat, though Haiku's were not all sound.** Before: Sonnet chat: 37 s, US$0.16, 21 tests, all pass; Opus chat: 52 s, US$0.38, 25 tests, all pass. After: Bare Sonnet: 14 s, US$0.055, 27 tests, all pass; bare Haiku: 13 s, US$0.003, 15 of 16 pass. *Thin. Missing tests for two functions in a 295-file library. One run each; the sending chat's own turn costs extra.*
- **Turning prompt caching off cuts the cost of a bare agent that answers once.** Before: $0.062; US$0.30. After: $0.031; US$0.16, same time. *Thin. The same 15,300-token packet on Sonnet; 100 reports read by 4 Sonnet agents. One run each side; list price; effect on plan limits not documented.*
- **The cost of a bare agent with tools climbs steeply as its turns grow.** Before: 1 to 6 turns: Sonnet $0.15, Opus $0.14, Fable $0.35. After: 26 or more turns: Sonnet $1.08, Opus $4.08, Fable $14.54. *Strong. Average cost of tool bare agents on mixed jobs. 9,474 runs; jobs were not matched, so harder jobs may explain part of the rise.*
- **Heavier review recipes cost far more than the quick one without solving clearly more, and the adversarial one mainly swaps wrong answers for stops. The loadout does not use them.** Before: Quick: 20 correct, 14 wrong, 2 stopped, US$0.57. After: Review: 22 / 11 / 3, US$3.13; Contest: 20 / 11 / 5, US$5.04; Adversarial: 18 / 2 / 16, US$5.57. *Strong. Six jobs, two wordings, three repeats; models not stated. 36 attempts per recipe; original grades.*
- **Batching a judge's checks saves turns and time but raises the cost.** Before: 97 turns, 502 s, 0.47 dollars. After: 33 turns, 281 s, 0.61 dollars. *Thin. A judge in a chain of bare agents; model not stated. One trial.*

## Is it faster?

- **Sending dependent commands together in a single call is far quicker than sending them separately.** Before: 14.3 s and 15.5 s for eight separate calls. After: 0.52 s and 0.48 s for one call. *Thin. Eight dependent hash commands in Claude Code on a Windows laptop. Two pairs on one laptop; the saving is mostly the wait between calls.*
- **Holding the index in memory beats reloading it for repeated questions, but plain keyword search is faster still on a small project.** Before: 4.800 s per 12 questions, reloading each time. After: 1.215 s held, after a 5.525 s open; 0.151 s with keywords. *Strong. Twelve questions over 58 files, version 1.9.0. 3 repeats; small tree only; the held index wins from the second batch on.*
- **A small context packet speeds up Sonnet but not Opus.** Before: Sonnet: no packet; Opus: median 2.3 minutes. After: Sonnet: about 20% less wall time, 26% less tool time; Opus: median 2.7 minutes. *Thin. One prepared packet per bare agent, with test commands, nearby code and tests. One run of 198 bare agents on one laptop; Haiku not measured.*
- **Starting a small fix on the cheapest model is quicker, not cheaper.** Before: 86 to 121 s, US$0.25 to 0.36. After: 39 to 75 s, US$0.25 to 0.45. *Thin. A real fault put back, with a check that fails on it. Two runs each way, all passed.*
- **A big project can be questioned while it is still loading.** Before: Nothing until all of it was loaded. After: Words after 14 s, 0.18 s a question; back in 4.5 s after being killed half way. *Thin. 17,732 files opened by two chats at once with one loader. One Linux machine with no graphics card.*
- **Bare agents with tools have a long tail, so a few runs take far longer than the usual run.** Before: Half finished within: Haiku 69 s; Sonnet medium 222 s; Opus high 234 s. After: 99 in 100 finished within: Haiku 1,061 s; Sonnet medium 2,229 s; Opus high 3,274 s. *Strong. Recorded runs with tools, by model and effort. 8,960 runs in all; tasks differ, so models are not directly comparable.*

## When does it not help?

- **Handing a whole project to an agent that already has tools costs more and saves little time.** Before: no whole-project pack. After: 28 to 43% more cost; about 10% less time; half the tool calls. *Thin. Same work with and without the pack; Sonnet and Fable agents. One run on one laptop, not re-tested.*
- **Small jobs cost more with the warm-project tool than without it.** Before: $0.022 without it. After: $0.066 with it. *Thin. Small jobs with and without the tool; models not stated. 1 run per task; the huge-tree test is still unrun.*
- **For a few jobs, building a shared index takes longer than it saves; this was an outside study, not a run inside Claude Code.** Before: 179.303 s fresh. After: 511.826 s with setup, including 382.420 s to build and 2.837 s to open; 126.569 s for the reading alone. *Thin. Three paired tasks on about 100 MB of C++, six Codex Luna readers. One run per condition; break-even around job 22 is an untested projection.*
- **In that same outside study, blind reviewers rated answers from the warm index below answers from a fresh index.** Before: Fresh: 22/24 and 18/24. After: Warm: 17/24 and 16/24. *Thin. 3 tasks on 100 MB of code, Codex Luna, two blind reviewers. Each pair ran once; reviewers differed on citation precision.*

## Do skills help a bare agent?

- **A skill makes Haiku worse at repairs and does not help Sonnet or Opus.** Before: Without a skill: 24 of 48. After: With a skill: 15 of 48. *Strong. Haiku repair runs, with Sonnet and Opus also compared. Part of the loss was answers in the wrong form; Sonnet and Opus figures not given.*
- **An encouraging sentence gets bare agents to load a skill far more often, but brings no visible gain in passes.** Before: 4 of 50 loaded a skill; 49/50 passed. After: 46 of 50 loaded a skill; 48/50 passed. *Strong. 200-agent test; Sonnet bare agents told nothing or given one encouraging sentence. 50 per group; passes near the ceiling, so only a drop of about 20 points or more could be seen.*
- **A skill named on the prompt's first line is loaded reliably, while a skill named lower or passed as an extra folder seldom is.** Before: 2 to 4 of 24. After: 19 of 19. *Strong. Bare agents in a learning-record run; models not given. One run; shows loading, not better work.*
- **Each skill or extra tool makes a bare agent start heavier, and using a skill adds cost and turns.** Before: skills off: 5,592 to 5,948 tokens. After: one or two skills: 7,592 to 10,109 tokens; every tool and skill on: about 29,000 tokens; loading a skill: about $0.05 and 3 turns. *Thin. Doer start-load probes on Sonnet, Opus and Fable; skill loading on Haiku. Run counts mostly not stated; the skill-loading cost comes from old notes, not re-tested.*

## How big can it go?

- **Large waves of bare agents finish without losing a bare agent.** waves of 120: all finished, $4.264006 to $5.038642; waves of 300: all finished, $11.351807 and $12.403676. *Strong. Table page reading in waves; model not stated. Nine waves of one kind of job on one day; finishing does not show the answers are right.*
- **A very wide run of tiny bare agents works quickly, but some final answers are false.** 1,000 drafts through 89 loaded bare agents in 112 s for US$2.37; 2 of 20 final answers false. *Thin. 15 lines of code to each Haiku, then Sonnet, Opus and Fable. One wave, read against the code; no comparison.*
- **A chain of all four models finished one review in about six minutes, and some of the edits it chose no longer fitted the files.** Before: 60 selected edits. After: 54 of 54 bare agents answered, 52 of 60 edits fitted, about 6 minutes, US$4.92. *Thin. 30 Haiku, 15 Sonnet, 6 Opus, 3 Fable over guide pages. One run; fit is not proof of correctness.*
- **In one run, the builder made a whole phone app in ten steps.** 3 pieces, 10 and a half minutes, US$4.95. *Thin. A site diary asked for in one paragraph, then used in a browser; models not named. One run with nothing to compare; the plan took 4 of the 10 minutes.*
- **A very large folder tree takes a long first indexing, then answers almost at once.** Before: 32 minutes to index 162,591 text files. After: Loads in 8 s with 816 MB; meaning search over 238,280 chunks in under 1 s. *Thin. 320,000-file, 12 GB tree on one laptop. Measured once; answer quality at this size not reported.*
- **A 2 MB packet can be too long to read, and halving the packets fixed that.** Before: 12 of 16 packs of 2 MB refused (about 1.1 to 1.27 million tokens). After: All 24 halves read (about 0.5 to 0.64 million tokens each). *Disputed. Packs of run notes on Haiku, whole and then split in two. One run.*
- **Running many bare agents side by side on a laptop makes each tool call much slower, and no safe ceiling is agreed.** Before: 3 to 5 s with up to 10 side by side; other count: about 10 s with one or two bare agents. After: 42 s at 11 to 20 and 59 s past 20; other count: 22 s at 11 to 20 and 48 s above 20. *Disputed. Sonnet tool calls in one set, shell calls in the other. Run counts not given; the sets time different calls; some waves of 6, 16 and 27 agents ran without slowing.*

## What goes wrong?

- **Most bare agents answer, but the share returning nothing varies widely by model and is worst on Fable.** Before: 20,019 starts. After: 19,456 answered; 563 did not (2.8%): Haiku 0.3%, Opus 3.9%, Sonnet 6.3%, Fable 45.5%. *Strong. Count of recorded bare agent starts. Jobs differed by model, so the rates do not rank the models; an answer is not proof of a right answer.*
- **One-shots seldom record a failure, but budget stops cause most of those failures and can spend money for nothing.** Before: 39,082 one-shots. After: 170 one-shots failed, 117 of them on budget, costing US$80; one over-budget one-shot cost $5.29 and saved nothing. *Strong. Recorded receipts; the large packet was on Sonnet. Not a controlled test; completion status can hide wrong answers.*
- **The launcher has reported a clean finish for bare agents that were blocked and did nothing.** Before: 13 bare agents with tools, 8 fully refused. After: "13/13 finished cleanly", exit 0. *Thin. Bare agents blocked by a memory-read hook; model not stated. One wave; another row says a later fix checks the last tool result.*
- **A job packet holds more of the files a change goes on to touch than a default packet, yet still misses about half.** Before: 31 of 149. After: 74 of 149; 80 of 149 with the wider packet. *Strong. Replay of 48 past commits in 4 repositories, one changed line named. Some repositories private, so outsiders cannot rerun it; touched files are only a proxy for need.*
- **In one review round, about half the verdicts came from a reader who had only seen the front page of the thing it judged.** Before: 1,690 verdicts. After: 834 said they had only the front page; 453 (27%) not judged or called generic with the detail files unopened. *Thin. Opus review of skills, packets holding front pages only. One round; pattern match, with 14 hand-checked.*
- **Bare agents quote real lines reliably, but a real quote does not show that the finding is right.** Before: 78 picks returned; 190 quotes; 12 cited lines. After: 78 of 78 confirmed; 190 of 190 right for $1.05; 12 of 12 exist. *Thin. 54-bare agent skill-page review; Haiku at low effort; three Sonnet 5.5 readers. Each measured once or run count not given; confirms the line, not the judgement.*
- **A few Fable bare agents can empty the short usage window and stop all other work.** Nine agents emptied a five-hour window in 30 minutes; about $80 of work in 80 minutes used a whole window. *Thin. Fable bare agents, Pro plan where stated. Two occasions; another telling gives about $81.*
