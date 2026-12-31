#!/usr/bin/env python3
"""Check which model and effort each worker of a Claude Code workflow run asked for against what served it.

  verify_run.py RUN_FOLDER [--require PHASE=MODEL[:EFFORT] ...] [--shard FOLDER [--tests FILE] [--steps N]]

RUN_FOLDER is the run's transcript folder, .../subagents/workflows/wf_xxxxxxxx-xxx. Three kinds of file are read:
agent-*.meta.json (what was asked for), agent-*.jsonl (what served each request) and journal.jsonl (which workers
started). One line is printed for each worker.

Without --require each worker is held to the model in its own meta file, and to the effort there if it holds one.
With --require each worker is also held to the rule for its phase. A phase with no rule, or a rule with no worker, then
fails. PHASE * covers every phase without a rule of its own. MODEL is a family such as sonnet, or a full model name.
  --require "Build=sonnet:high" --require "Final review=opus" --require "*=:medium"

--shard also checks a folder of results the run handed back:
  - TESTS.md in it (or --tests FILE, relative to the folder) must hold a test table: a markdown table whose header names
    a sha256, hash or digest column. A table with a result column and a command or output column is a test table too.
  - Every line that pairs a file name with a sha256 is hashed again and compared. A hash belongs to the nearest file
    name to its left on the line, or with none there, to the nearest on its right. Names are read from the folder,
    or from the folder TESTS.md is in. A name with spaces needs backticks or an absolute path.
  - These fail: NO HASH WAS CHECKED (no line holds a file and its right hash), MISMATCH, MISSING (no such file), SHORT HASH (under 64 characters), NO HASH or NO OUTPUT FILE (a PASS or
    FAIL row without one), OUTSIDE THE SHARD (such a file is not read) and NO TEST TABLE.
  - A line with a hash and no file name is counted as not checkable. A file TESTS.md never names is not seen.
  - --steps N also reads STATE.log in the folder. It must hold "step <n> <name> | <time> | <path of main file>" for
    each step from 1 to N, and each main file must exist inside the folder.

Exit 0 when everything checked matches, 1 when anything is a mismatch or missing, 2 on bad usage. It only reads, and it
never prints message text from the transcripts.
"""
from __future__ import annotations

import argparse
import collections
import glob
import hashlib
import json
import os
import re
import sys

EFFORTS = ("low", "medium", "high", "xhigh", "max")
SYNTHETIC = "<synthetic>"  # the CLI's own message in place of an answer: no model served it

# A STATE.log line: "step 3 build | <time> | <path of main file>"
STATE_LINE = re.compile(r"^\s*step\s+([1-9][0-9]{0,3})\b[^|]*\|[^|]*\|\s*(\S.*)", re.IGNORECASE)
# A hash in a TESTS.md line: 12 to 64 hex characters standing alone (a prefix may end in "..." or an ellipsis)
HASH_TOKEN = re.compile(r"(?<![0-9a-fA-F])([0-9a-fA-F]{12,64})(?![0-9a-fA-F])")


def plain(value, limit: int = 120) -> str:
    """Text from a record on one line: control characters escaped, long text cut."""
    text = "".join(c if c.isprintable() else ascii(c)[1:-1] for c in str(value))
    return text if len(text) <= limit else text[: limit - 3] + "..."


def model_name(name: str) -> str:
    """A model name without the parts that do not change which model it is: [1m], a provider's prefix and version, a date."""
    name = re.sub(r"\[[^\]]*\]$", "", name.strip().lower())
    name = re.sub(r"^.*?(?=claude-)", "", name)
    name = re.sub(r"-v\d+(:\d+)?$", "", name)
    return re.sub(r"[-@]20\d{6}$", "", name)


def same_model(asked: str, served: str) -> bool:
    """A family name (sonnet) matches any model of that family. Any other name must be the same whole name."""
    asked, served = model_name(asked), model_name(served)
    if re.fullmatch(r"[a-z]+", asked) and asked != "claude":  # "claude" is in every name, so it would check nothing
        return asked in served.split("-")
    return bool(asked) and asked == served


def rule(text: str) -> tuple[str, str, str]:
    """(phase, model or "", effort or "") from PHASE=MODEL[:EFFORT]."""
    phase, _, want = (part.strip() for part in text.rpartition("="))
    model, effort = re.fullmatch(r"(.*?)(?::([A-Za-z]+))?", want).groups()  # digits after a colon belong to the name: -v1:0
    if not phase or not want or model.endswith(":"):
        raise argparse.ArgumentTypeError(f"{text!r} is not PHASE=MODEL[:EFFORT]")
    if effort and effort not in EFFORTS:
        raise argparse.ArgumentTypeError(f"{text!r}: the effort is one of {', '.join(EFFORTS)}")
    return phase, model, effort or ""


def json_lines(path: str):
    """Every JSON object in a .jsonl file. A line that is cut short or is not an object is passed over."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                record = json.loads(line)
            except (ValueError, RecursionError):
                continue
            if isinstance(record, dict):
                yield record


def read_lines(path: str) -> list:
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        return fh.read().split("\n")


def served_by(path: str) -> tuple[collections.Counter, collections.Counter, int, int]:
    """(records by serving model, records by effort, answers with no effort, the CLI's own messages) in a transcript."""
    served, efforts, bare, own = collections.Counter(), collections.Counter(), 0, 0
    for record in json_lines(path):
        message = record.get("message")
        if record.get("type") == "assistant" and isinstance(message, dict) and isinstance(message.get("model"), str):
            if message["model"] == SYNTHETIC:
                own += 1
                continue
            served[message["model"]] += 1
            bare += not any(isinstance(record.get(k), str) for k in ("effort", "perTurnEffort"))
        # One count for each record, or two when its two effort fields differ.
        efforts.update({record[k] for k in ("effort", "perTurnEffort") if isinstance(record.get(k), str)})
    return served, efforts, bare, own


def tally(counter: collections.Counter) -> str:
    return ", ".join(f"{plain(name)} x{count}" for name, count in counter.most_common()) or "none on record"


def never_recorded(folder: str, recorded: set) -> tuple[list, int]:
    """From journal.jsonl: (workers that started and have no record, earlier starts that were run again)."""
    path = os.path.join(folder, "journal.jsonl")
    if not os.path.isfile(path):
        print("There is no journal.jsonl here, so a worker that left no files would not be noticed.")
        return [], 0
    starts = collections.defaultdict(list)  # one step of the script -> every worker started for it, in order
    for record in json_lines(path):
        if record.get("type") == "started" and isinstance(record.get("agentId"), str):
            starts[str(record.get("key") or record["agentId"])].append(record["agentId"])
    lost, again = [], 0
    for agents in starts.values():
        gone = [a for a in dict.fromkeys(agents) if a not in recorded]
        if any(a in recorded for a in agents):
            again += len(gone)
        else:
            lost += gone
    return lost, again


def check_models(folder: str, rules: dict) -> int:
    pattern = os.path.join(glob.escape(folder), "agent-*")
    metas = sorted(glob.glob(pattern + ".meta.json"))
    if not metas:
        print("NO RECEIPTS: no agent-*.meta.json in", plain(folder, 400))
        return 1
    bad = efforts_asked = unchecked = 0
    phases = set()
    recorded = {os.path.basename(p)[len("agent-"):-len(".meta.json")] for p in metas}
    for path in metas:
        name = os.path.basename(path)[: -len(".meta.json")]
        try:
            if not os.path.isfile(path):  # opening a named pipe would hang
                raise ValueError("not an ordinary file")
            with open(path, encoding="utf-8") as fh:
                meta = json.load(fh)
            if not isinstance(meta, dict):
                raise ValueError("not a JSON object")
        except (OSError, ValueError, RecursionError):
            print(f"{plain(name)}  -> UNREADABLE META FILE")
            bad += 1
            continue
        phase = str(meta.get("workflowPhase") or "?")
        phases.add(phase)
        asked = meta.get("model") if isinstance(meta.get("model"), str) else ""
        effort = meta.get("effort") if isinstance(meta.get("effort"), str) else ""
        efforts_asked += bool(effort)
        want = rules.get(phase, rules.get("*"))
        transcript = path[: -len(".meta.json")] + ".jsonl"
        unreadable = False
        try:
            served, efforts, bare, own = served_by(transcript) if os.path.isfile(transcript) else ({}, {}, 0, 0)
        except OSError:
            served, efforts, bare, own, unreadable = {}, {}, 0, 0, True
        models = [m for m in (asked, want[0] if want else "") if m]
        levels = [e for e in (effort, want[1] if want else "") if e]
        unchecked += not levels
        if unreadable:
            verdict = "UNREADABLE TRANSCRIPT"
        elif rules and not want:
            verdict = "NO RULE FOR THIS PHASE"
        elif not served or (levels and (bare or not efforts)):
            verdict = "RECEIPT MISSING"
        elif not models:
            verdict = "NO MODEL ASKED ON RECORD"
        elif all(same_model(m, s) for m in models for s in served) and all(set(efforts) == {e} for e in levels):
            verdict = "MATCH"
        else:
            verdict = "MISMATCH"
        bad += verdict != "MATCH"
        ask = plain(asked or "?") + (" (inherited, not named)" if meta.get("modelNotNamed") is True else "")
        ask += f" effort {plain(effort)}" if effort else ""
        rule_text = f"  required={want[0] or 'any'}:{want[1] or 'any'}" if want else ""
        print(f"{plain(meta.get('description') or name):22} phase={plain(phase)}  asked={ask}{rule_text}  "
              f"served={tally(collections.Counter(served))}  effort={tally(collections.Counter(efforts))}"
              + (f"  ({own} CLI message{'s' if own > 1 else ''}, no model)" if own else "") + f"  -> {verdict}")
    for path in sorted(glob.glob(pattern + ".jsonl")):
        name = os.path.basename(path)[: -len(".jsonl")]
        if name[len("agent-"):] not in recorded:
            recorded.add(name[len("agent-"):])
            print(f"{plain(name)}  -> NO META FILE")
            bad += 1
    try:
        lost, again = never_recorded(folder, recorded)
    except OSError:
        print("journal.jsonl CANNOT BE READ")
        lost, again = [], 0
        bad += 1
    if lost:
        print("STARTED WITH NO RECORD:", ", ".join("agent-" + plain(a) for a in lost))
    if again:
        print(f"{again} earlier start{'s have' if again > 1 else ' has'} no record and {'were' if again > 1 else 'was'} run again.")
    unused = [p for p in rules if p != "*" and p not in phases]
    if unused:
        print("PHASES WITH NO WORKER ON RECORD:", ", ".join(plain(p) for p in unused))
    if unchecked:
        print(f"effort asked is on record for {efforts_asked} of {len(metas)} workers. Effort is shown but not checked for "
              f"{unchecked} of {len(metas)} workers: name it with --require.")
    ok = not (bad or lost or unused)
    print("RECEIPTS", "ALL MATCH" if ok else "NOT ALL MATCH")
    return 0 if ok else 1


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hash_is(path: str, want: str) -> bool:
    try:
        return sha256_of(path) == want
    except OSError:  # it cannot be read, so nothing shows that it is the same file
        return False


def resolve(token, base_dirs):
    """The file a token names, looked for in each base folder in turn, or None."""
    token = token.strip().strip("'\"").rstrip(".,;:)")
    if not token or len(token) > 400:
        return None
    candidates = [token] if os.path.isabs(token) else [os.path.join(b, token) for b in base_dirs]
    for c in candidates:
        c = os.path.normpath(c)
        if os.path.isfile(c):
            return c
    return None


SHORT_HEX = re.compile(r"(?<![0-9a-fA-F])([0-9a-fA-F]{6,11})(?![0-9a-fA-F])")
TICKS = re.compile(r"`([^`]+)`")
PURE_HASH = re.compile(r"\s*[0-9a-fA-F]{6,64}(\.\.\.|…)?\s*")
ABS_START = re.compile(r"([A-Za-z]:[/\\]|/|\.{1,2}[/\\]|~[/\\])")
EXT_END = re.compile(r"\.[A-Za-z]\w*$")
# A short hash written straight after a file name: same cell ("`a.txt` 1a2b3c4d5e", "a.txt: `1a2b3c4d5e`"),
# or the whole of the next table cell.
ADJ_SHORT = re.compile(r"^`?[ \t:=,]*(?:\|[ \t]*)?`?([0-9a-fA-F]{6,11})(?:\.\.\.|…)?`?[ \t]*(?:\||$|[,;])")


def clean(text):
    return text.strip().strip("'\"").rstrip(".,;:)").lstrip("(")


def path_like(text, from_backticks):
    """A token names a file when it holds a slash or ends in a file extension (bare tokens need both). A token
    with spaces names a file only when it is an absolute (or ./) path ending in an extension, with no option
    flag or quotation mark in it: a command line in backticks is not a path. A hash, an exit code or a
    version number is not a path."""
    text = clean(text)
    if not text or PURE_HASH.fullmatch(text):
        return False
    slash = "/" in text or "\\" in text
    ext = bool(EXT_END.search(text))
    if re.search(r"\s", text):
        first = text.split()[0]
        return (from_backticks and (bool(ABS_START.match(text)) or "/" in first or "\\" in first) and ext
                and not re.search(r"\s-{1,2}[A-Za-z]", text) and not re.search(r"[\"'<>|]", text))
    return (slash or ext) if from_backticks else (slash and ext)


def cell_spans(line):
    """The table cells of a line as (start, end) spans, splitting on | outside a pair of backticks and not after a
    backslash. The last cell needs no closing |. A line that is not a table row is one cell."""
    end = len(line.rstrip())
    if not line.lstrip().startswith("|"):
        return [(0, end)]
    masked = TICKS.sub(lambda m: " " * len(m.group(0)), line)
    cuts = [m.start() for m in re.finditer(r"(?<!\\)\|", masked)]
    if cuts[-1] < end - 1:
        cuts.append(end)
    return [(a + 1, b) for a, b in zip(cuts, cuts[1:])]


def path_tokens(line, bases):
    """Every token on the line that names a file: [(start, end, text, file or None)]."""
    found = []
    for m in TICKS.finditer(line):
        if path_like(m.group(1), True):
            text = clean(m.group(1))
            found.append((m.start(), m.end(), text, resolve(text, bases)))
    blank = TICKS.sub(lambda m: " " * len(m.group(0)), line)  # bare text only
    for cs, ce in cell_spans(blank):
        words = [(w.start() + cs, w.end() + cs, w.group(0)) for w in re.finditer(r"\S+", blank[cs:ce])]
        last = -1  # index of the last word already used by a path
        for i, (ws, we, wt) in enumerate(words):
            if not path_like(wt, False):
                continue
            starts = [j for j in range(last + 1, i + 1) if ABS_START.match(clean(words[j][2]) or words[j][2])]
            best = None
            for j in starts:  # the longest span from an absolute start that names a real file
                text = clean(blank[words[j][0]:we])
                f = resolve(text, bases)
                if f:
                    best = (words[j][0], text, f)
                    break
            if best is None:
                j = starts[0] if starts else i
                text = clean(blank[words[j][0]:we])
                best = (words[j][0], text, resolve(text, bases))
            found.append((best[0], we, best[1], best[2]))
            last = i
    found.sort()
    return found


def hash_tokens(line, paths):
    """Hashes of 12 to 64 hex characters, outside file names and outside backticked commands."""
    skip = [(s, e) for s, e, _, _ in paths]
    skip += [m.span() for m in TICKS.finditer(line) if not PURE_HASH.fullmatch(m.group(1))]
    return [(m.start(), m.group(1).lower()) for m in HASH_TOKEN.finditer(line)
            if not any(s <= m.start() < e for s, e in skip)]


def pair_hashes(paths, hashes):
    """Pair each hash with one file name on the same line: the nearest to its left, or, with nothing to its
    left, the nearest to its right. Returns [] when there is no file name (prose; "not checkable"), else
    [(token, file or None, hash), ...]. Every pair must match, so one good file cannot cover for a changed or
    missing one."""
    if not paths:
        return []
    pairs = []
    for pos, h in hashes:
        left = [p for p in paths if p[0] < pos]
        tok = left[-1] if left else next(p for p in paths if p[0] > pos)
        pairs.append((tok[2], tok[3], h))
    return pairs


def short_hashes(line, paths, hash_cells):
    """Hex runs of 6 to 11 characters that stand for a hash: in the test table's hash column, or written
    straight after a file name. A commit id in prose away from a file name is not counted."""
    skip = [(s, e) for s, e, _, _ in paths]
    cut = []
    for cs, ce in hash_cells:
        for m in SHORT_HEX.finditer(line, cs, ce):
            if not any(s <= m.start() < e for s, e in skip):
                cut.append((m.start(), m.group(1)))
    for _, pe, _, _ in paths:
        m = ADJ_SHORT.match(line[pe:])
        if m:
            cut.append((pe + m.start(1), m.group(1)))
    return [h for _, h in sorted(set(cut))]


# A result cell (PASS, **Passed**, a tick mark and FAIL ...) and a result column header ("result", "result on ...")
RESULT_CELL = re.compile(r"(?i)[^\w./-]*(pass(ed)?|fail(ed)?)\b")
RESULT_HEAD = re.compile(r"result")


def is_row(line):
    return line.lstrip().startswith("|")


def is_sep(line):
    return "---" in line and not line.strip("|:- \t\r\n")


def check_steps(shard, inside, count):
    """STATE.log: one line for each step from 1 to count, each naming a main file inside the shard folder."""
    state = os.path.join(shard, "STATE.log")
    if not os.path.isfile(state):
        print("STATE.log MISSING")
        return 1
    steps = {}
    try:
        lines = read_lines(state)
    except OSError:
        print("STATE.log CANNOT BE READ")
        return 1
    for line in lines:
        m = STATE_LINE.match(line)
        if m:
            steps[int(m.group(1))] = m.group(2).rstrip()
    bad = 0
    for n in range(1, count + 1):
        if n not in steps:
            print(f"STEP {n}: no line in STATE.log (expected: step {n} <name> | <time> | <path of main file>)")
            bad += 1
            continue
        main_file = resolve(steps[n], [shard])
        good = bool(main_file) and inside(main_file)
        word = "main file present" if good else ("MAIN FILE OUTSIDE THE SHARD FOLDER" if main_file else "MAIN FILE MISSING")
        print(f"STEP {n}: {word}  {plain(steps[n], 400)}")
        bad += not good
    return bad


def check_shard(shard, tests_file, step_count):
    if not os.path.isdir(shard):  # asked before normpath, which turns an empty name into the current folder
        print("SHARD FOLDER MISSING:", plain(shard, 400) or "(an empty name)")
        return 1
    shard = os.path.normpath(shard)
    root = os.path.normcase(os.path.realpath(shard)).rstrip(os.sep) + os.sep

    def inside(path):
        return os.path.normcase(os.path.realpath(path)).startswith(root)

    bad = check_steps(shard, inside, step_count) if step_count else 0
    tests = os.path.join(shard, tests_file)
    if not os.path.isfile(tests):
        print(f"{plain(tests_file, 400)} MISSING")
        print("SHARD NOT ALL MATCH")
        return 1
    where = plain(os.path.basename(tests))
    bases = [shard, os.path.dirname(tests)]
    try:
        lines = read_lines(tests)
    except OSError:
        print(f"{where} CANNOT BE READ")
        print("SHARD NOT ALL MATCH")
        return 1
    count = collections.Counter()
    hash_cols = []  # column numbers of the hash columns while inside a test table
    test_table = False  # inside a table with a hash column, or a result column and a command or output column
    tables = 0
    for n, line in enumerate(lines, 1):
        if is_row(line) and n < len(lines) and is_sep(lines[n]):  # a table header
            heads = [line[s:e].strip().lower() for s, e in cell_spans(line)]
            hash_cols = [i for i, h in enumerate(heads) if re.search(r"sha|hash|digest", h)]
            test_table = bool(hash_cols) or (any(RESULT_HEAD.match(h) for h in heads)
                                             and any(re.search(r"command|output", h) for h in heads))
            tables += bool(hash_cols)
            continue
        if not is_row(line):
            hash_cols, test_table = [], False
        if is_sep(line):
            continue
        cells = cell_spans(line)
        paths = path_tokens(line, bases)
        hashes = hash_tokens(line, paths)
        cut = short_hashes(line, paths, [cells[i] for i in hash_cols if i < len(cells)])
        test_row = (test_table and is_row(line)
                    and any(RESULT_CELL.match(line[s:e]) for s, e in cells))
        pairs = pair_hashes(paths, hashes)
        cut += [h for _, _, h in pairs if len(h) < 64]
        whole = [p for p in pairs if len(p[2]) == 64]
        gone = [tok for tok, f, _ in whole if f is None]
        away = [f for _, f, _ in whole if f is not None and not inside(f)]
        wrong = [f for _, f, h in whole if f is not None and f not in away and not hash_is(f, h)]
        problems = []
        if cut:
            problems.append(("short", f"SHORT HASH {', '.join(cut)} (cut short; cannot be checked; write the full 64)"))
        if test_row and not hashes and not cut:
            problems.append(("nohash", "NO HASH  a PASS or FAIL row of the test table carries no sha256"))
        if test_row and hashes and not pairs:
            problems.append(("nofile", "NO OUTPUT FILE  a PASS or FAIL row carries a hash but names no output file"))
        if gone:
            problems.append(("missing", f"MISSING  {', '.join(gone)} (named with a hash, no such file)"))
        if away:
            problems.append(("outside", f"OUTSIDE THE SHARD  {', '.join(away)} (a hashed file must lie in the shard folder)"))
        if wrong:
            problems.append(("mismatch", f"MISMATCH  file(s) {', '.join(os.path.relpath(f, shard) for f in wrong)}"))
        for kind, text in problems:
            count[kind] += 1
            print(f"{where} line {n}: {plain(text, 2000)}")
        if hashes and not problems:
            count["match" if pairs else "uncheckable"] += 1
    if not tables:
        print(f"{where}: NO TEST TABLE (no table whose header names a sha256 column)")
        bad += 1
    elif not count["match"]:
        print(f"{where}: NO HASH WAS CHECKED AND FOUND RIGHT")
        bad += 1
    print(f"TEST RECEIPTS: {count['match']} match, {count['mismatch']} mismatch, {count['missing']} missing, "
          f"{count['short']} short hash, {count['uncheckable']} line{'' if count['uncheckable'] == 1 else 's'} with a hash but "
          f"no file named (not checkable), {count['nohash']} PASS or FAIL rows with no hash, "
          f"{count['nofile']} PASS or FAIL rows with no output file, {count['outside']} outside the shard")
    bad += sum(n for kind, n in count.items() if kind not in ("match", "uncheckable"))
    print("SHARD", "ALL MATCH" if not bad else "NOT ALL MATCH")
    return 0 if not bad else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run", metavar="RUN_FOLDER", help="the run's transcript folder, wf_xxxxxxxx-xxx")
    ap.add_argument("--require", action="append", type=rule, default=[], metavar="PHASE=MODEL[:EFFORT]",
                    help="what a phase must have run on; repeat for each phase, * for every other one")
    ap.add_argument("--shard", metavar="FOLDER", help="also hash the files this folder's TESTS.md names")
    ap.add_argument("--tests", metavar="FILE", help="with --shard: the test record, relative to the folder (default TESTS.md)")
    ap.add_argument("--steps", type=int, metavar="N", help="with --shard: also check STATE.log for steps 1 to N")
    a = ap.parse_args(argv)
    if not os.path.isdir(a.run):
        ap.error(f"no such folder: {a.run}")
    if a.shard is None and (a.tests is not None or a.steps is not None):
        ap.error("--tests and --steps go with --shard")
    if a.steps is not None and not 1 <= a.steps <= 9999:
        ap.error("--steps is a whole number from 1 to 9999")
    rules = {phase: (model, effort) for phase, model, effort in a.require}
    if len(rules) != len(a.require):
        ap.error("--require names the same phase twice")
    if hasattr(sys.stdout, "reconfigure"):  # a character outside a Windows code page must not stop the report
        sys.stdout.reconfigure(errors="backslashreplace")
    code = check_models(a.run, rules)
    if a.shard is not None:
        code = max(code, check_shard(a.shard, a.tests or "TESTS.md", a.steps))
    return code


if __name__ == "__main__":
    sys.exit(main())
