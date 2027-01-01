# `design_prompt`

**When a request looked like design work, it added a note telling the chat to read the studio's start-up file first.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-11-20 | 82 lines at first, 88 at most | 5 | Retired 2026-11-25 on the owner's word; no replacement on record |

## How it works

```text
Your prompt
    │
    ▼
Empty, opted out or system notice? ─ yes ► says nothing
    │ no                          (notices: later versions)
    ▼
Matches a design phrase? ─────────── no ─► says nothing
    │ yes
    ▼
Already sent this session? ─ no ─► full instructions
    └ yes ───────────────────────► short reminder

Any error ► says nothing. It never blocks.
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Code tests passed, after system-notice fix | not recorded | 28 of 28 |
| Note length, one two-turn example | not recorded | full 940 characters, reminder 200 |

How often it got things wrong in real use was not measured.

## How it was tested

**1. Wrong and missed matches, date not recorded**
- **Tested on:** a code request about a logo, a later real logo job, and two screen design requests
- **Against:** what it should have done
- **Run by:** not recorded
- **Judged by:** whether the right note appeared
- **Result:** the code request got the full note. The later logo job got only the reminder. "Make the checkout screen easier to read on a phone" and "Increase contrast between the totals and the background" got nothing.
- **Falls short:** a few examples only, so no failure rate
- **Verdict:** thin as a measure of how often; the examples show real weak spots
- **Source:** packet, "Worth keeping"; no commit given

**2. Code tests, 2026-11-20**
- **Tested on:** sample prompts (24 at first build), including the system-notice fix
- **Against:** expected behaviour
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** 28 of 28 passed after the fix
- **Falls short:** does not show it helped any design job
- **Verdict:** only shows that it runs
- **Source:** number 1931, commits 6db22dda and 3b0b135e

**3. Note length, date not recorded**
- **Tested on:** an isolated two-turn example
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** character count
- **Result:** 940 characters first, then 200
- **Falls short:** does not show the note was read or followed
- **Verdict:** only shows that it runs
- **Source:** packet, "What was measured"; no commit given

## Where it broke

- Date not recorded: a request to audit logo code was treated as design work. No fix on record.
- Date not recorded: a real logo job got only the reminder, which said start-up was already done. No fix on record.
- Date not recorded: two screen design requests got nothing. No fix on record.

## Worth keeping

- Match design phrases, not the word "design" alone, and skip system notices.
- Send the full note once, then a short one, with a way to opt out.
- If reused, fix this first: "note sent" does not mean "file read".

---

## The full record

**What it was for:** pointing a chat at the design studio "when [the owner] asks for UI or design work" (docstring, number 1931).
**Order warning:** version numbers appear to run backwards in time: 1931 is oldest and 1908 newest. This is inferred from the diffs matched to the commits (3b0b135e, 96cef751, 34c121a5, b7275850).

**Fires on:** UserPromptSubmit; no tools (number 1931).
**Does:** note only, added as `additionalContext`. It never blocks or asks (number 1931).
**Condition:** the prompt matches any design rule, ignoring case (number 1931):
- UI/UX pairs, such as "UI/UX" or "UI and design"
- "do (some/the/a) UI, UX or design"
- "design" followed by work, works, job, commission, brief, studio, review, pass, refresh, concept(s), option(s), direction or system
- "UI/UX" followed by work, works, design, polish, refresh, overhaul, review, improvement(s), pass, tweak(s) or change(s)
- visual, graphic, web, website, homepage, landing page, brand, logo, icon, motion, 3d, product or packaging "design"
- logo, branding, brand mark, emblem, wordmark, mock-up, hero image/render/shot, 3d render/model/scene, motion graphics, colour grade/grading, lookdev, sculpting/sculpted
- Cinema 4D, C4D, ZBrush, Autograph, Red Giant, Magic Bullet, Trapcode, Maxon
- Redshift, except in Amazon/AWS or database senses

**Silent when:** the prompt is empty, nothing matches, or it opts out. From number 1918 on, also on system notices (`<system-reminder>`, `<task-notification>`, `<side-sessions-event>`, `<ci-monitor-event>`, `[SYSTEM NOTIFICATION`).

**The words it says:**
First (number 1931) and last (number 1908) have the same wording; only `{STUDIO}` differs.
- number 1931: `{STUDIO}` = [folder] (a design studio folder under the user profile)
- number 1908: `{STUDIO}` = [folder] (a design studio folder under the project files root)

First match in a session:
> DESIGN STUDIO ([the owner]'s design hook): this request looks like UI or design work. Before you act on it: (1) read [folder]\START-HERE.md and follow it, onboarding by reading every learned file in its read order (section 2) - [the owner] asked that chats read all the learned files first; (2) log or pick up the commission in [folder]; (3) route it with section 4, and if section 5 marks the app or learning it needs as unverified or missing, tell [the owner] what is missing before you build; (4) follow the house rules in section 3: claim the live app with claim_app.py, work in your own new save file, never overwrite a file, never close or shut down an app, document, render or process you did not start; (5) then continue the commission. If this prompt is not really a design commission (for example it is about the studio or this hook itself), say so in one line and carry on normally.

Later matches:
> DESIGN STUDIO reminder: this session already has the studio onboarding; keep following [folder]\START-HERE.md (claim the app, own new save file, never shut down a running process).

Helper wording for step 1 (number 1916; prepared, not applied, 96cef751):
> (1) read [folder]\START-HERE.md and follow it, onboarding as its section 2 says - [the owner] asked that all the learned files are read first: you read tiers 1, 2 and 8 and the learner and skill of each app you will drive yourself, and a helper may read the other tiers in full and report back when the commission drives no app or your context cannot hold them;

**Its settings and switch:**
- Installed in the user settings of all three Claude accounts, run as `bash "[folder]/design-prompt.sh"` (docstring).
- Opt out for one prompt: "no studio", "skip studio" or "without studio", optionally with "the" (number 1931).
- Session marker: a file named `<session_id>` in a local app data folder. It picks the full or short text.
- On any error it exits 0 silently.
- The studio folder ran from main, so merging changed the live hook (96cef751).

**How it went:**
- 2026-11-20, number 1931: built with tests (24 prompts) and an installer (6db22dda).
- 2026-11-20, number 1918: grew; ignores system notices, as a pre-merge review fix (3b0b135e).
- 2026-11-20, number 1916: helper reading option drafted (draft PR #9), not applied; needed the owner's word (96cef751).
- 2026-11-20, number 1913: original reading text, plus an "Open" comment pointing to PR #9; behaviour unchanged (34c121a5).
- 2026-11-20, number 1908: paths moved to the one root (b7275850). The Open comment is gone and the helper wording is absent; the packet does not say why.
- 2026-11-25: removed with all studio hooks and tests, on the owner's instruction (8800aae7).

**What was measured:**
- Tests: 28 of 28 pass, after the system-notice fix (3b0b135e).
- Full instruction: 940 characters, in an isolated two-turn example.
- Reminder: 200 characters, same example.
- Failure rate in real use: not measured.

**What they ruled:**
- 2026-11-20, on moving the studio: the owner said to put both into the root, and that moving it was fine since anything relying on it could be updated (b7275850).
- 2026-11-20, installation was on the owner's word in the audit chat; exact words not given (docstring).
- 2026-11-25, removal was on their instruction; exact words not given (8800aae7).

**State at the end:** retired on 2026-11-25. The repo was cut to artwork and one another plugin plugin (25 skills and three connectors), and no replacement hook is mentioned (8800aae7). Whether the account settings entries were removed is not said.

**Worth keeping:**
- Worked: narrow rules needing a design-specific phrase, not just "design" (number 1931 comment). No real-use proof.
- Worked: system notices ignored, so automated turns are not treated as commissions (number 1918; 28 of 28, 3b0b135e).
- Design choice: full text once, then a short reminder; fails silently; per-prompt opt-out (number 1931). No real-use proof.
- Went wrong: "Audit the code that stores the logo hash" got the full onboarding text, a false match.
- Went wrong: a later real logo commission then got only the reminder claiming onboarding was done. The marker records that text was sent, not that anything was read.
- Went wrong: silent on "Make the checkout screen easier to read on a phone" and "Increase contrast between the totals and the background".
- Suggested with that evidence, with no fix shown in the packet: fix marker meaning first, keep the opt-out, add such phrases to routing checks.

**Where:** first number 1931; best number 1908 (my judgement: system-notice filter and moved paths); last number 1908.
