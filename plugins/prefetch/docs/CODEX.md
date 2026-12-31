# Prefetch in Codex

This plugin carries two files for Codex beside its Claude Code ones.

- `.codex-plugin/plugin.json` is the Codex manifest. It names the plugin and points Codex at `skills/`.
- `skills/datasets-frontier-prefetch/agents/openai.yaml` is the skill's card: the name, one line and starting prompt Codex shows for the skill.

An early helper plugin for batching reads carried a Codex manifest beside its Claude one, and an early skill shipped a card like this one. Both were dropped in later rewrites. These are new files in the same shape, with today's names and descriptions.

## What is not tested

**Nobody has loaded this plugin in Codex.** No Codex CLI was installed where these files were written, so no command here was run from Codex. Treat everything below as unverified until someone installs the plugin in Codex and says what happened.

- Whether Codex accepts the manifest, lists the plugin and finds the skill.
- Whether Codex reads the card, and whether every field in it is still one Codex knows.
- Whether Codex starts the skill from its description without being asked.
- Whether the scripts run from a Codex session on Windows, macOS or Linux.

The field names follow the two recovered files, not a current Codex reference. If Codex has renamed a field since, these files are wrong and the tests will not notice.

## What is tested

`tests/test_codex_files.py` holds the Codex manifest's name, version, description, author, licence, addresses and keywords equal to `.claude-plugin/plugin.json`. It checks that every path the two Codex files name exists inside this plugin, that the card's prompt names this skill, and that this page still says the plugin has not been loaded in Codex. It does not start Codex.

## What a Codex user should know

Prefetch is Python scripts that read a project and write packets. It starts no agents and calls no model, so nothing in it depends on which assistant asked. That is a reason to expect it to work from Codex. It is not a test.

The guides write script paths as `${CLAUDE_SKILL_DIR}/scripts/...`. Codex does not set that variable. Use the folder that holds the skill's `SKILL.md` instead, as the skill's own page says.

Reading GitHub still needs the `gh` command line tool, signed in, as it does in Claude Code.

The manifest names no icon. The plugin's one icon sits in `.claude-plugin/`, and the card may only name files inside the skill folder, which holds none.
