# Number 3853, as it was. Kept to read, not to run. Names and paths taken out.
"""The prefetch nudge: tells a chat, once a turn, to fetch by script when it reads file after file by hand.

the owner: "make prefetch a task that automatically is and very easily picked and is always known to the accounts".
His rule: three or more files, a folder or a brief to read are fetched by script first, because a chat pays for
its whole conversation again on every tool call.

Runs on PostToolUse for Read, Grep and Glob (each counts), on PostToolUse for Bash and PowerShell (only to see a
prefetch script run), and on UserPromptSubmit (a new turn: the count goes back to zero).
At the third different file in one turn, with no prefetch script run this turn, the note arrives as context, once.
A helper agent's calls (the input has agent_id) are not counted and never get the note.
It keeps one small file for each chat in the store (PREFETCH_NUDGE_STORE overrides the place).
The scripts folder in the note is found when the hook speaks (fixed 11 Dec 2026, debt row 9: it used to be a
folder written in the json, which stayed on prefetch 1.4.3 while 1.7.1 was installed). It is the install path of
prefetch@<marketplace> in this login's plugins/installed_plugins.json, the newest version that holds packet.py.
Settings: prefetch-nudge.json beside this script, {"reads": 3, "scripts": "..."}. "scripts" is only a fallback,
used when no installed prefetch is found and the folder it names still holds packet.py. With neither, the note
says the plugin was not found, and names no folder.
The owner's switch: "prefetch-nudge": "off" in switches.json beside this script. Every failure exits 0 and says nothing.
It only tells. It never blocks a read.

The the script list nudge (11 Dec 2026, the owner: "add the script list nudge"): on PostToolUse for Write, when the Write made a new
script (.py, .ps1, .js, .cjs, .mjs, .sh), the chat is told once a turn to run `python -m [the script list] find <words>` and to
use or version the tool it names. Why: 20 setup scripts were written in one day, 8 after the script list memory line, and
4 of them did one job. Its own switch: "script-list-nudge": "off". It never blocks a write.

The skill nudge (12 Dec 2026, the owner: "Yes, build it", after "you never use any skills"): Claude ran prefetch's and
bare-agents' scripts by path without loading either skill, so their steps and checks were skipped.
1. On PostToolUse for Bash and PowerShell: a command that runs a script from a skill's own folder
   (`skills/<name>/scripts/`, with python, bash, node or pwsh on the line) when this chat has not loaded that skill.
   "Loaded" is read from the skill log (skill_log.py: SKILL_LOG_FILE, else "log" in skill-log.json beside this
   script): a line for this chat naming the skill, loaded by the Skill tool or typed as /name. The note comes once
   per skill per chat.
2. On UserPromptSubmit: when the turn before made 5 or more tool calls this hook saw and loaded no skill, the new
   turn starts with a note. Its own switch: "skill-nudge": "off". It never blocks anything.
"""
import json, os, re, sys, tempfile, time
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).parent
STORE = Path(os.environ.get('PREFETCH_NUDGE_STORE') or Path(tempfile.gettempdir()) / 'claude-prefetch-nudge')
PREFETCH = re.compile(r'(?<![\w.-])(?:packet|folder_packet|meaning_packet|count|lane|bridge|prefetch)\.py\b', re.I)
WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']

NOTE = '''Prefetch: that is {n} files read by hand this turn. Each further call carries the whole chat again.
Fetch the rest in one go, by script:
- Named files: python "{s}/packet.py" --root <project> --brief <a file that names the files as path or path:line>
- A folder you will read yourself: python "{s}/folder_packet.py" --out-dir <folder> --max-bytes 60000 <folder>
For more than one packet's worth, plan a bare-agents run, one brief for each agent.'''

SCRIPT_FILE = re.compile(r'\.(py|ps1|js|cjs|mjs|sh)$', re.I)
the script list = '''the script list first: {name} is a new script. Before writing another, run:  python -m [the script list] find <words>
Search by purpose and by the data it reads. If a the script list tool does the job, use it, or version that tool; else
extend the closest tool or list. Then retire this script. the script list is the owner's word one home for repeated jobs: python -m [the script list] list
Extend the existing script, file or tool at its cause.
Fold derivative copies and renamed variants back into one, because one-off scripts pile up.'''

SKILL_DIR = re.compile(r'[\\/]skills[\\/]([A-Za-z0-9._-]+)[\\/]scripts(?=[\\/"\'\s;]|$)', re.I)
SKILL_HOME = re.compile(r'[\\/]\.claude[^\\/]*[\\/](?:skills|plugins)[\\/]|[\\/]Claude-Data[\\/]', re.I)
PLUGIN_OF = re.compile(r'[\\/]plugins[\\/]cache[\\/][^\\/]+[\\/]([^\\/]+)[\\/][^\\/]+[\\/]skills[\\/]', re.I)
RUNNER = re.compile(r'(?<![\w.-])(?:python3?|py|bash|sh|node|pwsh|powershell|uv)(?:\.exe)?(?=[\s"\']|$)', re.I)
TURN_CALLS = 5
SLACK = 5                       # seconds: a typed /skill is logged just before the turn's stamp
SKILL_LOG_DEFAULT = '[folder]/skill-loads.tsv'
SKILL_NOTE = '''Skill not loaded: this command ran a script from the {name} skill, which this chat has not loaded.
Load it now with the Skill tool ({name}) and follow its steps: running its scripts alone skips its checks.
the owner's word memory: load every skill that fits the job, at the start of each step and again before calling it done.'''
TURN_NOTE = '''Skills: the last turn made {n} tool calls and loaded no skill. Before the next step, load each skill that
fits it with the Skill tool and name it. the owner's word memory: load every skill that fits the job, at the start of each
step and again before calling it done.'''

MISSING = '''Prefetch: that is {n} files read by hand this turn. Each further call carries the whole chat again.
The prefetch plugin's scripts were not found for this login (looked in {f}/plugins). Load the prefetch skill and
use the scripts folder it names, and tell the owner that prefetch is not installed for this login.'''


def login_folder(said):
    """This login's own folder: CLAUDE_CONFIG_DIR when Claude Code set it, else the folder that holds "projects"
    in transcript_path, else .claude in the home folder (the main login)."""
    own = os.environ.get('CLAUDE_CONFIG_DIR')
    if own:
        return Path(own)
    parts = re.split(r'[\\/]+', str(said.get('transcript_path') or ''))
    for i in range(len(parts) - 1, 0, -1):
        if parts[i] == 'projects':
            return Path('/'.join(parts[:i]))
    return Path.home() / '.claude'


def version(text):
    return [int(n) for n in re.findall(r'\d+', str(text))]


def installed_scripts(folder):
    """The scripts folder of the prefetch plugin this login has installed, found when the hook runs, or ''.
    plugins/installed_plugins.json in the login's folder names the install path of prefetch@<marketplace>.
    If that list cannot be read, the plugin cache is searched. The newest version that holds packet.py wins."""
    found = []
    try:
        data = json.loads((folder / 'plugins' / 'installed_plugins.json').read_text(encoding='utf-8-sig'))
        for pid, rows in (data.get('plugins') or {}).items():
            if str(pid).split('@', 1)[0] != 'prefetch' or not isinstance(rows, list):
                continue
            for row in rows:
                s = Path(str(row.get('installPath') or '')) / 'skills' / 'prefetch' / 'scripts'
                if row.get('installPath') and (s / 'packet.py').is_file():
                    found.append((version(row.get('version')), s.as_posix()))
    except Exception:
        pass
    if not found:
        try:
            for s in (folder / 'plugins' / 'cache').glob('*/prefetch/*/skills/prefetch/scripts'):
                if (s / 'packet.py').is_file():
                    found.append((version(s.parents[2].name), s.as_posix()))
        except Exception:
            pass
    return max(found)[1] if found else ''


def settings():
    """(the "scripts" folder written in prefetch-nudge.json or '', the number of reads). The written folder is
    only a fallback now: the installed plugin is looked for first (debt row 9)."""
    try:
        d = json.loads((HERE / 'prefetch-nudge.json').read_text(encoding='utf-8-sig'))
    except Exception:
        d = {}
    scripts = str(d.get('scripts') or '').replace('\\', '/').rstrip('/')
    try:
        reads = max(1, int(d.get('reads', 3)))
    except Exception:
        reads = 3
    return scripts, reads


def skill_log():
    if os.environ.get('SKILL_LOG_FILE'):
        return Path(os.environ['SKILL_LOG_FILE'])
    try:
        given = json.loads((HERE / 'skill-log.json').read_text(encoding='utf-8-sig')).get('log')
        if given:
            return Path(given)
    except Exception:
        pass
    return Path(SKILL_LOG_DEFAULT)


def loads(session, since=''):
    """The skills this chat loaded, from the skill log, at or after `since` less a few seconds (a typed /skill is
    logged just before the turn's stamp). Each load gives its full name and its short name (after the colon).
    None when the log cannot be read: a fault says nothing, it never reads as "no skill loaded"."""
    if since:
        try:
            since = (datetime.strptime(since, '%Y-%m-%d %H:%M:%S') - timedelta(seconds=SLACK)).strftime('%Y-%m-%d %H:%M:%S')
        except ValueError:
            pass
    out = set()
    try:
        with open(skill_log(), encoding='utf-8', errors='replace') as fh:
            for line in fh:
                f = line.rstrip('\n').split('\t')
                if len(f) >= 4 and f[2] == session and f[0] >= since:
                    out.add(f[3].strip().lstrip('/').lower())
    except OSError:
        return None
    return out


def loaded(name, have):
    """A plugin's skill counts as loaded when that plugin's skill, or the bare skill name, was loaded. A bare name
    (a skill outside any plugin) counts when any skill of that name was loaded."""
    name = name.lower()
    short = name.split(':')[-1]
    if ':' in name:
        return name in have or short in have
    return any(h.split(':')[-1] == short for h in have)


def segments(command):
    return [s.strip() for s in re.split(r'&&|\|\||[;\n|]', command) if s.strip()]


def first_word(seg):
    """The command word of one segment: past VAR=value assignments, PowerShell's & or . call operator, and quotes."""
    seg = re.sub(r'^(?:[A-Za-z_][A-Za-z0-9_]*=(?:"[^"]*"|\'[^\']*\'|\S*)\s+)+', '', seg)
    seg = re.sub(r'^[&.]\s+', '', seg)
    m = re.match(r'"([^"]+)"|\'([^\']+)\'|(\S+)', seg)
    return (m.group(1) or m.group(2) or m.group(3)) if m else ''


def skill_of(path):
    """(name to load it by, short name) for a path inside a skill's scripts folder, else None. A folder that exists
    on this PC without a SKILL.md is not a skill."""
    m = SKILL_DIR.search(path)
    if not m:
        return None
    root = path[:m.start()] + '/skills/' + m.group(1)
    if Path(root).is_dir():
        if not (Path(root) / 'SKILL.md').is_file():
            return None
    elif not SKILL_HOME.search(path):           # not on this PC: count it only where Claude keeps skills
        return None
    plugin = PLUGIN_OF.findall(path[:m.end()])
    return (f'{plugin[-1]}:{m.group(1)}' if plugin else m.group(1)), m.group(1).lower()


def skills_run(command):
    """{short skill name: the name to load it by} for each skill whose script the command runs: a runner (python,
    bash, node, pwsh) whose script is in a skill's scripts folder, or that script run by itself. $VAR paths set
    earlier in the command, and a cd into the skill's own folder, are followed."""
    out, env, cwd = {}, {}, ''
    for seg in segments(command):
        a = re.match(r'^\$?(?:env:)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*["\']?([^"\';]+?)["\']?\s*$', seg)
        if a:
            env[a.group(1)] = a.group(2)
            continue
        c = re.match(r'^(?:cd|Set-Location|pushd)\s+["\']?([^"\']+?)["\']?\s*$', seg, re.I)
        if c:
            cwd = c.group(1).rstrip('\\/')
            continue
        expanded = re.sub(r'\$\{?(?:env:)?([A-Za-z_][A-Za-z0-9_]*)\}?', lambda v: env.get(v.group(1), v.group(0)), seg)
        word = first_word(expanded)
        if RUNNER.fullmatch(os.path.basename(word)) or RUNNER.fullmatch(word):
            rest = expanded[expanded.find(word) + len(word):]
            target = next((t for t in re.findall(r'"([^"]+)"|\'([^\']+)\'|(\S+)', rest) for t in [next(x for x in t if x)]
                           if not t.startswith('-')), '')
        else:
            target = word
        if target and not re.match(r'^[A-Za-z]:|^[\\/]|^~', target) and cwd:
            target = cwd + '/' + target
        found = skill_of(target.replace('\\', '/')) if target else None
        if found:
            out.setdefault(found[1], found[0])
    return out


def save(mark, state):
    """Write through a temp file and a swap, under a short lock, so hooks running side by side never read half a file."""
    STORE.mkdir(parents=True, exist_ok=True)
    tmp = mark.with_suffix(f'.{os.getpid()}.tmp')
    tmp.write_text(json.dumps(state), encoding='utf-8')
    os.replace(tmp, mark)


class Lock:
    """One locked byte beside the chat's state file, held while this call reads and rewrites it. Gives up after a
    second and goes on without it: a note may then repeat, but a chat is never held up."""

    def __init__(self, mark):
        self.path, self.fd = mark.with_suffix('.lock'), None

    def __enter__(self):
        try:
            STORE.mkdir(parents=True, exist_ok=True)
            self.fd = os.open(self.path, os.O_RDWR | os.O_CREAT)
            end = time.monotonic() + 1.0
            while True:
                try:
                    if os.name == 'nt':
                        import msvcrt
                        msvcrt.locking(self.fd, msvcrt.LK_NBLCK, 1)
                    else:
                        import fcntl
                        fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except OSError:
                    if time.monotonic() > end:
                        break
                    time.sleep(0.02)
        except OSError:
            pass
        return self

    def __exit__(self, *exc):
        try:
            if self.fd is not None:
                os.close(self.fd)                  # closing frees the lock
        except OSError:
            pass
        return False


def say(event, notes):
    if notes:
        print(json.dumps({'hookSpecificOutput': {'hookEventName': event, 'additionalContext': '\n\n'.join(notes)}}))


def main():
    try:
        switches = json.loads((HERE / 'switches.json').read_text(encoding='utf-8-sig'))
        switches = switches if isinstance(switches, dict) else {}
    except Exception:
        switches = {}
    prefetch_on, toolbox_on = switches.get('prefetch-nudge') != 'off', switches.get('script-list-nudge') != 'off'
    skill_on = switches.get('skill-nudge') != 'off'
    if not (prefetch_on or toolbox_on or skill_on):
        return
    said = json.load(sys.stdin)
    if not isinstance(said, dict) or said.get('agent_id'):
        return                                  # bad input, or a helper agent: cheap agents are meant to read
    session = re.sub(r'[^A-Za-z0-9_-]', '', str(said.get('session_id') or '')) or 'unknown'
    event = str(said.get('hook_event_name') or '')
    tool = str(said.get('tool_name') or '')
    given = said.get('tool_input') if isinstance(said.get('tool_input'), dict) else {}
    if event not in ('UserPromptSubmit', 'PostToolUse'):
        return
    mark = STORE / f'{session}.json'
    with Lock(mark):                            # read, change and save as one step: hooks run side by side
        notes = step(said, event, tool, given, session, mark, prefetch_on, toolbox_on, skill_on)
    say(event, notes)                           # only once the state is saved: a store that fails says nothing


def step(said, event, tool, given, session, mark, prefetch_on, toolbox_on, skill_on):
    try:
        state = json.loads(mark.read_text(encoding='utf-8'))
        state = state if isinstance(state, dict) else {}
    except Exception:
        state = {}
    taught = list(state.get('skills_told') or [])   # kept for the whole chat, across turns
    if event == 'UserPromptSubmit':
        notes = []
        calls, start = int(state.get('calls') or 0), str(state.get('turn_start') or '')
        have = loads(session, start) if (skill_on and start and calls >= TURN_CALLS) else None
        if have is not None and not have:        # None: the log could not be read, so say nothing
            notes.append(TURN_NOTE.format(n=calls))
        save(mark, {'files': [], 'fetched': False, 'spoke': False, 'the script list': False, 'calls': 0,
                    'turn_start': datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'skills_told': taught})
        return notes
    files, fetched, spoke = list(state.get('files') or []), bool(state.get('fetched')), bool(state.get('spoke'))
    told = bool(state.get('the script list'))
    calls = int(state.get('calls') or 0) + 1
    notes = []
    if tool == 'Write':
        path = str(given.get('file_path') or '')
        answer = said.get('tool_response')         # its own type field, never the file's name or text (review 17, F168)
        made = (answer.get('type') == 'create') if isinstance(answer, dict) else str(answer or '').startswith('File created')
        if toolbox_on and made and SCRIPT_FILE.search(path) and not told:
            told = True
            notes.append(the script list.format(name=os.path.basename(path)))
    elif tool in ('Bash', 'PowerShell'):
        command = str(given.get('command') or '')
        if prefetch_on and PREFETCH.search(command):
            fetched = True
        if skill_on:
            run = {k: v for k, v in skills_run(command).items() if k not in taught}
            have = loads(session) if run else None
            for short, name in (run.items() if have is not None else ()):
                if not loaded(name, have):
                    taught.append(short)
                    notes.append(SKILL_NOTE.format(name=name))
    elif tool == 'Read' and prefetch_on:
        path = str(given.get('file_path') or '')
        key = os.path.normcase(os.path.normpath(path)) if path else ''
        if key and key not in files:
            files.append(key)
    elif tool in ('Grep', 'Glob') and prefetch_on:
        files.append(f'{tool}#{len(files)}')     # each search counts as one
    written, reads = settings()
    speak = prefetch_on and not fetched and not spoke and len(files) >= reads
    save(mark, {'files': files, 'fetched': fetched, 'spoke': spoke or speak, 'the script list': told, 'calls': calls,
                'turn_start': state.get('turn_start') or '', 'skills_told': taught})
    if speak:
        n = WORDS[reads] if reads < len(WORDS) else str(reads)
        folder = login_folder(said)
        # The installed plugin first. The folder written in the json only if no installed one is found and that
        # folder still holds the script. Neither: say so, and name no folder that is not there.
        scripts = installed_scripts(folder) or (written if written and (Path(written) / 'packet.py').is_file() else '')
        notes.append(NOTE.format(n=n, s=scripts) if scripts else MISSING.format(n=n, f=folder.as_posix()))
    return notes


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
