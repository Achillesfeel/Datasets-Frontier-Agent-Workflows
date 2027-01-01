# speed_setup
**speed_setup is not a hook but an installer** (`speed-setup.sh`): in cloud sessions it installed OCR/PDF tools and GNU parallel "to run at full parallel speed", run in the background by `session-start.sh` (number 1943) (commit 60ccdc07).
It was later described as a manual installer no longer run at startup (number 1941), or a 7-line wrapper for `setup_env.sh` (number 1939); the commits suggest the numbers run opposite to the history (my inference) (commits 60ccdc07, 9d39ecc0, 0edf9e41).
It was removed on 2026-11-27 with the `.claude` folder, "ahead of the rebuild" (commit f808e599); the packet gives no measurements for this script and no ruling from the owner.
