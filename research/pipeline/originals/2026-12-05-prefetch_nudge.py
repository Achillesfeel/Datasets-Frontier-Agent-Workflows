# Number 4057, as it was. Kept to read, not to run. Names and paths taken out.
"""The prefetch nudge: tells a chat, once a turn, to fetch by script when it reads file after file by hand.

the owner: "make prefetch a task that automatically is and very easily picked and is always known to the accounts".
His rule: three or more files, a folder or a brief to read are fetched by script first, because a chat pays for
its whole conversation again on every tool call.

Runs on PostToolUse for Read, Grep and Glob (each counts), on PostToolUse for Bash and PowerShell (only to see a
prefetch script run), and on UserPromptSubmit (a new turn: the count goes back to zero).
At the third different file in one turn, with no prefetch script run this turn, the note arrives as context, once.
A helper agent's calls (the input has agent_id) are not counted and never get the note.
It keeps one small file for each chat in the store (PREFETCH_NUDGE_STORE overrides the place).
Settings: prefetch-nudge.json beside this script, {"scripts": "...", "reads": 3}.
The owner's switch: "prefetch-nudge": "off" in switches.json beside this script. Every failure exits 0 and says nothing.
It only tells. It never blocks a read.
"""
import json, os, re, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
STORE = Path(os.environ.get('PREFETCH_NUDGE_STORE') or Path(tempfile.gettempdir()) / 'claude-prefetch-nudge')
SCRIPTS = '[folder]/one login Claude/Desktop/Our plugins/marketplace/plugins/prefetch/skills/prefetch/scripts'
PREFETCH = re.compile(r'(?<![\w.-])(?:packet|folder_packet|meaning_packet|count|lane|bridge|prefetch)\.py\b', re.I)
WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']

NOTE = '''Prefetch: that is {n} files read by hand this turn. Each further call carries the whole chat again.
Fetch the rest in one go, by script:
- Named files: python "{s}/packet.py" --root <project> --brief <a file that names the files as path or path:line>
- A folder you will read yourself: python "{s}/folder_packet.py" --out-dir <folder> --max-bytes 60000 <folder>
For more than one packet's worth, plan a bare-agents run, one brief for each agent.'''


def settings():
    try:
        d = json.loads((HERE / 'prefetch-nudge.json').read_text(encoding='utf-8-sig'))
    except Exception:
        d = {}
    scripts = str(d.get('scripts') or SCRIPTS).replace('\\', '/').rstrip('/')
    try:
        reads = max(1, int(d.get('reads', 3)))
    except Exception:
        reads = 3
    return scripts, reads


def main():
    try:
        if json.loads((HERE / 'switches.json').read_text(encoding='utf-8-sig')).get('prefetch-nudge') == 'off':
            return
    except Exception:
        pass
    said = json.load(sys.stdin)
    if not isinstance(said, dict) or said.get('agent_id'):
        return                                  # bad input, or a helper agent: cheap agents are meant to read
    session = re.sub(r'[^A-Za-z0-9_-]', '', str(said.get('session_id') or '')) or 'unknown'
    event = str(said.get('hook_event_name') or '')
    tool = str(said.get('tool_name') or '')
    given = said.get('tool_input') if isinstance(said.get('tool_input'), dict) else {}
    mark = STORE / f'{session}.json'
    if event == 'UserPromptSubmit':
        STORE.mkdir(parents=True, exist_ok=True)
        mark.write_text(json.dumps({'files': [], 'fetched': False, 'spoke': False}), encoding='utf-8')
        return
    if event != 'PostToolUse':
        return
    try:
        state = json.loads(mark.read_text(encoding='utf-8'))
        files, fetched, spoke = list(state['files']), bool(state['fetched']), bool(state['spoke'])
    except Exception:
        files, fetched, spoke = [], False, False
    if tool in ('Bash', 'PowerShell'):
        if not PREFETCH.search(str(given.get('command') or '')):
            return
        fetched = True
    elif tool == 'Read':
        path = str(given.get('file_path') or '')
        if not path:
            return
        key = os.path.normcase(os.path.normpath(path))
        if key in files:
            return
        files.append(key)
    elif tool in ('Grep', 'Glob'):
        files.append(f'{tool}#{len(files)}')     # each search counts as one
    else:
        return
    scripts, reads = settings()
    speak = not fetched and not spoke and len(files) >= reads
    STORE.mkdir(parents=True, exist_ok=True)
    mark.write_text(json.dumps({'files': files, 'fetched': fetched, 'spoke': spoke or speak}), encoding='utf-8')
    if speak:                                   # only once the state is saved: a store that fails says nothing
        n = WORDS[reads] if reads < len(WORDS) else str(reads)
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse',
                                                 'additionalContext': NOTE.format(n=n, s=scripts)}}))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
