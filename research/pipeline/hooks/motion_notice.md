# `motion-notice`

**It told the owner that a motion design job was starting, by pop-up and phone-style push.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 Dec 2026 | 116 lines at first and at most | 1 | Retired 8 Dec 2026. No replacement named |

## How it works

```text
design-motion skill has just run
 │
 ▼
Switched off, helper agent, or already told this chat? ─► stop
 │ no
 ▼
Save "told" for this chat
 ├─► start Windows pop-up (does not wait for it)
 └─► note to the chat: "send the owner a push:
     what you will make and how long it will take"
 ▼
Chat carries on. Any error or 1.5 s passed ─► quiet exit
```

The script does not send the push itself. It only asks the chat to.

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Code tests passed (date and conditions not recorded) | not recorded | 47 passed |

Run time, pop-up arrival and push arrival were not measured.

## How it was tested

**1. Code tests, date not recorded**
- **Tested on:** the motion-notice hook. The test cases are not recorded
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** 47 passed
- **Falls short:** does not show that the owner ever saw a pop-up or push, or that the notice helped
- **Verdict:** only shows that it runs
- **Source:** the hook's record, script number 4045

## Where it broke

- 8 Dec 2026: removing the source would not stop copies already installed (warned in PR 46). By 31 Dec no set-up was running any hook.

## Worth keeping

- The safe shape: once per chat, ignore helpers, save before speaking, never wait on the pop-up, stop at 1.5 s.
- Reach for it when a notice must not hold up the work. Live use is unproven.
- The owner removed it, so do not bring it back. To remove a hook, also remove its installed settings entry.

---

## The full record

**What it was for:** The owner asked that item 4 come with a hook that sends them a notification that it is starting, saying what it is doing and the expected time it will take (number 4045).
The owner's pick for how it reaches them: both a push and a pop-up (number 4045).

**Fires on:** PostToolUse, tool `Skill`, when the skill is `design-motion` or ends with `:design-motion` (number 4045).
Once per chat. Helper agents (input has `agent_id`) get nothing (number 4045).
**Does:** notes; never asks or blocks (number 4045).
It starts a Windows toast through PowerShell without waiting, and adds `additionalContext` telling the chat to send a push (number 4045).

**The words it says:** one script version, so first and last are the same (number 4045).
Note to the chat:
```
Design-motion is starting. [the owner] is not watching the screen.
Before you start, send him a push notification (use the push notification tool if you have one)
with one line: what you are about to make and how long it should take.
Then carry on without waiting for an answer.
```
Pop-up title: `Claude: design-motion is starting` (number 4045).
Pop-up body: `In {last two parts of cwd}. A push with what and how long follows.` (number 4045).
With no cwd, the place reads `an unknown folder` (number 4045).

**Its settings and switch:**
Off switch: `"motion-notice": "off"` in `switches.json` beside the script (number 4045).
`MOTION_NOTICE_STORE`: where the one state file per chat goes; default is temp `claude-motion-notice` (number 4045).
`MOTION_NOTICE_NO_TOAST=1`: writes `<session>.toast.txt` instead of a pop-up, for tests (number 4045).
`MOTION_NOTICE_TOAST_CMD`: runs another command instead of PowerShell, for tests (number 4045).
Every failure exits 0 silently. A timer ends it at 1.5 s (number 4045).
Installer: `install_motion_notice.py` (number 4044, number 3941). The packet's lessons say hook installers take `--remove`.

**How it went:**
5 Dec 2026: design-motion stopped asking before it starts; the notice replaced that with a pop-up and push (a private repository, PR 41).
5 Dec: built and installed on all four logins.
5 Dec: source, tests and installer added to the hooks setup folder, so a fresh setup would have them (commit 37ac7c82, PR #25).
8 Dec: installer seen as number 3941, around the account-folders commits (2f04af51, PR #43). The packet does not say what changed.
8 Dec: removed with five other hooks on the owner's word (commit a3ed441c, PR #46).
10 Dec: the new login was not running it.
31 Dec: all four logins had `disableAllHooks` true, no hook entry and no hooks folder.

**What was measured:**
47 tests passed, on the motion-notice hook.
Run time, pop-up delivery and push delivery: not measured.
No file confirms the pop-up or push was ever seen.

**What the owner ruled:**
8 Dec 2026 (typed, 03:15Z): the owner said the motion notice could go, calling it "blow" (the word as typed).
Earlier, date not given for the words: the owner asked that item 4 come with a hook that sends them a notification that it is starting, what it is doing and the expected time it will take, and then chose both push and pop-up (number 4045).
Card 13:38, date not given, on putting the hooks in the repo: the owner chose the recommended answer, all at once, after the builds.

**State at the end:** retired. Removed on the owner's word on 8 Dec, with no replacement named for it (commit a3ed441c).
The source remains in git history.
PR #46 warned that a login still registering it would keep running its installed copy. By 31 Dec no login ran any hook.
Do not bring it back.

**Worth keeping:**
Worked: 47 tests passed and it reached all four logins. Live use is unproven: no file shows a pop-up or push seen.
Design to reuse, proven only as far as those tests: once per chat, helpers ignored, state saved before speaking, toast not waited on, hard 1.5 s timer, test stand-ins for the toast (number 4045).
Limit: the hook sends no push itself. It only asks the chat to, "if you have one" (number 4045).
Went wrong: the owner judged it not worth keeping.
Went wrong: deleting the source did not stop installed copies; remove each login's `settings.json` entry too.

**Where:** script: first number 4045, best number 4045, last number 4045 (the only version).
Installer: first number 4044, last number 3941.
