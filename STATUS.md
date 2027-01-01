# Status

Read back on 1 January 2027. Change a line when the thing changes.

## Works

- **All fifteen scripts** pass their tests on Linux and Windows, with Python 3.10 and 3.13. The tests use a stand-in for the models.
- **Installed from this repository** on four Windows logins, with all eight skills listed in a new chat.
- **With real models, on Linux:** every script. **On a Windows laptop with an NVIDIA card:** preload, burst, payload, tracers and one-shot.
- **The graphics card** indexed 1,500 pieces of code in 3.8 s on that laptop.
- **The helper and its five tools** start with a new chat on Linux, on Windows and on the web. In four real chats, all four used them, and nothing asked them to. Nothing was left running on Windows when the chats ended.
- **The two hooks** ran in two real chats on Linux, each in under a tenth of a second.
- **A reported bug with no test:** two of two fixed in real runs on Linux.
- **A bare agent can be given a skill:** `doers.py --skill FOLDER`. One real fix, start to finish.

## Half done

- **escalate, pipeline and builder** have not run with real models on Windows.
- **The builder** has done one real job.
- **The hooks** do nothing where `disableAllHooks` is set. The helper still works there, and warms the project by itself.
- **How often chats use it.** The aim is 95% of project jobs with two or more look-ups. `db.py --use 7` counts it. There is no figure yet from a week with the helper.

## Not started

- A comparison of the builder with one chat given the same ask.
