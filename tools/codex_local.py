"""Read a named checkout or pack explicitly chosen tracked text for a Codex handoff."""
import argparse
from itertools import dropwhile
import json
import os
from pathlib import Path, PureWindowsPath
import subprocess
import sys


CHECKOUT_ENV = {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX", "GIT_COMMON_DIR"}


def git(root, *args):
    env = {key: value for key, value in os.environ.items() if key not in CHECKOUT_ENV}
    return subprocess.check_output(
        ["git", "--no-optional-locks", "-C", str(root), *args],
        stdin=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=15, env=env,
    )


def checkout(raw):
    root = Path(raw).resolve(strict=True)
    actual = Path(git(root, "rev-parse", "--show-toplevel").decode("utf-8").strip()).resolve()
    if actual != root:
        raise ValueError("Name the checkout root.")
    return root


def checkout_state(root, *, untracked="all"):
    raw = git(root, "status", "--porcelain=v2", "--branch", "-z", f"--untracked-files={untracked}")
    head, _, rest = raw.partition(b"\0")
    prefix = b"# branch.oid "
    if not head.startswith(prefix) or head == prefix + b"(initial)":
        raise ValueError("The checkout has no committed revision.")
    # Only the leading records are headers. A staged rename source can begin with "# ".
    entries = tuple(dropwhile(lambda row: row.startswith(b"# "), rest.split(b"\0")[:-1]))
    return head[len(prefix):].decode("ascii"), entries


def describe_status(state):
    revision, entries = state
    return {"revision": revision, "working_tree_clean": not entries}


def status(root):
    return describe_status(checkout_state(root, untracked="normal"))


def source_bytes(file, limit):
    if file.resolve(strict=True) != file or not file.is_file():
        raise ValueError("A selected path is indirect or is not a regular file.")
    size = file.stat().st_size
    if size > limit:
        raise ValueError("The selected files exceed the packet size.")
    with file.open("rb") as stream:
        data = stream.read(size + 1)
    if len(data) != size or b"\0" in data:
        raise ValueError("A selected file is binary or changed during the read.")
    return data


def payload(root, names, limit):
    before = checkout_state(root)
    tracked = set(git(root, "ls-files", "-z", "--", *names).decode("utf-8").split("\0"))
    remaining = limit
    collected = []
    observed = []
    for name in names:
        relative = Path(name)
        windows = PureWindowsPath(name)
        if (name not in tracked or relative.is_absolute() or windows.drive
                or ".." in relative.parts or "\\" in name or ":" in name):
            raise ValueError("Use exact tracked paths with forward slashes.")
        file = root / relative
        data = source_bytes(file, remaining)
        observed.append((file, data))
        collected.append({"path": name, "text": data.decode("utf-8-sig")})
        remaining -= len(data)
    for file, data in observed:
        try:
            unchanged = source_bytes(file, len(data)) == data
        except (OSError, ValueError):
            unchanged = False
        if not unchanged:
            raise ValueError("A selected file changed while the packet was read.")
    if checkout_state(root) != before:
        raise ValueError("The checkout changed while the packet was read.")
    return {"checkout": describe_status(before), "files": collected}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("status").add_argument("checkout")
    packet = commands.add_parser("payload")
    packet.add_argument("checkout")
    packet.add_argument("files", nargs="+")
    packet.add_argument("--max-bytes", type=int, default=60_000)
    args = parser.parse_args()
    try:
        root = checkout(args.checkout)
        if args.action == "status":
            data = status(root)
        else:
            if args.max_bytes < 1 or len(args.files) != len(set(args.files)):
                raise ValueError("Provide a positive limit and unique paths.")
            data = payload(root, args.files, args.max_bytes)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(data, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
