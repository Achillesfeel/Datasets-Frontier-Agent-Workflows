# Stage 8: Remind

**Get a chat to use all of this without being told.**

```text
 CHAT opens a third file by hand
   │
   ▼
 prefetch_nudge ──► "fetch the rest in one go"
   │
   └─ followed 0 times in 29

 CHAT is about to send agents
   │
   ▼
 bare_agents_note ──► "have a plan, and a clear brief"

 TODAY: no reminders. They fetch
   ├─ chat opens    ──► hook holds the project
   ├─ you type      ──► hook adds the code it is about
   └─ serve         ──► five tools sit beside Bash
```

Notes mostly went unread in real chats. Which wording the 0 in 29 was measured on is not recorded.

## The scripts, in the order they were born

| Script | What it does | Born | Its job today | Does it help? |
|---|---|---|---|---|
| [`prefetch_nudge.py`](../hooks/prefetch_nudge.md) | A hook that suggests fetching files in one batch after a chat reads three by hand | 2026-12-05 | nothing: prefetch.py | thin: one or a few runs |
| [`bare_agents_note.py`](../hooks/bare_agents_note.md) | Gives a chat a one-time, short reminder of how to use bare agents | 2026-12-05 | nothing | not tested |

## What does it today

| Script | What it does |
|---|---|
| [`hook.py`](../today/hook.md) | It fetches project facts and matching code for a chat, without being asked |
| [`serve.py`](../today/serve.md) | It starts with every chat and adds five tools beside Bash: burst, find, ask, write and fix |

[Back to the map](../THE-MAP.md)
