# Number 4040, as it was. Kept to read, not to run. Names and paths taken out.
"""The bare-agents note: tells a chat, once, at the moment it reaches for bare agents.

the owner: "just wire in a hook for bare-agents before firing this follow the latest recommended approach and use
these bare agents once you have a plan or are following a plan - they work best with targeted briefs".
And: "rules and blocks are something I dont want unless absolutely necessary".

It speaks at whichever comes first in a chat, then never again in that chat:
1. PostToolUse for Skill, when the skill is bare-agents or ends with :bare-agents (the page has just loaded);
2. PreToolUse for Bash or PowerShell, when the command names run_oneshot.py, run_tool_worker.py or run_chain.py.
The note arrives as additionalContext, exit 0. It never returns a permission decision and never blocks.
A helper agent's calls (the input has agent_id) get no note.
It keeps one small file for each chat in the store (BARE_AGENTS_NOTE_STORE overrides the place).
The owner's switch: "bare-agents-note": "off" in switches.json beside this script. Every failure exits 0 and says nothing.
"""
import json, os, re, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
STORE = Path(os.environ.get('BARE_AGENTS_NOTE_STORE') or Path(tempfile.gettempdir()) / 'claude-bare-agents-note')
LAUNCHER = re.compile(r'(?<![\w.-])(?:run_oneshot|run_tool_worker|run_chain)\.py\b', re.I)

NOTE = '''Bare agents: follow the bare-agents page as it stands now. It is the latest recommended approach.
If the page was loaded long ago in this chat, load it again.
Fire bare agents once you have a plan or are following one.
They work best with targeted briefs, one for each agent: name what it reads,
what it hands back or changes, and what checks it.
This is a note, not a block.'''


def main():
    try:
        if json.loads((HERE / 'switches.json').read_text(encoding='utf-8-sig')).get('bare-agents-note') == 'off':
            return
    except Exception:
        pass
    said = json.load(sys.stdin)
    if not isinstance(said, dict) or said.get('agent_id'):
        return                                  # bad input, or a helper agent
    event = str(said.get('hook_event_name') or '')
    tool = str(said.get('tool_name') or '')
    given = said.get('tool_input') if isinstance(said.get('tool_input'), dict) else {}
    if event == 'PostToolUse' and tool == 'Skill':
        name = str(given.get('skill') or '').strip().lstrip('/')
        if name != 'bare-agents' and not name.endswith(':bare-agents'):
            return
    elif event == 'PreToolUse' and tool in ('Bash', 'PowerShell'):
        if not LAUNCHER.search(str(given.get('command') or '')):
            return
    else:
        return
    session = re.sub(r'[^A-Za-z0-9_-]', '', str(said.get('session_id') or '')) or 'unknown'
    mark = STORE / f'{session}.json'
    if mark.exists():
        return                                  # this chat has had its note
    STORE.mkdir(parents=True, exist_ok=True)
    mark.write_text(json.dumps({'spoke': True, 'at': event, 'tool': tool}), encoding='utf-8')
    # only once the state is saved: a store that fails says nothing
    print(json.dumps({'hookSpecificOutput': {'hookEventName': event, 'additionalContext': NOTE}}))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
