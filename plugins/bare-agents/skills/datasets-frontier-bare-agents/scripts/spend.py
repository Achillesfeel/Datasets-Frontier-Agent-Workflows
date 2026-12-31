#!/usr/bin/env python3
"""Count what Claude Code runs spent: tokens and list-price cost, skill files read, and a small spend ledger.

It reads transcripts and receipts on this machine and prints counts only, never message text. It calls no model.

Usage:
  spend.py tokens TRANSCRIPT.jsonl [...] [--subagents] [--since ISO] [--prices FILE] [--json]
  spend.py tokens --all | --project FOLDER [...] [--config-dir DIR] [--since ISO] [--prices FILE] [--json]
      Tokens and list-price cost per model. Each API call is counted once: a forked chat's file holds a copy of
      every call of the chat it came from. --all and --project take the subagents' transcripts too.
  spend.py skills FOLDER [...] [--config-dir DIR] [--json]
      Which files in each worker folder's .claude/skills its transcripts show read, named in a command or loaded.
  spend.py add --ledger LEDGER.jsonl --from-results RESULTS.jsonl [...] [--label TEXT] [--date YYYY-MM-DD]
      Append one ledger line per receipt. Adding a file again adds only its new receipts.
  spend.py settle --ledger LEDGER.jsonl --id ID --cost USD
      Give the figure for a run whose cost was unknown.
  spend.py total --ledger LEDGER.jsonl [--since YYYY-MM-DD] [--limit USD [--next USD]]
      Add the ledger up. With --limit, refuse when it is reached, or when --next more would pass it.

Prices come from a table you can edit (references/spend-prices.json, or --prices FILE). They are dated, may be out
of date, and are printed with that warning every time.

Exit codes: 0 done; 2 refused or cannot decide: a wrong argument, a file that cannot be read, no transcript, a
limit reached, or a ledger that holds a cost nobody knows.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

PRICES = Path(__file__).resolve().parents[1] / "references" / "spend-prices.json"
TOKEN_KEYS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
RATES = ("input", "output", "cache_read")
SKIP = {"__pycache__", ".ruff_cache", ".pytest_cache", "node_modules", "tests", "evals"}
COMMAND_TOOLS = ("Bash", "PowerShell")


class Stop(Exception):
    """Refused or cannot decide: said in one line, exit 2."""


def why(exc: Exception) -> str:
    return getattr(exc, "strerror", None) or str(exc)


def amount(value) -> float | None:
    """A usable figure: a number from zero up to a size no real count or price reaches, so sums cannot overflow."""
    return value if type(value) in (int, float) and 0 <= value < 1e15 else None


def from_json(text: str):
    """json.loads, with one kind of failure: text nested too deeply to read is a ValueError too."""
    try:
        return json.loads(text)
    except RecursionError:
        raise ValueError("nested too deeply") from None


def parse_time(text) -> datetime.datetime | None:
    """A time from ISO text, UTC when no zone is written, or None. Python 3.10 does not read a final Z by itself."""
    try:
        t = datetime.datetime.fromisoformat(re.sub(r"[zZ]$", "+00:00", str(text).strip()))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


# ---- transcripts

def entries(path: Path, holding: str):
    """Each JSON object on a line that holds the text given. Other lines, and lines that are not JSON, are passed over."""
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if holding not in line:
                continue
            try:
                entry = from_json(line)
            except ValueError:
                continue
            if isinstance(entry, dict):
                yield entry


def config_dir(given: str | None) -> Path:
    chosen = given or os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(chosen) if chosen else Path.home() / ".claude"


def dashed(folder: str) -> str:
    return re.sub(r"[^A-Za-z0-9]", "-", folder)


def project_folder(config: Path, folder: str) -> Path:
    """Where Claude Code keeps a working folder's transcripts: the full path with each other character as a dash."""
    return config / "projects" / dashed(str(Path(folder).resolve()))


def subagents_of(chat: Path) -> list[Path]:
    return sorted(p for p in Path(os.path.splitext(chat)[0], "subagents").rglob("*.jsonl") if p.is_file())


def chats_in(project: Path) -> list[Path]:
    """A project folder's chats and their subagents, also of a chat whose own file has gone."""
    return sorted(p for p in [*project.glob("*.jsonl"), *project.glob("*/subagents/**/*.jsonl")] if p.is_file())


def is_from(path: Path, folder: str) -> bool:
    """False when the transcript says it began in another folder that is stored under the same name: job-1 and job_1."""
    here = os.path.realpath(folder)
    for entry in entries(path, '"cwd"'):
        cwd = entry.get("cwd")
        if isinstance(cwd, str) and dashed(cwd) == dashed(here):
            return os.path.normcase(cwd) == os.path.normcase(here) or same_place(cwd, here)
    return True


def same_place(one: str, two: str) -> bool:
    try:
        return os.path.samefile(one, two)
    except (OSError, ValueError):
        return False


def chats_from(config: Path, folder: str) -> tuple[list[Path], list[Path]]:
    """(the transcripts of a working folder, those of another folder stored under the same name)"""
    own, others = [], []
    try:
        for path in chats_in(project_folder(config, folder)):
            (own if is_from(path, folder) else others).append(path)
    except OSError as exc:
        raise Stop(f"cannot read a transcript: {exc}") from None
    return own, others


def born(path: Path) -> float:
    """When the file was made, or last written where the system does not say. The older file is read first."""
    st = os.stat(path)
    return getattr(st, "st_birthtime", st.st_mtime)


def calls_since(path: Path, since=None) -> dict:
    """{message id: (model, usage, timestamp)}: each API call once; the last usage written wins."""
    calls = {}
    for entry in entries(path, '"usage"'):
        message = entry.get("message")
        if entry.get("type") != "assistant" or not isinstance(message, dict):
            continue
        if since is not None:
            when = parse_time(entry.get("timestamp") or "")
            if when is None or when < since:
                continue
        # "<synthetic>" marks a notice Claude Code wrote itself, not an API call
        if isinstance(message.get("usage"), dict) and message.get("id") and message.get("model") != "<synthetic>":
            calls[str(message["id"])] = (str(message.get("model") or "(unknown)"), message["usage"], str(entry.get("timestamp") or ""))
    return calls


# ---- prices

def load_prices(path: Path) -> dict:
    try:
        table = from_json(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise Stop(f"cannot read the price table {path}: {why(exc)}") from None

    def rates(row, name):
        if not isinstance(row, dict) or any(amount(row.get(k)) is None for k in RATES):
            raise Stop(f"price table {path}: {name} needs input, output and cache_read, each a number of 0 or more")

    if not isinstance(table, dict) or not isinstance(table.get("models"), dict):
        raise Stop(f"price table {path} has no models")
    try:
        if datetime.date.fromisoformat(table["as_of"]).isoformat() != table["as_of"]:
            raise ValueError
    except (KeyError, TypeError, ValueError):
        raise Stop(f"price table {path} needs as_of, the date its prices were checked, as YYYY-MM-DD") from None
    for key in ("cache_write_5m_times_input", "cache_write_1h_times_input"):
        if amount(table.get(key)) is None:
            raise Stop(f"price table {path} needs {key}, a number of 0 or more")
    for name, row in table["models"].items():
        rates(row, name)
        if "long_prompt" in row:
            rates(row["long_prompt"], f"{name} long_prompt")
            if amount(row["long_prompt"].get("over_tokens")) is None:
                raise Stop(f"price table {path}: {name} long_prompt needs over_tokens")
    return table


def price_warning(table: dict) -> str:
    try:
        age = (datetime.date.today() - datetime.date.fromisoformat(table["as_of"])).days
    except ValueError:
        age = 0
    return (f"Prices are dated {table['as_of']} ({age} days ago) and may be out of date. Check them against "
            f"{table.get('source') or 'the published price page'} before relying on a figure.")


def price_of(model: str, table: dict) -> dict | None:
    """The row for a model ID, with a trailing [tag] or -YYYYMMDD date ignored, or None."""
    return table["models"].get(re.sub(r"-\d{8}$", "", re.sub(r"\[[^\]]*\]$", "", model)))


def call_cost(row: dict, usage: dict, table: dict) -> tuple[float, float]:
    """(low, high) USD for one call. They differ only when part of its cache write has no 5-minute or 1-hour count."""
    count = {k: amount(usage.get(k)) or 0 for k in TOKEN_KEYS}
    inp, write, read, out = (count[k] for k in TOKEN_KEYS)
    tier = row.get("long_prompt")
    if tier and inp + write + read > tier["over_tokens"]:   # the prompt is all of its input, cached or not
        row = tier
    short, long = table["cache_write_5m_times_input"], table["cache_write_1h_times_input"]
    split = usage.get("cache_creation")
    split = split if isinstance(split, dict) else {}
    m5, h1 = (amount(split.get(k)) or 0 for k in ("ephemeral_5m_input_tokens", "ephemeral_1h_input_tokens"))
    base = inp * row["input"] + read * row["cache_read"] + out * row["output"] + (m5 * short + h1 * long) * row["input"]
    rest = max(write - m5 - h1, 0) * row["input"]
    return (base + rest * min(short, long)) / 1e6, (base + rest * max(short, long)) / 1e6


def dollars(low: float, high: float) -> str:
    return f"US${low:,.2f}" if math.isclose(low, high, abs_tol=1e-9) else f"US${low:,.2f} to US${high:,.2f}"


def add_up(calls: dict, table: dict) -> dict:
    """{model: tokens, calls, cost range, how many calls had no price or no cache breakdown}"""
    models: dict = {}
    for model, usage, _ in calls.values():
        t = models.setdefault(model, dict.fromkeys(("calls", *TOKEN_KEYS), 0)
                              | {"low_usd": 0.0, "high_usd": 0.0, "unpriced_calls": 0, "calls_without_cache_split": 0})
        t["calls"] += 1
        for key in TOKEN_KEYS:
            t[key] += amount(usage.get(key)) or 0
        row = price_of(model, table)
        if row is None or usage.get("speed") == "fast":   # fast mode has its own prices, which the table does not hold
            t["unpriced_calls"] += 1
            continue
        low, high = call_cost(row, usage, table)
        t["low_usd"] += low
        t["high_usd"] += high
        t["calls_without_cache_split"] += low != high
    return models


def cmd_tokens(a) -> int:
    since = None
    if a.since is not None:
        since = parse_time(a.since)
        if since is None:
            raise Stop(f"--since {a.since!r} is not an ISO time such as 2026-12-31T00:00:00Z")
    if bool(a.transcript) + bool(a.project) + a.all != 1:
        raise Stop("give transcripts, or --project FOLDER, or --all: one of the three")
    table = load_prices(Path(a.prices))
    others: set[Path] = set()
    if a.transcript:
        paths = list({os.path.realpath(p): Path(p) for p in a.transcript}.values())
        named = {os.path.realpath(p) for p in paths}
        unlisted = [s for p in paths for s in subagents_of(p) if os.path.realpath(s) not in named]
        if a.subagents:
            paths += unlisted
            unlisted = []
    else:
        config, unlisted = config_dir(a.config_dir), []
        if a.project:
            paths = []
            for folder in a.project:
                own, elsewhere = chats_from(config, folder)
                if not own:
                    raise Stop(f"no transcripts for {folder} under {config / 'projects'}")
                paths += own
                others.update(elsewhere)
            paths = list(dict.fromkeys(paths))
            others -= set(paths)
        else:
            paths = [p for project in sorted((config / "projects").glob("*")) for p in chats_in(project)]
        if not paths:
            raise Stop(f"no transcripts under {config / 'projects'}")
    calls, copies = {}, 0
    try:
        if since is not None and not a.transcript:   # a file last written before then holds nothing to count
            paths = [p for p in paths if os.path.getmtime(p) >= since.timestamp()]
        for path in sorted(paths, key=lambda p: (born(p), str(p))):
            for key, call in calls_since(path, since).items():
                if key in calls:
                    copies += 1
                else:
                    calls[key] = call
    except OSError as exc:
        raise Stop(f"cannot read a transcript: {exc}") from None
    models = add_up(calls, table)
    stamps = sorted(ts for _, _, ts in calls.values() if ts)
    unpriced = sum(m["unpriced_calls"] for m in models.values())
    low, high = (math.fsum(m[k] for m in models.values()) for k in ("low_usd", "high_usd"))
    if a.json:
        print(json.dumps({"transcripts": len(paths), "calls": len(calls), "copies_not_counted": copies,
                          "first": stamps[0] if stamps else None, "last": stamps[-1] if stamps else None, "models": models,
                          "priced_low_usd": low, "priced_high_usd": high, "unpriced_calls": unpriced,
                          "subagent_transcripts_left_out": len(unlisted),
                          "other_folder_transcripts_left_out": len(others), "prices_as_of": table["as_of"],
                          "prices_need_a_check": True, "price_note": price_warning(table)}, indent=2))
        return 0
    print(f"{len(paths)} transcript(s), {len(calls)} call(s); {copies} copied call(s) not counted again")
    if stamps:
        print(f"from {stamps[0]} to {stamps[-1]}")
    for model, m in models.items():
        print(f"{model}: calls {m['calls']:,}, input {m['input_tokens']:,}, cache write {m['cache_creation_input_tokens']:,}, "
              f"cache read {m['cache_read_input_tokens']:,}, output {m['output_tokens']:,}")
        if m["unpriced_calls"] < m["calls"]:
            print(f"  list price {dollars(m['low_usd'], m['high_usd'])}")
        if m["unpriced_calls"]:
            print(f"  no price in the table for {m['unpriced_calls']:,} call(s)")
        if m["calls_without_cache_split"]:
            print(f"  a range, because {m['calls_without_cache_split']:,} call(s) do not say how long their cache was kept")
    if unpriced < len(calls):
        print(f"total at list price: {dollars(low, high)}" + (f", leaving out {unpriced:,} call(s) with no price" if unpriced else ""))
    if unlisted:
        print(f"not counted: {len(unlisted)} subagent transcript(s) of these chats. Add --subagents to include them.")
    if others:
        print(f"not counted: {len(others)} transcript(s) of another folder that Claude Code stores under the same name")
    print(price_warning(table))
    return 0


# ---- skills

def inventory(root: Path) -> list[str]:
    """Every file in the skills a worker was given, as skill/path with forward slashes."""
    if not root.is_dir():
        return []
    # each skill is walked by itself, because a walk from the root passes over a skill that is a link to a folder
    # A link is followed only to a folder with a SKILL.md, so one to a whole disk is not walked.
    found = [p for skill in root.iterdir() if not skill.is_symlink() or (skill / "SKILL.md").is_file()
             for p in (skill.rglob("*") if skill.is_dir() else (skill,))]
    return sorted(p.relative_to(root).as_posix() for p in found if p.is_file() and not SKIP & set(p.relative_to(root).parts[1:]))


def tool_calls(paths: list[Path]) -> dict:
    """{call id: (tool, input, working folder)}, without calls to a file tool or a skill that failed."""
    calls, failed = {}, set()
    for path in paths:
        for entry in entries(path, '"tool_use'):   # a result names its call in "tool_use_id"
            message = entry.get("message")
            content = message.get("content") if isinstance(message, dict) else None
            for block in content if isinstance(content, list) else ():
                if not isinstance(block, dict):
                    continue
                if block.get("type") == "tool_use" and isinstance(block.get("input"), dict):
                    key = str(block.get("id") or len(calls))
                    calls.setdefault(key, (str(block.get("name")), block["input"], entry.get("cwd")))
                elif block.get("type") == "tool_result" and block.get("is_error") is True:
                    failed.add(str(block.get("tool_use_id")))
    # A command that failed still ran what it named.
    return {k: c for k, c in calls.items() if k not in failed or c[0] in COMMAND_TOOLS}


def used_files(files: list[str], calls: dict, folder: Path) -> tuple[set[str], set[str]]:
    """(the skill files the calls read, named in a command or loaded; skills loaded that are not in the folder)"""
    root = os.path.realpath(folder / ".claude" / "skills")
    by_path = {os.path.normcase(os.path.realpath(os.path.join(root, f))): f for f in files}
    named = {}
    for f in files:   # the end is checked too, so page.md is not found in page.md.bak
        start = r"\.claude/skills/" if f.count("/") < 2 else r"(?<![\w.-])"
        named[f] = re.compile(start + re.escape(f) + r"(?![\w/-]|\.\w)")
    used, others = set(), set()
    for tool, given, cwd in calls.values():
        if tool in ("Read", "Grep"):
            target = given.get("file_path" if tool == "Read" else "path")
            if isinstance(target, str) and target:
                base = cwd if isinstance(cwd, str) and os.path.isabs(cwd) else str(folder)
                try:
                    found = by_path.get(os.path.normcase(os.path.realpath(os.path.join(base, os.path.expanduser(target)))))
                except (OSError, ValueError):   # a path no system can hold, such as one with a null character
                    found = None
                if found:
                    used.add(found)
        elif tool in COMMAND_TOOLS and isinstance(given.get("command"), str):
            command = given["command"].replace("\\", "/")
            used |= {f for f, pattern in named.items() if pattern.search(command)}
        elif tool == "Skill" and isinstance(given.get("skill"), str):
            page = given["skill"].lstrip("/") + "/SKILL.md"
            if page in files:
                used.add(page)
            elif re.fullmatch(r"[\w:.@/-]{1,200}", given["skill"]):
                others.add(given["skill"])
    return used, others


def cmd_skills(a) -> int:
    config = config_dir(a.config_dir)
    workers, given, by_file, missing = [], {}, {}, []
    for folder in dict.fromkeys(Path(name).resolve() for name in a.folder):
        if not folder.is_dir():
            raise Stop(f"{folder} is not a folder")
        paths = chats_from(config, str(folder))[0]
        if not paths:
            missing.append(str(folder))
            continue
        files = inventory(folder / ".claude" / "skills")
        try:
            calls = tool_calls(paths)
        except OSError as exc:
            raise Stop(f"cannot read a transcript: {exc}") from None
        used, others = used_files(files, calls, folder)
        for f in files:
            given[f] = given.get(f, 0) + 1
        for f in used:
            by_file[f] = by_file.get(f, 0) + 1
        workers.append({"folder": str(folder), "transcripts": len(paths), "tool_calls": len(calls), "files_given": len(files),
                        "files_used": sorted(used), "other_skills_loaded": sorted(others)})
    if not workers:
        raise Stop(f"no transcripts for any of these folders under {config / 'projects'}")
    skills: dict = {}
    for f in given:
        row = skills.setdefault(f.split("/")[0], {"files": 0, "files_used": 0})
        row["files"] += 1
        row["files_used"] += f in by_file
    never = sorted(f for f in given if f not in by_file)
    if a.json:
        print(json.dumps({"workers": workers, "skills": skills, "workers_given_file": given, "workers_using_file": by_file,
                          "never_used": never, "no_transcript": missing}, indent=2))
        return 0
    print(f"{len(workers)} worker(s) with a transcript, {len(given)} skill file(s) given, {len(given) - len(never)} used, {len(never)} never used")
    for skill, row in sorted(skills.items()):
        print(f"{skill}: {row['files_used']} of {row['files']} file(s) used")
    for f, n in sorted(by_file.items(), key=lambda item: (-item[1], item[0])):
        print(f"  used by {n} of {given[f]}: {f}")
    for f in never:
        print(f"  never used: {f}")
    for name in sorted({s for w in workers for s in w["other_skills_loaded"]}):
        print(f"  loaded from outside the folder: {name}")
    for folder in missing:
        print(f"no transcript, so not counted: {folder}")
    return 0


# ---- ledger

def read_ledger(path: Path) -> list[dict]:
    """The ledger's lines, each checked. One that cannot be read stops everything: it may be money."""
    try:
        text = path.read_bytes().decode("utf-8-sig")
    except (OSError, ValueError) as exc:
        raise Stop(f"cannot read the ledger {path}: {why(exc)}") from None
    rows, unknown = [], set()
    for number, line in enumerate(text.split("\n"), 1):
        if not line.strip():
            continue
        try:
            row = from_json(line)
            if not isinstance(row, dict):
                raise ValueError
            if row.get("day") is not None and datetime.date.fromisoformat(row["day"]).isoformat() != row["day"]:
                raise ValueError
            if not isinstance(row.get("id", ""), str) or ("settles" in row and "unknown" in row):
                raise ValueError
            if row.get("unknown") is True:
                if not isinstance(row.get("id"), str) or not row["id"] or row.get("cost") is not None:
                    raise ValueError
                unknown.add(row["id"])
            elif amount(row.get("cost")) is None:   # a negative line may not buy the budget back
                raise ValueError
            if "settles" in row and row["settles"] not in unknown:
                raise ValueError
        except (ValueError, TypeError):
            raise Stop(f"{path} line {number} is not a ledger line. Nothing is added up until it is put right") from None
        rows.append(row)
    return rows


def ledger_state(rows: list[dict], since: str | None = None) -> tuple[float, list[dict]]:
    """(spent, lines whose cost is still unknown). With since, only that day on is added; a line with no day counts.
    An unknown line stays, whatever its day."""
    costs, unknown = {}, {}
    for n, row in enumerate(rows):
        counts = not since or not row.get("day") or row["day"] >= since
        if "settles" in row:
            key = "settles " + row["settles"]
            unknown.pop(row["settles"], None)
        elif row.get("unknown") is True:
            if "settles " + row["id"] not in costs:
                unknown[row["id"]] = row
            continue
        else:   # the same receipt written by two adds at once counts once
            key = "id " + row["id"] if isinstance(row.get("id"), str) else f"line {n}"
        costs[key] = max(costs.get(key, 0), row["cost"] if counts else 0)
    return math.fsum(costs.values()), list(unknown.values())


def append_lines(path: Path, rows: list[dict]) -> None:
    try:
        torn = path.exists() and path.stat().st_size and not path.read_bytes().endswith(b"\n")
        with path.open("a", encoding="utf-8", newline="\n") as f:
            f.write(("\n" if torn else "") + "".join(json.dumps(row) + "\n" for row in rows))
    except OSError as exc:
        raise Stop(f"cannot write {path}: {why(exc)}") from None


def run_day(run_id) -> str | None:
    """The local day a launcher's run ID was made on: it starts with a UTC time."""
    found = re.match(r"\d{8}T\d{6}Z", run_id) if isinstance(run_id, str) else None
    if not found:
        return None
    try:
        utc = datetime.datetime.strptime(found.group(), "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc)
        return utc.astimezone().date().isoformat()
    except (ValueError, OverflowError, OSError):
        return None


def receipts(path: Path, label: str | None, date: str | None) -> list[dict]:
    """The ledger lines for a file of receipts. Its packet names, folders, errors and answers are not copied."""
    try:
        text = path.read_bytes().decode("utf-8-sig")
    except (OSError, ValueError) as exc:
        raise Stop(f"cannot read {path}: {why(exc)}") from None
    rows, seen = [], {}
    for number, line in enumerate(text.split("\n"), 1):
        if not line.strip():
            continue
        try:
            receipt = from_json(line)
            # A run ID already tells runs apart, so there a label must not make the same receipt a new one.
            named = label if not isinstance(receipt, dict) or not isinstance(receipt.get("run_id"), str) else None
            text_id = json.dumps([named, receipt], sort_keys=True)
        except (ValueError, RecursionError):
            receipt = None
        if not isinstance(receipt, dict) or "cost_usd" not in receipt:
            raise Stop(f"{path} line {number} is not a receipt with cost_usd. Nothing was added")
        seen[text_id] = seen.get(text_id, 0) + 1   # the same receipt twice in one file is two runs
        cost = amount(receipt["cost_usd"]) if receipt.get("cost_known") is not False else None
        models = receipt.get("model_ids")
        run_id = receipt.get("run_id") if isinstance(receipt.get("run_id"), str) else None
        row = {"id": hashlib.sha256(f"{seen[text_id]} {text_id}".encode()).hexdigest()[:24],
               "day": date or run_day(run_id) or datetime.date.today().isoformat(), "cost": cost,
               "model": "+".join(m for m in models if isinstance(m, str)) if isinstance(models, list) else ""}
        rows.append(row | ({"unknown": True} if cost is None else {}) | ({"run_id": run_id} if run_id else {})
                    | ({"label": label} if label else {}))
    if not rows:
        raise Stop(f"no receipt in {path}")
    return rows


def cmd_add(a) -> int:
    ledger = Path(a.ledger)
    if any(os.path.realpath(p) == os.path.realpath(ledger) for p in a.from_results):
        raise Stop("the ledger and the results are the same file")
    held = {row.get("id") for row in read_ledger(ledger)} if ledger.exists() else set()
    new, old, old_without_run = [], 0, 0
    for path in a.from_results:
        for row in receipts(Path(path), a.label, a.date):
            if row["id"] in held:
                old += 1
                old_without_run += "run_id" not in row
                continue
            held.add(row["id"])
            new.append(row)
    if new:
        append_lines(ledger, new)
    unknown = [r for r in new if "unknown" in r]
    print(f"added {len(new)} receipt(s), US${math.fsum(r['cost'] or 0 for r in new):.6f}; {old} already in the ledger")
    if old_without_run:
        print(f"{old_without_run} of those already there carry no run ID. If this was a different run, add it again with --label NAME")
    if unknown:
        print(f"{len(unknown)} with an unknown cost. `total` refuses until each is settled: " + ", ".join(r["id"] for r in unknown))
    return 0


def cmd_settle(a) -> int:
    ledger = Path(a.ledger)
    if not a.id.strip():   # an empty shell variable would match every ID
        raise Stop("--id is empty")
    waiting = [r for r in ledger_state(read_ledger(ledger))[1] if r["id"].startswith(a.id)]
    if len(waiting) != 1:
        raise Stop(f"{len(waiting)} unknown costs in {ledger} have an ID that starts with {a.id!r}; it must be exactly one")
    row = {"settles": waiting[0]["id"], "cost": a.cost}
    if waiting[0].get("day"):   # the money was spent on that day, not today
        row["day"] = waiting[0]["day"]
    append_lines(ledger, [row])
    print(f"settled {waiting[0]['id']} at US${a.cost:.6f}")
    return 0


def cmd_total(a) -> int:
    ledger = Path(a.ledger)
    spent, unknown = ledger_state(read_ledger(ledger), a.since)
    print(f"spent US${spent:.6f}" + (f" since {a.since}" if a.since else ""))
    if unknown:
        raise Stop(f"the cost of {len(unknown)} run(s) is unknown: {', '.join(r['id'] for r in unknown)}. "
                   f"Look each one up, then use `settle`")
    if a.limit is not None:
        if spent >= a.limit - 1e-9:
            raise Stop(f"limit reached: US${spent:.6f} of US${a.limit:.6f}")
        if spent + a.next > a.limit + 1e-9:
            raise Stop(f"US${a.next:.6f} more could pass the limit: US${a.limit - spent:.6f} is left of US${a.limit:.6f}")
        print(f"within the limit: US${a.limit - spent:.6f} left of US${a.limit:.6f}")
    return 0


# ---- command line

def usd(text: str) -> float:
    try:
        value = amount(float(text))
    except ValueError:
        value = None
    if value is None:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number of dollars, 0 or more")
    return value


def a_date(text: str) -> str:
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
            raise ValueError
        return datetime.date.fromisoformat(text).isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a date written as YYYY-MM-DD") from None


def arguments(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True, metavar="{tokens,skills,add,settle,total}")
    where = "One Claude Code config folder (default: CLAUDE_CONFIG_DIR, else ~/.claude)"

    tokens = sub.add_parser("tokens", help="Tokens and list-price cost per model, from transcripts")
    tokens.add_argument("transcript", nargs="*", help="Transcript files")
    tokens.add_argument("--subagents", action="store_true", help="Count the subagents of the transcripts named too")
    tokens.add_argument("--project", nargs="+", metavar="FOLDER", help="Every chat started in these working folders")
    tokens.add_argument("--all", action="store_true", help="Every chat in the config folder")
    tokens.add_argument("--config-dir", metavar="DIR", help=where)
    tokens.add_argument("--since", metavar="ISO", help="Only calls at or after this time; UTC when no zone is written")
    tokens.add_argument("--prices", default=str(PRICES), metavar="FILE", help="Your price table (default: the dated one in references/)")
    tokens.add_argument("--json", action="store_true")
    tokens.set_defaults(run=cmd_tokens)

    skills = sub.add_parser("skills", help="Which skill files workers really used")
    skills.add_argument("folder", nargs="+", help="Worker folders, each the folder a worker ran in")
    skills.add_argument("--config-dir", metavar="DIR", help=where)
    skills.add_argument("--json", action="store_true")
    skills.set_defaults(run=cmd_skills)

    add = sub.add_parser("add", help="Append receipts to the ledger")
    add.add_argument("--ledger", required=True, metavar="LEDGER.jsonl", help="Made if it is not there. Its folder must exist")
    add.add_argument("--from-results", required=True, nargs="+", metavar="RESULTS.jsonl",
                     help="results.jsonl and probes.jsonl from a reader run, or the --out file of run_tool_worker.py")
    add.add_argument("--label", help="A name for the run. It tells apart receipts that carry no run ID")
    add.add_argument("--date", type=a_date, metavar="YYYY-MM-DD", help="The day to record (default: from the run ID, else today)")
    add.set_defaults(run=cmd_add)

    settle = sub.add_parser("settle", help="Give the figure for an unknown cost")
    settle.add_argument("--ledger", required=True, metavar="LEDGER.jsonl")
    settle.add_argument("--id", required=True, help="The line's ID, or the start of it")
    settle.add_argument("--cost", required=True, type=usd, metavar="USD")
    settle.set_defaults(run=cmd_settle)

    total = sub.add_parser("total", help="Add the ledger up, and refuse over a limit")
    total.add_argument("--ledger", required=True, metavar="LEDGER.jsonl")
    total.add_argument("--since", type=a_date, metavar="YYYY-MM-DD", help="Add up only this day and later")
    total.add_argument("--limit", type=usd, metavar="USD", help="Exit 2 when this much has been spent")
    total.add_argument("--next", type=usd, default=0.0, metavar="USD", help="The most the next launch could cost, counted against --limit")
    total.set_defaults(run=cmd_total)

    a = ap.parse_args(argv)
    if a.command == "total" and a.next and a.limit is None:
        ap.error("--next needs --limit")
    return a


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):   # a path may hold letters the console's code page lacks
        try:
            stream.reconfigure(errors="backslashreplace")
        except (AttributeError, ValueError):
            pass
    a = arguments(argv)
    try:
        return a.run(a)
    except Stop as stop:
        sys.stdout.flush()
        print(f"spend: {stop}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
