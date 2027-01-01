# Number 4599, as it was. Kept to read, not to run. Names and paths taken out.
"""The agents cap: asks the owner before a big run of bare agents.

the owner picked "A hook checks the cap": a run of agents whose caps add up to more than 5 dollars needs his
typed command, except that his own message asking for the run counts. And: "rules and blocks are something
I dont want unless absolutely necessary". So it never refuses by itself: above the line, and only when his last
message did not ask for the run, it turns the call into a question for him, with the numbers.

PreToolUse for Bash or PowerShell, when the command names run_oneshot.py, run_tool_worker.py, run_chain.py or workflow.py.
The run's cap, from the command:
  run_tool_worker.py  --budget-usd times the folders after --dirs
  run_oneshot.py      --budget-usd times the packets in --packets-dir (counted on disk; --glob, default *.md),
                      or the number of --packet; a folder that cannot be read counts as one. --plan starts no agents.
  run_chain.py run    --cap-usd (default 5); --over-cap-ok counts as over. dry and apply start no agents.
  workflow.py run     --cap-usd, counted only with --execute (Bare Agents 2.5.2). plan, and a run without --execute or
                      --cap-usd, start no agents. The name is common: any other workflow.py is not a launcher.
Every launch in the command is counted and the caps are added up. Launches may be joined by `;`, `&&`, `|` or
a new line: two launches on two lines are two launches (fixed 11 Dec 2026, debt row 2: a new line used to be
read as a space, so only the first launch was counted, with the second one's flags).
A command it cannot parse: nothing said.
The line and the answer: agents-cap.json beside this script, {"cap": 5, "decision": "ask", "words": [...]}.
"decision" may be "ask" or "deny"; anything else is "ask".
His last typed message is read from the end of the chat's log (transcript_path). Only a direct launch instruction
counts. Mentions and questions still prompt. A command counts only in text he typed (B-025), never in a path or file
name, a fenced, quoted or tagged block he pasted, a task notice, a tool result, a hook note or an agent's message.
A row is his only when it is marked so: origin.kind or turnOrigin is "human" (LESSONS.md). No mark: not his.
A helper agent's calls (the input has agent_id) are not checked.
The owner's switch: "agents-cap": "off" in switches.json beside this script. Every failure exits 0 and says nothing.
"""
import json, re, shlex, sys
from pathlib import Path

HERE = Path(__file__).parent
LAUNCHERS = ('run_oneshot.py', 'run_tool_worker.py', 'run_chain.py', 'workflow.py')
LAUNCHER = re.compile(r'(?<![\w.-])(?:run_oneshot|run_tool_worker|run_chain|workflow)\.py\b', re.I)
WORDS = ['bare-agents', 'bare agents', 'bare agent', 'run the agents', 'send the agents', 'doers', 'chain', '/bare-agents']
TAIL = 4_000_000          # how much of the end of the log is read for his last message
CHAIN_CAP = 5.0           # run_chain.py's own --cap-usd default
# Blocks that Claude Code, a hook or another agent puts into a user row: never his words.
NOTES = re.compile(r'<(system-reminder|task-notification|agent-message|teammate-message|cross-session-message|'
                   r'user-prompt-submit-hook|local-command-caveat|local-command-stdout|local-command-stderr|'
                   r'bash-stdout|bash-stderr)\b[^>]*>.*?(?:</\1\s*>|\Z)', re.S)


class Unparsed(Exception):
    pass


def config():
    cap, decision, words = 5.0, 'ask', WORDS
    try:
        d = json.loads((HERE / 'agents-cap.json').read_text(encoding='utf-8-sig'))
    except Exception:
        return cap, decision, words
    if not isinstance(d, dict):
        return cap, decision, words
    try:
        if float(d.get('cap', cap)) >= 0:
            cap = float(d.get('cap', cap))
    except (TypeError, ValueError):
        pass
    if d.get('decision') == 'deny':
        decision = 'deny'
    if isinstance(d.get('words'), list) and all(isinstance(w, str) and w.strip() for w in d['words']):
        words = d['words']
    return cap, decision, words


def options(args, many=('--dirs',), repeat=('--packet',)):
    """--name value or --name=value. A name in `many` takes every word up to the next --option.
    A name in `repeat` gathers a list. Flags with no value come back as True."""
    got, i = {}, 0
    while i < len(args):
        word = args[i]
        i += 1
        if not word.startswith('--'):
            got.setdefault('', []).append(word)
            continue
        name, eq, value = word.partition('=')
        if name in many:
            vals = [value] if eq else []
            while i < len(args) and not args[i].startswith('--'):
                vals.append(args[i]); i += 1
            got[name] = vals
        elif eq:
            got.setdefault(name, []).append(value) if name in repeat else got.__setitem__(name, value)
        elif i < len(args) and not args[i].startswith('--'):
            got.setdefault(name, []).append(args[i]) if name in repeat else got.__setitem__(name, args[i])
            i += 1
        else:
            got[name] = True
    return got


def money(value):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise Unparsed()
    if n < 0 or n != n:
        raise Unparsed()
    return n


def statements(text):
    """The command cut into statements: at a new line, `;`, `&` or `|` that is outside quotes.
    A new line inside quotes (a prompt of several lines) stays in its statement. A `#` comment ends at the end of
    its own line, so it never hides the line after it. Quotes left open: Unparsed."""
    out, cur, quote, i = [], [], '', 0
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == '\\' and quote == '"' and text[i + 1:i + 2] == '"':
                cur.append(text[i:i + 2]); i += 2           # an escaped quote inside double quotes
                continue
            if ch == quote:
                quote = ''
            cur.append(ch); i += 1
        elif ch == '\\' and text[i + 1:i + 2] in ('"', "'"):
            cur.append(text[i:i + 2]); i += 2               # an escaped quote outside quotes
        elif ch in '"\'':
            quote = ch
            cur.append(ch); i += 1
        elif ch == '#' and (not cur or cur[-1][-1:].isspace()):
            while i < len(text) and text[i] != '\n':        # a comment: skip to the end of this line only
                i += 1
        elif ch in ';&|\n':
            out.append(''.join(cur)); cur = []; i += 1
        else:
            cur.append(ch); i += 1
    if quote:
        raise Unparsed()
    out.append(''.join(cur))
    return out


def runs(command, cwd, tool=''):
    """Each launch in the command: (launcher, agents or None, cap, model or None, over-cap-ok).
    `tool` is Bash or PowerShell when known: it says which character continues a line."""
    text = command.replace('\r\n', '\n').replace('\r', '\n')
    # A continued line is one statement: a backslash at the end of a line in Bash, a backtick in PowerShell.
    # With the tool not known, both count.
    marks = {'Bash': r'\\', 'PowerShell': '`'}.get(tool, r'\\`')
    text = re.sub('[' + marks + r']\n', ' ', text)
    text = re.sub(r'\\(?!["\'])', '/', text)               # Windows paths: keep backslashes from being eaten
    found = []
    for part in statements(text):                          # a new line ends a statement, as `;` does
        try:
            words = shlex.split(part, posix=True)
        except ValueError:
            raise Unparsed()
        for i, x in enumerate(words):
            name = x.replace('\\', '/').rsplit('/', 1)[-1].lower()
            if name in LAUNCHERS:
                found.append(one(name, words[i + 1:], cwd))
                break
    return found


def one(name, args, cwd):
    if name == 'workflow.py':
        o = options(args)
        if (o.get('') or [''])[0] != 'run' or '--execute' not in o or '--cap-usd' not in o:
            return None                                     # plan, a run that will not start, or another tool's workflow.py
        return name, None, money(o['--cap-usd']), None, False
    if name == 'run_chain.py':
        o = options(args)
        if (o.get('') or [''])[0] != 'run':
            return None                                     # dry and apply start no agents
        cap = money(o['--cap-usd']) if '--cap-usd' in o else CHAIN_CAP
        return name, None, cap, None, o.get('--over-cap-ok') is True
    o = options(args)
    if name == 'run_oneshot.py' and '--plan' in o:
        return None                                         # a free plan: it starts no agents
    if '--budget-usd' not in o:
        raise Unparsed()                                    # required by both launchers: no default to fall back on
    each = money(o['--budget-usd'])
    model = o.get('--model') if isinstance(o.get('--model'), str) else None
    if name == 'run_tool_worker.py':
        dirs = o.get('--dirs')
        if not isinstance(dirs, list) or not dirs:
            raise Unparsed()
        n = len(dirs)
    elif isinstance(o.get('--packets-dir'), str):
        folder = Path(o['--packets-dir'])
        if not folder.is_absolute():
            folder = Path(cwd or '.') / folder
        glob = o.get('--glob') if isinstance(o.get('--glob'), str) else '*.md'
        try:
            n = sum(1 for p in folder.glob(glob) if p.is_file())
            if not folder.is_dir():
                n = 1
        except Exception:
            n = 1
    else:
        n = max(1, len(o.get('--packet') or []) if isinstance(o.get('--packet'), list) else 1)
    return name, n, each * n, model, False


def typed(text):
    """The message without what he pasted into it: fenced, tagged and quoted blocks. A slash command he typed is
    logged in command tags: its name and arguments stay."""
    text = re.sub(r'<command-message>.*?</command-message>|</?command-(?:name|args)>', ' ', text, flags=re.S)
    text = re.sub(r'(```|~~~).*?(?:\1|\Z)', ' ', text, flags=re.S)
    text = re.sub(r'<([A-Za-z][\w:-]*)(?:\s[^<>]*)?>.*?</\1\s*>', ' ', text, flags=re.S)
    return re.sub(r'(?m)^[ \t]*>.*$', ' ', text)


def last_message(transcript):
    """His last typed message, from the end of the chat's log. '' when there is none to read."""
    if not transcript:
        return ''
    try:
        with open(transcript, 'rb') as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - TAIL))
            tail = f.read().decode('utf-8', errors='replace')
    except OSError:
        return ''
    for line in reversed(tail.splitlines()):
        if '"user"' not in line:
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if not isinstance(row, dict) or row.get('type') != 'user' or row.get('isMeta') or row.get('isSidechain'):
            continue
        origin = row.get('origin')
        kind = (origin.get('kind') if isinstance(origin, dict) else None) or row.get('turnOrigin')
        if row.get('isCompactSummary') or kind != 'human':
            continue                                        # a summary, a task notice, another agent, no mark
        content = (row.get('message') or {}).get('content')
        if isinstance(content, list):
            if any(isinstance(b, dict) and b.get('type') == 'tool_result' for b in content):
                continue                                    # a tool result, not his words
            content = '\n'.join(str(b.get('text') or '') for b in content if isinstance(b, dict) and b.get('type') == 'text')
        if isinstance(content, str):
            own = NOTES.sub(' ', content)
            if own.strip():                                 # nothing but notes: not a message of his
                return typed(own)
    return ''


def asked_for(message, words):
    """Accept a whole launch request. Let the normal approval question handle ambiguity."""
    text = ' '.join(message.casefold().split()).rstrip('.!:')
    text = re.sub(r'^(?:ok,? |please |/[\w-]+ )', '', text)
    text = re.sub(r' (?:please|now|for this|on this)$', '', text)
    # The named Claude route qualifies an otherwise exact, direct request.
    # Do not strip costs, conditions, questions, denials or quoted instructions.
    text = re.sub(r'(?<=bare agents) (?:via|through) claude$|(?<=bare-agents) (?:via|through) claude$', '', text)
    enabled = {w.strip().casefold() for w in words}
    if text == '/bare-agents:bare-agents':
        text = '/bare-agents'
    if text in enabled and text not in {'bare agents', 'bare agent', 'bare-agents', 'doers', 'chain'}:
        return True
    direct = re.fullmatch(r'(?:use|fire|run|start|send|launch|go ahead with) (?:the )?(.+)', text)
    return bool(direct and direct.group(1) in enabled)


def amount(n):
    return f'{n:.2f}'.rstrip('0').rstrip('.') if n == int(n) else f'{n:.2f}'


def reason(found, total, line, decision):
    agents = sum(f[1] for f in found if f[1] is not None)
    models = sorted({f[3] for f in found if f[3]})
    chain = any(f[0] == 'run_chain.py' for f in found)
    over_ok = any(f[4] for f in found)
    who = []
    if agents:
        who.append(f'{agents} agent{"s" if agents != 1 else ""}' + (f' ({", ".join(models)})' if models else ''))
    if chain:
        who.append('a chain run (its agents and models are set in its config)')
    if any(f[0] == 'workflow.py' for f in found):
        who.append('a workflow job (its agents and models are set in its JOB.json)')
    text = f'This launch needs approval under the configured check: {" and ".join(who)}, up to {total:.2f} dollars in all. The approval line is {amount(line)} dollars. This is a per-launch limit, not the remaining job budget.'
    if over_ok:
        text += ' The chain has --over-cap-ok, so it may start even when its plan is over its own cap.'
    if decision == 'ask':
        text += ' You can approve it here, or type the command yourself.'
    else:
        text += ' Not started. Ask the owner: he can type the command himself, or ask for the run in his own words.'
    return text


def main():
    try:
        if json.loads((HERE / 'switches.json').read_text(encoding='utf-8-sig')).get('agents-cap') == 'off':
            return
    except Exception:
        pass
    said = json.load(sys.stdin)
    if not isinstance(said, dict) or said.get('agent_id'):
        return                                              # bad input, or a helper agent
    if said.get('hook_event_name') != 'PreToolUse' or said.get('tool_name') not in ('Bash', 'PowerShell'):
        return
    given = said.get('tool_input') if isinstance(said.get('tool_input'), dict) else {}
    command = str(given.get('command') or '')
    if not LAUNCHER.search(command):
        return
    try:
        found = [f for f in runs(command, said.get('cwd'), said.get('tool_name')) if f]
    except Unparsed:
        return
    if not found:
        return
    line, decision, words = config()
    total = sum(f[2] for f in found)
    if total <= line and not any(f[4] for f in found):
        return
    if asked_for(last_message(said.get('transcript_path')), words):
        return                                              # he asked for this run
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': decision,
                                             'permissionDecisionReason': reason(found, total, line, decision)}}))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
