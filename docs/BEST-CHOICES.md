# Best choices

Today's choices, why, and what would change them. The numbers are in [the evidence](../research/EVIDENCE.md).

## Who does the work?
**Today** Give a bare worker a packet when the material can travel with a self-contained task. Use a direct read for a known source and a skilled worker when the task needs tools in a folder.

**Why** The bare worker started at about 650 tokens in the recorded comparison against about 43,000 for an ordinary subagent. The answer still depends on what was in the packet. [Evidence](../research/EVIDENCE.md)

## Which model first?
**Today:** Haiku, then Sonnet, then Opus, against a command that proves the fix. Fable judges.
**Why** In a one-shot comparison on 12 precise repair jobs, the cost per correct answer was 0.4 US cents on Haiku and 7.5 on Opus. The repair ladder has its own results. [Repair evidence](../research/EVIDENCE.md#is-it-cheaper)
**Beat it with:** a route with as few wrong answers for less money.

## Who reads a big pile?
**Today** The 60,000-character Sonnet packets are a starting point for a similar reading job. Check the files the result covers and follow up if the needed material was split or omitted.

**Why** That route found 34 of 34 planted facts in the recorded set of 366 reports. Haiku found 26 to 33 in that comparison. [Evidence](../research/EVIDENCE.md)

## Does a bare worker get a skill?
**Today:** not unless you name one with `doers.py --skill`.
**Why:** Haiku passed 24 of 48 without one and 15 of 48 with one, and it did not help Sonnet or Opus on plain repairs. It is there for jobs where the method is the point.
**Beat it with:** a kind of job where a skill clearly gets more right.

## How is code found?
**Today:** by words first, code ahead of tests and docs, with meaning added when a model is set up.
**Why:** putting the code first took word search from 37 to 48 of 54. A small meaning model added one more.
**Beat it with:** a search that finds more of the 54 in as little time.

A known path can go straight to a read or packet. Check named index coverage when the answer depends on a missing file. The local fixture showed when the warm search was useful and how the excluded larger file reached the packet. [Local comparisons](../research/EVIDENCE.md#local-script-and-handoff-checks)

## How does a chat come to use it?

**Today** (1 Jan 2027): a helper with five tools that starts with the chat, two hooks that fetch, and one that runs the tests behind a push.
**Why:** a hook that only reminded was followed 0 times in 29. With better descriptions, 21 of 27 made-up requests loaded a skill. A tool sits beside Bash, so there is nothing to remember, and a hook that brings the code needs no answer.
**What would change it** Compare real jobs on whether the needed result came back and whether the route added delay or extra work. A direct read can be the better outcome for a known file.

## Why one plugin and not two?
**Today:** Frontier Loadout holds what were Prefetch and Bare Agents.
**Why:** the finding and the sending are one job, and a chat had to pick between them.
**Beat it with:** a real job that needs only half of it and is slowed by the other half.
