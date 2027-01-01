# Number 4670, as it was. Kept to read, not to run. Names and paths taken out.
"""Read a batch of relative GitHub REST endpoints through the existing gh login."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import urlsplit


def endpoint(value):
    if not value or not value.isprintable() or any(c.isspace() for c in value):
        raise ValueError("Each REST endpoint must be a single path with URL-encoded spaces.")
    if value.startswith("//") or "\\" in value or "#" in value:
        raise ValueError("Supply a relative REST endpoint on the current GitHub host.")
    value = value.removeprefix("/")
    parsed = urlsplit(value)
    if (parsed.scheme or parsed.netloc or not re.match(r"[a-zA-Z0-9]", parsed.path)
            or ".." in parsed.path.split("/") or parsed.path.rstrip("/") == "graphql"):
        raise ValueError("Supply a relative REST endpoint on the current GitHub host.")
    return value


def read_one(gh, path, jq):
    command = [gh, "api", "--method", "GET"]
    if jq is not None:
        command.extend(("--jq", jq))
    command.extend(("--", path))
    row = {"path": path, "ok": False, "exit": 1, "data": None}
    try:
        run = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, timeout=90)
        if run.returncode:
            row.update(exit=run.returncode, error=run.stderr.decode("utf-8", errors="replace").strip()
                       or f"GitHub CLI exited with {run.returncode}.")
        else:
            raw = run.stdout.decode("utf-8")
            if jq is not None:
                data = raw.rstrip("\r\n")
            else:
                data = json.loads(raw) if raw.strip() else None
            row.update(ok=True, exit=0, data=data)
    except subprocess.TimeoutExpired:
        row.update(exit=124, error="GitHub CLI timed out after 90 seconds.")
    except (OSError, ValueError) as exc:
        row["error"] = str(exc)
    return row


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*")
    parser.add_argument("--list-file", type=Path)
    parser.add_argument("--jobs", type=int, choices=range(1, 17), default=8, metavar="1..16")
    parser.add_argument("--jq", help="Project each response using gh's jq filter.")
    args = parser.parse_args(argv)
    paths = list(args.paths)
    try:
        if args.list_file:
            paths.extend(line for line in args.list_file.read_text(encoding="utf-8-sig").splitlines() if line)
        paths = [endpoint(path) for path in paths]
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if not paths:
        parser.error("Name at least one REST endpoint.")
    gh = shutil.which("gh.exe" if os.name == "nt" else "gh")
    if not gh:
        parser.error("GitHub CLI (gh) is unavailable in this task.")
    with ThreadPoolExecutor(max_workers=min(args.jobs, len(paths))) as pool:
        rows = list(pool.map(lambda path: read_one(gh, path, args.jq), paths))
    print(json.dumps(rows, allow_nan=False))
    return 0 if all(row["ok"] for row in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
