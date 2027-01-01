# notice_state
**notice_state: not a hook, a helper** ("helpers such as `notice_state.py`"). It was a best-effort cache that stopped repeat notices: "A cache miss can only repeat a reminder" (number 3628, first; number 3606, last and best).
Number 3606 made `flags` notices deduplicate across chats, even with no session ID, while other kinds stayed scoped to session and agent; it says nothing to the chat, and no measurement or ruling by the owner is in the packet (number 3606).
State: the `advisory` hooks were retired as part of dropping "what is off or dead" (commit f9371123); the packet also lists a flag-watch copy of `notice_state.py` but does not show whether that copy is still there or in use.
