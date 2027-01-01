# `github_rules`

**It reads each code store's branch safety rules, then prints a command to set them and one to undo it.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 16 Dec 2026 | 107 lines at first, 107 at most | 2 on record | Not a hook. A helper you run by hand |

## How it works

```text
You run it by hand
        │
        ▼
Read each repo's branch protection (rules kept on GitHub)
        │
        ▼
Print the change command (gh api) ─ and its undo
        │
        ▼
It runs neither. A person decides.
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

- Date not recorded: fix 7d07871b adds a guard for a failed read and keeps the whole rule. Copy 3655 has it, but copy 3665 (listed as last) does not. Which one was put back is not recorded.

History: added 16 Dec 2026 (e0628183), removed 24 Dec because "nothing runs it" (f9371123), put back 27 Dec as a hand-run tool (2ea70b9e, b1e4643f).

## Worth keeping

- The idea: GitHub should hold the protection, not the AI.
- Use it when you want to see the change and its undo before doing anything.
- Build from copy 3655, and check it has the failed-read guard.

---

## The full record

**github_rules is not a hook:** it is a hand-run helper that reads each repo's branch protection and prints the `gh api` command and its undo, running neither. It answers the owner's point that GitHub, not the AI, should hold the protection (number 3655; Lessons).
It came with card C10 (e0628183, 16 Dec 2026), was deleted on 24 Dec because "nothing runs it" (f9371123), and was put back on 27 Dec as a tool run by hand (2ea70b9e, b1e4643f).
Warning: number 3665, listed as last, lacks the failed-read guard and whole-rule keeping that fix 7d07871b describes and number 3655 has, so build from 3655 (the packet doesn't show which code was restored).
