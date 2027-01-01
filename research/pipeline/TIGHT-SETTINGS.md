# Good ideas spoiled by one setting

On 1 January 2027 the owner looked at the push hook, which gave tests 15 seconds, and called it "not even a bug its just aggressive time saving design flaw". He asked for others like it. Twenty bare agents read all 126 cards and the whole history, and the leads were then checked against the records.

**The sign:** the idea was dropped, or marked as no help, when the setting was the problem or the idea never had a fair go.

## The setting was the problem

| Idea | The setting | What it did | How it ended | The small shift |
|---|---|---|---|---|
| Run the tests at a push, [`gitsteps.py`](hooks/gitsteps.md) | 15 seconds for the tests | cut off 33 of 48 | tests taken out, later retired | run them in the background to their own end |
| Name the right skills at a push, [`gitsteps.py`](hooks/gitsteps.md) | it shared a hook with those tests | a pre-push hook had raised loading from 2 of 4 to 4 of 4, in a small lab test | taken out in the same clear-out | put the note back by itself |
| Warn when a chat gets costly, `compact-cost.ps1` | set off at 100,000 | would have gone off every time | dropped before use | a higher mark, once a chat |
| Free the processor, [Claude Boost](scripts/claude-boost.md) | the 32 runs that "showed no gain" have no record of how busy the PC was | the idea was written down as no help | wiped | test it on a busy PC. Already in the plan |

## Found in the scripts in use today

| Where | The setting | What it did | Now |
|---|---|---|---|
| [`batch.py`](today/batch.md) | killed a job at 110 seconds and marked it FAILED | a suite that was going to pass came back as a failure | changed in a draft: a job ends when it ends |
| [`lane.py`](today/lane.md) and the message hook | the first load was saved twice, and the hook waits 1.5 seconds | straight after loading 69,504 files, 0 of 3 messages got their code, without a word | changed in a draft: 3 of 3 |
| `send.py`, `loop.py`, `trace.py` | an agent is stopped at 600 seconds, or 120 for a tracer | not looked into: no harm on record yet | still set by the clock |

## Judged as a group, never alone

[`act_notes`](hooks/act_notes.md), [`habit_notes`](hooks/habit_notes.md), [`house_lines`](hooks/house_lines.md) and [`line_notes`](hooks/line_notes.md) went on one shared score of 1 useful note in 1,290. Nobody knows if one of them was good. Their shared runner, [`advisory`](hooks/advisory.md), cut the programs started from 20 to 8 and went with them.

## Built, and never had a go

| Idea | Why it never had one |
|---|---|
| [`gh-batch.ps1`](scripts/gh-batch-ps1.md): 30 look-ups from 15.9 s to 2.8 s | never installed. Its job is done by `gh.py` today |
| [`repo_watch`](hooks/repo_watch.md): says so when a protected file changed unasked. Reported 71 of 75 | no record that it was installed |
| [`compact_reorient`](hooks/compact_reorient.md): puts the skill list back after a chat is squashed | passed 23 of 23 tests, never installed |
| [`stop_handover`](hooks/stop_handover.md): drafts a handover when a chat stops | never installed |
| Skill freeze: refuses changes to skill folders | the owner asked for it. The records disagree: never installed, or live for about half an hour |
| [`milestone`](hooks/milestone.md): a short review every 250,000 tokens | switched off on 8 December "to set up properly first", and never was |

## Can't tell

[`prefetch_nudge`](hooks/prefetch_nudge.md) was followed 0 times in 29. Its words had been softened to "keep one-offs direct" a few days before the figure was written down, and nobody recorded which wording was tested.

## Left out on purpose

The delete guards, the memory-read gate and the lane hooks. The owner turned those down himself.
