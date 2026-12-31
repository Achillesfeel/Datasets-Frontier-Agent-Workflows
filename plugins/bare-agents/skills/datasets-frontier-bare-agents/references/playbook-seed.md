# Playbook seed

These are the confirmed runs the skill's own page carried from 27 November to 3 December 2026, before the Playbook moved out of the skill. Each line keeps its date and is marked "as reported": the figures were written down by hand after the run, not built from receipts, and prices and models have moved since. Treat them as a first guess for a plan. Your own runs, added with [playbook.py](playbook.md), replace them.

To start your Playbook from these, copy the lines you want into your own file, outside the plugin and outside any checkout. To read them where they are, from the skill folder:

```
python -I -B scripts/playbook.py list --file references/playbook-seed.md
python -I -B scripts/playbook.py estimate --file references/playbook-seed.md --model sonnet --kind doer --agents 19
```

A field is left out where the run did not record it. An entry without `agents`, `cost_usd` and `costed` gives no estimate. `kind=oneshot` is a reader with no tools, started today by `run_oneshot.py`. `kind=doer` is a worker with tools in its own folder, started today by `run_tool_worker.py`. `kind=staged` is a review passed from model to model, run today by `run_chain.py`.

## Debugging

- 2026-11-28 | kind=oneshot | model=haiku | note: as reported: a 131-line Python command-line script and its guide, one function per packet. Real faults found, fixes applied by hand and proven by tests.
- 2026-11-28 | kind=oneshot | model=haiku | agents=15 | answered=15 | failed=0 | cost_usd=0.060000 | costed=15 | note: as reported: 15 of a helper script's 22 known faults, one fault per agent, medium effort, the brief naming the exact fault. Every proposal passed a test written for its fault. One fix per fault was merged by hand, mostly the stronger model's.
- 2026-11-28 | kind=oneshot | model=sonnet | agents=15 | answered=15 | failed=0 | cost_usd=0.720000 | costed=15 | note: as reported: the same 15 faults, one per agent, medium effort. Every proposal passed its test, and most of the fixes merged were these.
- 2026-11-28 | kind=doer | model=opus | agents=2 | answered=2 | failed=0 | cost_usd=11.030000 | costed=2 | note: as reported: script bugs in ten skills that live testing had left open, a skill-testing skill on, six tools, medium effort, one folder each, 84 and 105 turns. Both reproduced each bug first, proved each fix with a test that failed before, and found more of the same kind. Merge doers' changes file by file: copying whole folders let one agent's untouched copy overwrite the other's fixes.
- 2026-11-29 | kind=doer | model=fable | agents=1 | answered=1 | failed=0 | costed=0 | note: as reported: five review findings across a set of six skills, low effort, one run. It fixed all five and removed dead code on the way, in 38 commits, each with tests.
- 2026-11-29 | kind=doer | model=sonnet | agents=1 | answered=1 | failed=0 | cost_usd=0.080000 | costed=1 | note: as reported: one debugger with two skills and five tools, medium effort, 9,886 tokens at start, 7 turns. It loaded both skills and proved the fix by putting the bug back.

## Code analysis

- 2026-11-29 | kind=doer | model=sonnet | note: as reported: a 169-file scan with doers as scanners, medium effort, about ten turns each. They finished but missed two real holes, so use them for triage, not sign-off.

## Staged review

- 2026-11-28 | kind=staged | model=haiku+sonnet+opus | cost_usd=4.460000 | note: as reported: 19 skills, the cheap model read, the middle one proposed exact edits, the strong one reviewed, all at medium effort; 55 edits shipped. The cheap model over-reported broken paths that the build rewrites, so the coordinator's note before the next tier mattered. The prompts quoted the exact sections each tier owned, which later proved too narrow for live testing. The review judged all 19 "works" and missed every fault the live test below found.

## Live testing

- 2026-11-28 | kind=doer | model=sonnet | agents=19 | answered=19 | failed=0 | cost_usd=7.680000 | costed=19 | note: as reported: 19 skills, one folder each, a skill-testing skill on and six tools, medium effort, --jobs 7, about 20 turns each. The whole method came from the skill and only the target from the prompt. 56 graded cases; every skill got real text fixes, proven by re-runs, and several had been broken without any sign of it. Run doers whenever the claim is "it works". Doers were allowed to edit only the text under test, so the script bugs they found came back as notes for a follow-up.

## Tracing

- 2026-12-03 | kind=doer | model=opus | agents=2 | answered=1 | failed=1 | cost_usd=18.440000 | costed=2 | note: as reported: one big read-only question each across about ten projects, high effort, Bash, Read, Glob, Grep and Write, three skills, about 11,100 tokens at start, one long brief. One took 102 turns (US$8.60) and 12 of 12 spot-checked claims held. The other stopped at the default 100 turns with three of its seven parts done (US$9.84) and needed a second run (77 turns, US$4.81, not in the figure). Set --max-turns and --timeout to fit a doer meant to carry a whole task.
- 2026-12-03 | kind=doer | model=opus | agents=1 | answered=1 | failed=0 | cost_usd=2.930000 | costed=1 | note: as reported: a review of one session from its text alone, high effort, Read, Glob, Grep and Write, two skills, 9,210 tokens at start, 30 turns.

## Other

- 2026-11-29 | kind=doer | model=fable | agents=1 | answered=1 | failed=0 | costed=0 | note: as reported: a cited research review, low effort, research skills and web tools, one run.

## Model notes, as reported

These sat under the entries as a starting guess, to be corrected whenever a run showed one was off. Dates are when each note was written.

| Model or setting | Note | Written |
| --- | --- | --- |
| haiku | Wide and cheap. First passes, faults inside one function, triage. Can over-report, so check before trusting. | 28 Nov 2026 |
| sonnet | The all-rounder. Main hunts, fix proposals, docs against code. Needs a clear question. As a scanner it is triage, not sign-off: it misses real holes. | 29 Nov 2026 |
| opus | Judgement. Checking fixes, subtle or security logic, real-world facts, final passes. Costly, so run fewer at once. | 28 Nov 2026 |
| fable | One doer can carry a whole job end to end: fixes with a test each, or a cited review. Confirmed at low effort, one agent at a time. Untested in a wide wave. | 29 Nov 2026 |
| effort | Medium was enough for every tier of the staged review. Low was enough for fable doers. High was accurate enough for opus doers reading and tracing. Medium and high were the better choice: xhigh and max brought little noticeable improvement. | 3 Dec 2026 |
| size | Give a big task to one long, well-briefed doer, not many small capped slices. Split a task near 800,000 tokens across two agents and no further: a run near that size risks losing its early context, and two agents each keep theirs. The brief decides how accurate it is. Effort decides how far it runs alone. | 3 Dec 2026 |
