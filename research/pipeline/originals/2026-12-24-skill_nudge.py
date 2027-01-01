# Number 4613, as it was. Kept to read, not to run. Names and paths taken out.
"""The skill nudge: a note when a chat runs a skill's script without having loaded the skill.

the owner, 12 Dec 2026: "Yes, build it", after "you never use any skills". Claude ran the scripts of Prefetch and Bare
Agents by path, so the steps and checks on their pages were skipped.
On PostToolUse for a Bash or PowerShell command that names a scripts folder (the "if" filter in settings.json, so other
calls cost nothing): when the command runs a script from `skills/<name>/scripts/` and this chat has not loaded that
skill, 1 note, once per skill per chat. "Loaded" is read from the skill log (skill_log.py: SKILL_LOG_FILE, else "log" in
skill-log.json beside this script), whether the Skill tool loaded it or he typed /name. A helper agent gets no note.
What was said is kept as 1 empty file per chat and skill in the store (SKILL_NUDGE_STORE overrides the place).
Off: "skill-nudge": "off" in switches.json beside this script. It never blocks, and every failure exits 0 and says nothing.
Until 24 Dec 2026 this was half of prefetch-nudge.py. The other half suggested Prefetch after 3 reads. the owner's word chats
followed it 0 times in 29 and it was switched off, but it still started on every read, search, command and message.
"""
import json, os, re, sys, tempfile
from pathlib import Path

HERE = Path(__file__).parent
STORE = Path(os.environ.get('SKILL_NUDGE_STORE') or Path(tempfile.gettempdir()) / 'claude-skill-nudge')
SKILL_DIR = re.compile(r'[\\/]skills[\\/]([A-Za-z0-9._-]+)[\\/]scripts(?=[\\/"\'\s;]|$)', re.I)
SKILL_HOME = re.compile(r'[\\/]\.claude[^\\/]*[\\/](?:skills|plugins)[\\/]|[\\/]Claude-Data[\\/]', re.I)
PLUGIN_OF = re.compile(r'[\\/]plugins[\\/]cache[\\/][^\\/]+[\\/]([^\\/]+)[\\/][^\\/]+[\\/]skills[\\/]', re.I)
RUNNER = re.compile(r'(?<![\w.-])(?:python3?|py|bash|sh|node|pwsh|powershell|uv)(?:\.exe)?(?=[\s"\']|$)', re.I)
SKILL_LOG_DEFAULT = '[folder]/skill-loads.tsv'
SKILL_NOTE = '''A script from {name} ran without a matching skill load. Check its relevant steps with the Skill tool if needed.'''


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


def loads(session):
    """Look up skills for this chat only when a command actually refers to a skill."""
    out = set()
    try:
        with open(skill_log(), encoding='utf-8', errors='replace') as fh:
            for line in fh:
                f = line.rstrip('\n').split('\t')
                if len(f) >= 4 and f[2] == session:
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


def first_time(session, short):
    """True for the first hook to say this in this chat. Only 1 process can make the file, so 2 at once say it once."""
    STORE.mkdir(parents=True, exist_ok=True)
    try:
        open(STORE / f'{session}-{re.sub(r"[^a-z0-9._-]", "", short)}', 'x').close()
        return True
    except FileExistsError:
        return False


def main():
    try:
        if json.loads((HERE / 'switches.json').read_text(encoding='utf-8-sig')).get('skill-nudge') == 'off':
            return
    except Exception:
        pass                                    # no switches file, or one that cannot be read: on
    said = json.load(sys.stdin)
    if said.get('agent_id') or said.get('tool_name') not in ('Bash', 'PowerShell'):
        return
    run = skills_run(str(said['tool_input'].get('command') or ''))
    session = re.sub(r'[^A-Za-z0-9_-]', '', str(said.get('session_id') or '')) or 'unknown'
    have = loads(session) if run else None
    if have is None:
        return
    notes = [SKILL_NOTE.format(name=name) for short, name in run.items() if not loaded(name, have) and first_time(session, short)]
    if notes:
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': '\n\n'.join(notes)}}))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
