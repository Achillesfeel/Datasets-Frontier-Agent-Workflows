#!/usr/bin/env python3
"""Keep a Playbook: one dated line per run that proved useful, read when planning the next wave.

The Playbook is the user's own run history, so it lives outside the plugin and outside any Git checkout. `add`
refuses a path inside either unless --allow-inside is given. Nothing here calls a model or starts an agent.

Usage:
  playbook.py add --file PLAYBOOK.md --from-results OUT_DIR/results.jsonl --note "what was sliced, the prompt shape, what missed"
      Append one line built from a run's receipts: model, agents, answered, failed, reported cost, seconds and the
      median input and output tokens. A file that holds several runs gives its latest one (--run-id ID names
      another, --all-runs takes every row). The line is printed as well.
  playbook.py list --file PLAYBOOK.md [--model M] [--kind K] [--last N] [--json]
      Print the entries, oldest first.
  playbook.py estimate --file PLAYBOOK.md --model M --agents N [--kind K] [--json]
      Quote a cost range for N agents from past entries for that model, or say there are none. It also says how many
      past agents the quote rests on, how many failed, and which entries mix models.

An entry is one line:
  - 2026-12-31 | kind=oneshot | model=ID | agents=20 | answered=19 | failed=1 | cost_usd=0.123456 | costed=20 |
    seconds=312.4 | median_in=1550 | median_out=320 | run=RUN_ID | note: free text
`costed` is how many agents reported a cost, and `seconds` adds each agent's own time, so it is not the time on the
clock. The cost is what the agents reported: a launch's load check is extra. Other lines in the file are left alone.

Exit codes: 0 done; 1 `estimate` found no entry to go on; 2 a wrong argument, an unreadable file, a Playbook that is
not UTF-8, a refused path, a run already in the Playbook or runs that cannot be told apart.
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import os
from pathlib import Path
import re
import statistics
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

HEADER = ("# Playbook\n\nOne line per run, added by `playbook.py add`. Change a note by hand if you like; "
          "keep each entry on one line.\n\n")
BULLET = r"[ \t]*[-*+][ \t]+"   # a hand edit or a Markdown formatter may indent an entry or change its bullet
DATED = re.compile(BULLET + r"(\d{4}-\d{2}-\d{2})(?: \| (.*))?")
LOOKS_DATED = re.compile(BULLET + r"\d{4}-\d{2}-\d{2}\b")
WHOLE = ("agents", "answered", "failed", "not_sent", "costed", "median_in", "median_out")
REAL = ("cost_usd", "seconds")
ORDER = ("kind", "model", "agents", "answered", "failed", "not_sent", "cost_usd", "costed", "seconds", "median_in",
         "median_out", "run")
# How the launchers begin the error of a row that reached no model. Each such row reports a known cost of 0.
NEVER_RAN = ("not sent", "not started", "could not start the worker", "cannot read the packet")


class Stop(Exception):
    """A problem to print and leave with exit 2."""


def today() -> str:
    return datetime.date.today().isoformat()


def a_date(text: str) -> str:
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
            raise ValueError
        return datetime.date.fromisoformat(text).isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a date written as YYYY-MM-DD") from None


def above_zero(text: str) -> int:
    try:
        number = int(text)
    except ValueError:
        number = 0
    if number < 1:
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number above 0")
    return number


def one_line(text: str) -> str:
    """Control characters and line ends become spaces, so an entry cannot spill onto a second line."""
    return " ".join("".join(c if c.isprintable() else " " for c in text).split())


def token(text: str) -> str:
    """A field value: one word with no bar in it."""
    return re.sub(r"[\s|]+", "_", one_line(text)) or "unknown"


def plugin_root() -> Path:
    here = Path(__file__).resolve()
    for folder in here.parents:
        if (folder / ".claude-plugin").exists():
            return folder
    return here.parents[1]   # a skill folder copied on its own: scripts/ sits directly in it


def inside(path: Path) -> str | None:
    """Why this path is no place for a Playbook, or None. An installed plugin has no .git, so it is looked for by itself."""
    try:
        full = Path(path).resolve()
    except (OSError, RuntimeError):
        full = Path(os.path.abspath(path))
    root = plugin_root()
    if full == root or root in full.parents:
        return f"the plugin folder {root}"
    for folder in full.parents:
        try:
            if (folder / ".git").exists():   # a folder in a clone, a file in a worktree or submodule
                return f"the Git checkout {folder}"
        except OSError:
            continue
    return None


def parse_line(line: str) -> dict | None:
    """The entry on this line, or None when a dated line does not hold one."""
    found = DATED.fullmatch(line.rstrip())
    if not found:
        return None
    try:
        entry = {"date": datetime.date.fromisoformat(found.group(1)).isoformat()}
    except ValueError:
        return None
    rest = found.group(2) or ""
    fields, bar, note = rest.partition(" | note:")
    if not bar and rest.startswith("note:"):
        fields, note, bar = "", rest[5:], "note"
    for part in filter(None, (p.strip() for p in fields.split(" | "))):
        key, equals, value = part.partition("=")
        if not equals or not key or not value:
            return None
        try:
            if key in WHOLE:
                entry[key] = int(value)
                if entry[key] < 0:
                    return None
            elif key in REAL:
                entry[key] = float(value)
                if not 0 <= entry[key] < math.inf:
                    return None
            else:
                entry[key] = value
        except ValueError:
            return None
    if len(entry) == 1 and not bar:
        return None
    if "agents" in entry and entry.get("costed", 0) > entry["agents"]:   # a slip that would make the quote too low
        return None
    entry["note"] = note.strip()
    return entry


def book_text(path: Path) -> str:
    """The Playbook as text. Any other encoding stops here: its entries would go unseen, and an append would spoil it."""
    data = Path(path).read_bytes()
    try:
        if b"\0" in data:   # UTF-16 with no byte order mark can still pass as UTF-8
            raise ValueError
        return data.decode("utf-8-sig")
    except ValueError:
        raise Stop(f"{path} is not UTF-8 text: save it as UTF-8, then run this again. Nothing was changed") from None


def read_entries(path: Path) -> tuple[list[dict], list[tuple[int, str]]]:
    """(entries in file order, the dated lines that could not be read as (line number, text))."""
    entries, bad = [], []
    for number, line in enumerate(book_text(path).split("\n"), 1):
        line = line.rstrip("\r")
        if not LOOKS_DATED.match(line):
            continue
        entry = parse_line(line)
        if entry is None:
            bad.append((number, line))
        else:
            entries.append(entry | {"_line": line.rstrip()})
    return entries, bad


def load_book(path: Path) -> list[dict]:
    try:
        entries, bad = read_entries(path)
    except OSError as exc:
        raise Stop(f"cannot read {path}: {exc.strerror or exc}") from None
    if bad:
        say(f"{len(bad)} dated line(s) in {path} could not be read as entries and were left out: "
            + ", ".join(f"line {n}" for n, _ in bad[:8]) + ("..." if len(bad) > 8 else ""))
    return entries


def format_entry(entry: dict) -> str:
    parts = [entry["date"]]
    for key in ORDER:
        if key not in entry:
            continue
        value = entry[key]
        parts.append(f"{key}={value:.6f}" if key == "cost_usd" else f"{key}={value:.1f}" if key == "seconds" else f"{key}={value}")
    return "- " + " | ".join(parts) + f" | note: {entry['note']}"


def read_receipts(path: Path) -> list[dict]:
    try:
        with Path(path).open(encoding="utf-8-sig", errors="replace") as f:
            lines = f.read().split("\n")   # not splitlines(): a JSON string may hold U+2028 raw
    except OSError as exc:
        raise Stop(f"cannot read {path}: {exc.strerror or exc}") from None
    rows, skipped = [], 0
    for line in lines:
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            row = None
        if isinstance(row, dict):
            rows.append(row)
        else:
            skipped += 1
    if skipped:
        say(f"{skipped} line(s) in {path} are not receipts (torn or not a JSON object) and were skipped")
    if not rows:
        raise Stop(f"no receipt in {path}: it should hold one JSON object a line, as results.jsonl does")
    return rows


def number(value) -> float | None:
    if type(value) in (int, float) and 0 <= value < math.inf:
        return value
    return None


def summarise(rows: list[dict], *, date: str, note: str, model: str | None = None, kind: str | None = None) -> dict:
    """One entry from the receipts of one run. A row that reached no model is counted apart, not as an agent."""
    ran = [r for r in rows if not (r.get("ok") is not True and str(r.get("error") or "").startswith(NEVER_RAN))]
    if kind is None:
        kind = "oneshot" if any("packet" in r for r in rows) else "doer" if any("folder" in r for r in rows) else "run"
    ids: list[str] = []
    for row in ran:
        found = row.get("model_ids")
        ids += [m for m in (found if isinstance(found, list) else []) if isinstance(m, str) and m.strip()]
    answered = sum(1 for r in ran if r.get("ok") is True)
    entry: dict = {"date": date, "kind": token(kind), "model": token(model) if model else "+".join(token(m) for m in dict.fromkeys(ids)) or "unknown",
                   "agents": len(ran), "answered": answered, "failed": len(ran) - answered}
    if len(ran) < len(rows):
        entry["not_sent"] = len(rows) - len(ran)
    costs = [c for c in (number(r.get("cost_usd")) for r in ran) if c is not None]
    if costs:
        entry["cost_usd"] = round(math.fsum(costs), 6)
    entry["costed"] = len(costs)
    seconds = [s for s in (number(r.get("seconds")) for r in ran) if s is not None]
    if seconds:
        entry["seconds"] = round(math.fsum(seconds), 1)
    for key, field in (("median_in", "input_tokens"), ("median_out", "output_tokens")):
        counts = [r[field] for r in ran if type(r.get(field)) is int and r[field] > 0]
        if counts:
            entry[key] = round(statistics.median(counts))
    runs = list(dict.fromkeys(token(r["run_id"]) for r in rows if isinstance(r.get("run_id"), str) and r["run_id"].strip()))
    if runs:
        entry["run"] = "+".join(runs)
    entry["note"] = note
    return entry


def one_shape(row: dict) -> dict:
    """run_worker.py nests its verdict and tokens: lift them to where run_oneshot.py puts them."""
    verdict = row.get("validation")
    if "ok" in row or not isinstance(verdict, dict):
        return row
    usage = row.get("usage") if isinstance(row.get("usage"), dict) else {}
    errors = verdict.get("errors") if isinstance(verdict.get("errors"), list) else []
    error = "; ".join(str(e) for e in errors)
    if row.get("input_error") is True:
        error = f"not sent: {error}"
    return row | {"ok": verdict.get("ok") is True, "error": error or None,
                  "input_tokens": usage.get("input_tokens"), "output_tokens": usage.get("output_tokens")}


def pick_run(rows: list[dict], run_id: str | None, every: bool, path: Path) -> list[dict]:
    if every:
        return rows
    if run_id is None:
        run_id = rows[-1].get("run_id")   # results.jsonl is only ever appended to, so the last row is the latest run
        if run_id is None:   # an older launcher's rows: a repeated name means more than one launch
            names = [str(n) for n in (r.get("folder") or r.get("packet") for r in rows if r.get("run_id") is None) if n]
            if len(set(names)) < len(names):
                raise Stop(f"{path} repeats a folder or packet in rows with no run_id, so its runs cannot be told apart. "
                           f"Split the file by hand, or use --all-runs to take every row as one entry")
    chosen = [r for r in rows if r.get("run_id") == run_id]
    if not chosen:
        held = list(dict.fromkeys(str(r.get("run_id")) for r in rows if r.get("run_id")))
        raise Stop(f"no row in {path} has run_id {run_id}; it holds {', '.join(held[-6:]) or 'no run_id at all'}")
    return chosen


def append(path: Path, line: str) -> None:
    try:
        new = not path.exists()
        torn = False
        if not new:
            with path.open("rb") as f:
                if f.seek(0, os.SEEK_END):
                    f.seek(-1, os.SEEK_END)
                    torn = f.read(1) != b"\n"
        with path.open("a", encoding="utf-8", newline="\n") as f:
            f.write((HEADER if new else "\n" if torn else "") + line + "\n")
    except OSError as exc:
        raise Stop(f"cannot write {path}: {exc.strerror or exc}") from None


def refuse_or_warn_twice(book: Path, entry: dict) -> None:
    """Stop when a run of this entry is in the Playbook. Without a run ID, only warn: equal figures are not proof."""
    entries = load_book(book)
    runs = set(entry["run"].split("+")) if "run" in entry else set()
    for old in entries:
        held = [r for r in str(old.get("run", "")).split("+") if r in runs]
        if held:
            raise Stop(f"run {', '.join(held)} is already in {book} (the entry of {old['date']}): change that line by hand "
                       f"instead of adding a second. --run-id ID adds another run from the same file")
    if not runs and entry.get("cost_usd"):
        same = ("agents", "answered", "failed", "cost_usd", "costed")
        for old in entries:
            if "run" not in old and all(old.get(k) == entry.get(k) for k in same):
                say(f"the entry of {old['date']} has the same agents and cost, and these receipts carry no run ID to tell "
                    f"runs apart: if this is the same run, delete one of the two lines")
                break


def cmd_add(a) -> int:
    book = Path(a.file)
    where = None if a.allow_inside else inside(book)
    if where:
        raise Stop(f"{book} is inside {where}. A Playbook holds your own run history: keep it outside the plugin and "
                   f"outside any checkout, or add --allow-inside to write it here anyway")
    if book.is_dir():
        raise Stop(f"{book} is a folder: name the Playbook file")
    rows = pick_run([one_shape(r) for r in read_receipts(Path(a.from_results))], a.run_id, a.all_runs, Path(a.from_results))
    entry = summarise(rows, date=a.date or today(), note=a.note, model=a.model, kind=a.kind)
    if book.exists():
        refuse_or_warn_twice(book, entry)
    line = format_entry(entry)
    append(book, line)
    print(line)
    if entry["costed"] < entry["agents"]:
        say(f"{entry['agents'] - entry['costed']} of {entry['agents']} agent(s) reported no cost: the figure covers the other {entry['costed']}")
    return 0


def matching(entries: list[dict], model: str | None, kind: str | None) -> list[dict]:
    if model:
        entries = [e for e in entries if model.lower() in str(e.get("model", "")).lower()]
    if kind:
        entries = [e for e in entries if str(e.get("kind", "")).lower() == kind.lower()]
    return entries


def public(entry: dict) -> dict:
    return {k: v for k, v in entry.items() if not k.startswith("_")}


def cmd_list(a) -> int:
    entries = matching(load_book(Path(a.file)), a.model, a.kind)
    if a.last:
        entries = entries[-a.last:]
    if a.json:
        print(json.dumps([public(e) for e in entries], ensure_ascii=False, indent=2))
    else:
        for entry in entries:
            print(entry["_line"])
    if not entries and not a.json:
        say(f"no entries in {a.file}" + (" match" if a.model or a.kind else ""))
    return 0


def money(amount: float) -> str:
    if amount >= 1:
        return f"US${amount:,.2f}"
    text = f"{amount:.4f}".rstrip("0")
    return "US$" + text + "0" * max(0, 2 - len(text.partition(".")[2]))


def cmd_estimate(a) -> int:
    found = matching(load_book(Path(a.file)), a.model, a.kind)
    costed = [e for e in found if e.get("agents", 0) > 0 and e.get("costed", 0) > 0 and "cost_usd" in e]
    usable = [e for e in costed if e["cost_usd"] > 0]   # a run refused by a limit or a login costs 0 and says nothing of a real one
    mixed = [] if "+" in a.model else [e for e in usable if "+" in str(e.get("model", ""))]
    past, reported, failed = (sum(e.get(k, 0) for e in usable) for k in ("agents", "costed", "failed"))
    each = sorted(e["cost_usd"] / e["costed"] for e in usable)
    result = {"model": a.model, "agents": a.agents, "kind": a.kind, "entries": len(usable), "without_cost": len(found) - len(costed),
              "zero_cost": len(costed) - len(usable), "past_agents": past, "past_costed": reported, "past_failed": failed,
              "mixed_models": sorted({e["model"] for e in mixed}),
              "low_usd": None, "high_usd": None, "median_usd": None, "per_agent_low_usd": None, "per_agent_high_usd": None,
              "kinds": sorted({str(e.get("kind", "unknown")) for e in usable})}
    scope = f"{a.model}" + (f" ({a.kind})" if a.kind else "")
    left = ", ".join(([f"{result['without_cost']} without a reported cost"] if result["without_cost"] else [])
                     + ([f"{result['zero_cost']} with a cost of 0"] if result["zero_cost"] else []))
    if not each:
        if a.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"no entries for {scope} in {a.file} to estimate from{'; ' + left if left else ''}. Run a small sample first, then add it.")
        return 1
    result |= {"low_usd": each[0] * a.agents, "high_usd": each[-1] * a.agents, "median_usd": statistics.median(each) * a.agents,
               "per_agent_low_usd": each[0], "per_agent_high_usd": each[-1]}
    if a.json:
        print(json.dumps(result, indent=2))
        return 0
    count = f"{a.agents} agent" + ("s" if a.agents != 1 else "")
    if len(each) == 1:
        quote = f"{money(result['low_usd'])}, from 1 entry ({money(each[0])} an agent)"
    else:
        quote = (f"{money(result['low_usd'])} to {money(result['high_usd'])} (median {money(result['median_usd'])}), "
                 f"from {len(each)} entries ({money(each[0])} to {money(each[-1])} an agent)")
    print(f"{scope}, {count}: {quote}.")
    print(f"Behind it: {reported} of {past} past agent" + ("s" if past != 1 else "") + f" reported a cost; {failed} failed.")
    if reported < past:
        print(f"WARNING: {past - reported} reported no cost, such as those that timed out. They may have cost more, so the quote may be too low.")
    print("A starting guess from past runs, not a cap: each launch's load check is extra, and a bigger packet or task costs more.")
    if len(result["kinds"]) > 1 and not a.kind:
        print(f"The kinds differ ({', '.join(result['kinds'])}): add --kind to keep to one.")
    if mixed:
        print(f"WARNING: {len(mixed)} of the entries used mixed models ({', '.join(result['mixed_models'])}), so their cost is not "
              f"{a.model}'s alone: read those runs before trusting the quote.")
    if left:
        print(f"Left out: {left}.")
    return 0


def say(text: str) -> None:
    print(f"playbook: {text}", file=sys.stderr)


def arguments(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True, metavar="{add,list,estimate}")

    add = sub.add_parser("add", help="Append one dated line built from a run's receipts")
    add.add_argument("--file", required=True, metavar="PLAYBOOK.md", help="Your Playbook; made if it is not there. Its folder must exist")
    add.add_argument("--from-results", required=True, metavar="RESULTS.jsonl",
                     help="A run's receipts: results.jsonl from run_oneshot.py, or the --out file of run_worker.py or run_tool_worker.py")
    add.add_argument("--note", required=True, help="What was sliced, the prompt shape and what missed. Kept on one line")
    add.add_argument("--run-id", help="The run to take from a file that holds several (default: the latest)")
    add.add_argument("--all-runs", action="store_true", help="Take every row in the file as one entry")
    add.add_argument("--model", help="The model to record, when the receipts name none or you want the short name")
    add.add_argument("--kind", help="oneshot or doer (default: read from the receipts)")
    add.add_argument("--date", type=a_date, metavar="YYYY-MM-DD", help="The date to record (default: today)")
    add.add_argument("--allow-inside", action="store_true", help="Write the file even inside a Git checkout or the plugin folder")
    add.set_defaults(run=cmd_add)

    show = sub.add_parser("list", help="Print the entries, oldest first")
    show.add_argument("--file", required=True, metavar="PLAYBOOK.md")
    show.add_argument("--model", help="Only entries whose model holds this text, such as haiku")
    show.add_argument("--kind", help="Only entries of this kind, such as oneshot or doer")
    show.add_argument("--last", type=above_zero, metavar="N", help="Only the last N of them")
    show.add_argument("--json", action="store_true", help="Print a JSON list instead of the lines")
    show.set_defaults(run=cmd_list)

    est = sub.add_parser("estimate", help="Quote a cost range from past entries, or say there are none")
    est.add_argument("--file", required=True, metavar="PLAYBOOK.md")
    est.add_argument("--model", required=True, help="Entries whose model holds this text, such as haiku")
    est.add_argument("--agents", required=True, type=above_zero, metavar="N", help="How many agents the next wave would start")
    est.add_argument("--kind", help="Only entries of this kind, such as oneshot or doer")
    est.add_argument("--json", action="store_true", help="Print a JSON object instead of the sentence")
    est.set_defaults(run=cmd_estimate)

    a = ap.parse_args(argv)
    if a.command == "add":
        a.note = one_line(a.note)
        if not a.note:
            ap.error("--note is empty: say what was sliced, the prompt shape and what missed")
        if a.run_id and a.all_runs:
            ap.error("--run-id and --all-runs cannot go together")
    return a


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):   # a note may hold letters the console's code page lacks
        try:
            stream.reconfigure(errors="backslashreplace")
        except (AttributeError, ValueError):
            pass
    a = arguments(argv)
    try:
        return a.run(a)
    except Stop as stop:
        say(str(stop))
        return 2


if __name__ == "__main__":
    sys.exit(main())
