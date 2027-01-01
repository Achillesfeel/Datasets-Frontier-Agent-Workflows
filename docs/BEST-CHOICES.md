# Best choices

Today's choices, why, and what would change them. The numbers are in [the evidence](../research/EVIDENCE.md).

## Who does the work?
**Today:** a bare agent with no tools, given a full packet.
**Why:** it starts at about 650 tokens, against about 43,000 for a subagent, and did at least as well as one that searches for itself, for less.
**Beat it with:** the same jobs done as well by something that starts lighter or needs no packet.

## Which model first?
**Today:** Haiku, then Sonnet, then Opus, against a command that proves the fix. Fable judges.
**Why:** a correct answer costs about 0.4 US cents on Haiku and 7.5 on Opus, and with a good brief and check the cheapest model wrote most of the accepted patches.
**Beat it with:** a route with as few wrong answers for less money.

## Who reads a big pile?
**Today:** one Sonnet for each 60,000 characters, once.
**Why:** it found all 34 of 34 facts. Haiku found 26 to 33, at any size of packet.
**Beat it with:** a cheaper reader that misses nothing on the same pile.

## Does a bare agent get a skill?
**Today:** not unless you name one with `doers.py --skill`.
**Why:** Haiku passed 24 of 48 without one and 15 of 48 with one, and it did not help Sonnet or Opus on plain repairs. It is there for jobs where the method is the point.
**Beat it with:** a kind of job where a skill clearly gets more right.

## How is code found?
**Today:** by words first, code ahead of tests and docs, with meaning added when a model is set up.
**Why:** putting the code first took word search from 37 to 48 of 54. A small meaning model added one more.
**Beat it with:** a search that finds more of the 54 in as little time.

## How does a chat come to use it?

**Today** (1 Jan 2027): a helper with five tools that starts with the chat, and two hooks that fetch.
**Why:** a hook that only reminded was followed 0 times in 29. With better descriptions, 21 of 27 made-up requests loaded a skill. A tool sits beside Bash, so there is nothing to remember, and a hook that brings the code needs no answer.
**Beat it with:** a higher share of real project jobs using it, counted from the chat records.

## Who judges a small fix?

**Today** (1 Jan 2027): Haiku, after the command has passed.
**Why:** it turned down 46 of 48 faulty small changes and no sound one, for 0.15 US cents each. Fable and an adversary were most of the cost before, and attack wording found no more than a plain review.
**Beat it with:** fewer faulty fixes let through on the same changes.

## Do all the scripts share one waiting crew?

**Today** (1 Jan 2027): no. Only tracers do.
**Why:** a bare agent that was already waiting answered 0.2 to 0.3 s sooner, three tries each of Haiku and Sonnet on Linux. The jobs take 5 s and up.
**Beat it with:** a start that takes much longer, such as on a slow computer.

## Why one plugin and not two?
**Today:** Frontier Loadout holds what were Prefetch and Bare Agents.
**Why:** the finding and the sending are one job, and a chat had to pick between them.
**Beat it with:** a real job that needs only half of it and is slowed by the other half.
