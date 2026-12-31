# Bare Agents in Codex

This plugin carries two files for Codex beside its Claude Code ones.

- `.codex-plugin/plugin.json` is the Codex manifest. It names the plugin and points Codex at `skills/`.
- `skills/datasets-frontier-bare-agents/agents/openai.yaml` is the skill's card: the name, one line and starting prompt Codex shows for the skill.

The first Bare Agents skill shipped a card like this one, and an early helper plugin carried a Codex manifest beside its Claude one. Both were dropped in later rewrites. These are new files in the same shape, with today's names and descriptions.

## What is not tested

**Nobody has loaded this plugin in Codex.** No Codex CLI was installed where these files were written, so no command here was run from Codex. Treat everything below as unverified until someone installs the plugin in Codex and says what happened.

- Whether Codex accepts the manifest, lists the plugin and finds the skill.
- Whether Codex reads the card, and whether every field in it is still one Codex knows.
- Whether Codex starts the skill from its description without being asked.
- Whether the scripts run from a Codex session on Windows, macOS or Linux.

The field names follow the two recovered files, not a current Codex reference. If Codex has renamed a field since, these files are wrong and the tests will not notice.

## What is tested

`tests/test_codex_files.py` holds the Codex manifest's name, version, description, author, licence, addresses and keywords equal to `.claude-plugin/plugin.json`. It checks that every path the two Codex files name exists inside this plugin, that the card's prompt names this skill, and that this page still says the plugin has not been loaded in Codex. It starts neither Codex nor Claude Code.

## What a Codex user should know

**The workers are still Claude Code.** Every launcher in this skill starts the `claude` command line tool, and its price tables and receipts are for Claude models. From Codex the skill can plan a job, launch the workers and check what comes back, but only on a machine where `claude` is installed and signed in. It does not launch Codex or OpenAI models. The paid steps need the same approval and budget as in Claude Code.

The guides write script paths as `${CLAUDE_SKILL_DIR}/scripts/...`. Codex does not set that variable. Use the folder that holds the skill's `SKILL.md` instead, as the skill's own page says for a copied skill.

The manifest names no icon. The plugin's one icon sits in `.claude-plugin/`, and the card may only name files inside the skill folder, which holds none.
