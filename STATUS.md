# Status

Read back on 1 January 2027. Change a line when the thing changes.

## Works

- **All thirteen scripts** pass their tests on Linux and Windows, with Python 3.10 and 3.13. The tests use a stand-in for the models.
- **With real models, on Linux:** every script. **On a Windows laptop with an NVIDIA card:** preload, burst, payload, tracers and one-shot.
- **The graphics card** indexed 1,500 pieces of code in 3.8 s on that laptop.
- **A bare agent can be given a skill:** `doers.py --skill FOLDER`. One real fix, start to finish.

## Half done

- **escalate, pipeline and builder** have not run with real models on Windows.
- **The builder** has done one real job.
- **The eight skill pages** are due a rewrite. The scripts under them work.

## Not started

- A comparison of the builder with one chat given the same ask.
