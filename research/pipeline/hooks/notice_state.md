# `notice_state`

**A small helper (not a hook) that tried to stop the same reminder showing twice.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-21 | 35 lines at first, 37 at most | 2 | Not clear. The `advisory` hooks were retired. Whether a flag-watch copy is still there or used is not recorded |

## How it works

```text
A notice is about to show
  │
  ▼
notice_state: seen this one before?  (best effort)
  │
  ├─ kind is "flags"  ► checked across all chats
  │                     (works with no session ID)
  └─ other kinds      ► checked per session and agent
  │
  ├─ seen      ► not repeated
  └─ not found ► the reminder may show again
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

Remember what was already shown, so reminders are not repeated.
If the memory misses, the only cost is a repeated reminder.
Reach for it when repeat notices are noise. Its benefit has not been measured.

---

## The full record

**notice_state: not a hook, a helper** ("helpers such as `notice_state.py`"). It was a best-effort cache that stopped repeat notices: "A cache miss can only repeat a reminder" (number 3628, first; number 3606, last and best).
Number 3606 made `flags` notices deduplicate across chats, even with no session ID, while other kinds stayed scoped to session and agent; it says nothing to the chat, and no measurement or ruling by the owner is in the packet (number 3606).
State: the `advisory` hooks were retired as part of dropping "what is off or dead" (commit f9371123); the packet also lists a flag-watch copy of `notice_state.py` but does not show whether that copy is still there or in use.
