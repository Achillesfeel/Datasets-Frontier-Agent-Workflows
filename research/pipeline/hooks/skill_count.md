# skill_count
**skill_count: not a hook but a helper,** a script run by hand that counts the skill loads logged by `skill_log.py`, per skill: loads, chats and logins, over 21 days by default (number 4060).
It fires on no event and says nothing to the chat; 3743 moved the default log into the running user's home, and 4552 took the log path from `skill_log` (numbers 3743, 4552; commits b8b51534, f9371123 cover those periods).
First number 4060, last and best to reuse number 4552 (my judgement); reuse it with `skill_log.py` and its installer (Lessons), though the packet gives no count it produced, and the 63 of 63 tests are reported for the logger-and-counter set (Lessons).
