# Plan: Frontier Loadout as one product

**Status:** finished on 1 January 2027. The repository has its new name, the two old ones are archived, and the four logins were read back.

**Done means:** a stranger can open the repository, see what the product is and what is proven, install it and use it. Every document and every number from the two retired plugins is either in its one home here or listed as left out, with the reason.

**Out of this job:** new features beyond putting back `--skill`, and anything about other projects.

## Needs a yes

| | What | Undo |
|---|---|---|
| Merge | Pull request 7, then one pull request at the end of each stage that changes `main` | revert |
| Rename | The repository becomes `Frontier-Loadout`. GitHub sends old links on | rename back |
| Retire | The two old public plugin repositories: a note that points here, then archived. Not deleted | unarchive |
| Spend | Up to US$40 on bare agents for the whole job: reading about 15, skilled trials about 15, checking about 10 | |

## What was found, 1 January 2027

- Fact: the rebuild took out 270 files and about 73,000 lines. They are all in the history at `0fc4143`.
- Fact: a bare agent can no longer be given a skill. The old launcher had `--skill`, a page of advice and 14 ready profiles. `doers.py` has none of it.
- Fact: with a skill, Haiku passed 15 of 48 repairs, and 24 of 48 without. The old page says Sonnet and Opus did no better with one, and no counts for them were kept.
- Fact: one skilled run was watched from start to end: Sonnet, 2 skills, 9,886 tokens at the start, 7 turns, US$0.08.
- Fact: `docs/proof.md` tells some results twice, and the repository's description on GitHub still sells two plugins and a Python demo.
- Not yet known: how much of the evidence in the private records repeats what is here, and which of it can be public.

## What changed on the way

- The owner dropped trials of made-up jobs with and without a skill. Stage 4 is one real job, beside the three older studies.
- The eight skill pages are being rewritten by the owner, so this plan leaves them.

## Stages

- [x] **1. Map.** List every document and result from the old plugins, the history and the private records. Give each one home: here, private, or left out with the reason.
  - Check: a script finds no file in the sources that the map does not name.
- [x] **2. Evidence.** One table of results in `frontier.db`, one page in `research/`. Each result says how it was measured, when, on what, how many runs, and its limit. Repeats are joined. Where two results disagree, both stay and the page says so.
  - Check: a script matches every number in the README and docs to a row. A bare agent that did not build it checks a sample against the sources.
- [x] **3. Shape.** Move the documents to their homes: `README.md`, `CLAUDE.md`, `AGENTS.md`, `STATUS.md`, `EXTRAS.md`, `docs/ARCHITECTURE.md`, `docs/BEST-CHOICES.md`, `docs/GUESSES.md`, `docs/RUNBOOK.md`, `research/`, `CHANGELOG.md`. Each fact in one place, and the rest point to it.
  - Check: no broken links, and no fact stated in two homes.
- [x] **4. Skilled bare agents.** Put `--skill` back into `doers.py`, small. Then run the same jobs with and without a skill, on Sonnet and Opus, marked by tests they do not see.
  - Check: the numbers decide which profiles stay. If a skill does not help, the page says that.
- [x] **5. The front page.** Rewrite what the product is, who it is for, what it costs, and when not to use it. Every claim comes from stage 2. New description, topics and name on GitHub.
  - Check: a bare agent that sees only the page says what the product is and what is not proven. A new chat installs it from the page alone.
- [x] **6. Hand over.** Retire the two old repositories, move the four logins and the setup repository to the new name, and run one real job on each login.
  - Check: read back from each login, and `STATUS.md` says the furthest point proven.

Order: 1, then 2. 3 and 4 can run side by side after 2. Then 5, then 6.
