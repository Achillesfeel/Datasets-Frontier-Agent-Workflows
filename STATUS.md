# Status

Read back on 1 January 2027. Change a line when the thing changes.

## Works

- **All fifteen scripts** pass their tests on Linux and Windows, with Python 3.10 and 3.13. The tests use a stand-in for the models.
- **Installed from this repository** on four Windows logins, with all eight skills listed in a new chat.
- **With real models, on Linux:** every script. **On a Windows laptop with an NVIDIA card:** preload, burst, payload, bare-worker-ask and bare-worker.
- **The graphics card** indexed 1,500 pieces of code in 3.8 s on that laptop.
- **A bare worker can be given a skill:** `doers.py --skill FOLDER`. One real fix, start to finish.

## Half done

- **bare-worker-fix, bare-worker-swarm and bare-worker-build** have not run with real models on Windows.
- **The builder** has done one real job.
- **The eight skill pages** are due a rewrite. The scripts under them work.

- **A chat reaching for it by itself** depends on the job and the words in `CLAUDE.md`. On 1 January 2027, four new chats with the same four questions about this small repository all got them right. One used tracers, 38 s, and three looked for themselves, 14 to 17 s.

## Not started

- A comparison of the builder with one chat given the same ask.
