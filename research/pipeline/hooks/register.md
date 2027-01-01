# register
register (`register.sh`) is not a hook but an installer: it copies `cloud-guard.sh` to the hooks folder in the home folder's `.claude` and adds one PreToolUse entry for Bash (timeout 15) to `settings.json`, keeping what is there; `--check` only prints the result (number 4134).
It was added with `cloud-guard.sh`, a hook that asks before a push to a default branch, a merge into one, a force push or a recursive delete outside scratch folders; proof given was 17/17 register checks, and it was not wired into the setup script (commit b48af4a0, 2026-11-29).
The only version is number 4134 (first and last), and the packet shows no ruling of the owner's on it and no record of it running in a live chat.
