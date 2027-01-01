# github_rules
**github_rules is not a hook:** it is a hand-run helper that reads each repo's branch protection and prints the `gh api` command and its undo, running neither. It answers the owner's point that GitHub, not the AI, should hold the protection (number 3655; Lessons).
It came with card C10 (e0628183, 16 Dec 2026), was deleted on 24 Dec because "nothing runs it" (f9371123), and was put back on 27 Dec as a tool run by hand (2ea70b9e, b1e4643f).
Warning: number 3665, listed as last, lacks the failed-read guard and whole-rule keeping that fix 7d07871b describes and number 3655 has, so build from 3655 (the packet doesn't show which code was restored).
