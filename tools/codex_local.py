"""Read a named checkout or pack explicitly chosen tracked text for a Codex handoff."""
import argparse
import json
from pathlib import Path, PureWindowsPath
import subprocess
import sys


def git(root, *args):
    return subprocess.check_output(
        ["git", "--no-optional-locks", "-C", str(root), *args],
        stdin=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=15,
    )


def checkout(raw):
    root = Path(raw).resolve(strict=True)
    actual = Path(git(root, "rev-parse", "--show-toplevel").decode("utf-8").strip()).resolve()
    if actual != root:
        raise ValueError("Name the checkout root.")
    return root


def status(root):
    revision = git(root, "rev-parse", "HEAD").decode().strip()
    entries = git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    return {"revision": revision, "working_tree_clean": not entries}


def payload(root, names, limit):
    tracked = set(git(root, "ls-files", "-z", "--", *names).decode("utf-8").split("\0"))
    remaining = limit
    collected = []
    for name in names:
        relative = Path(name)
        windows = PureWindowsPath(name)
        if (name not in tracked or relative.is_absolute() or windows.drive
                or ".." in relative.parts or "\\" in name or ":" in name):
            raise ValueError("Use exact tracked paths with forward slashes.")
        file = root / relative
        if file.resolve(strict=True) != file or not file.is_file():
            raise ValueError("A selected path is indirect or is not a regular file.")
        size = file.stat().st_size
        if size > remaining:
            raise ValueError("The selected files exceed the packet size.")
        data = file.read_bytes()
        if len(data) != size or b"\0" in data:
            raise ValueError("A selected file is binary or changed during the read.")
        collected.append({"path": name, "text": data.decode("utf-8-sig")})
        remaining -= size
    return {"checkout": status(root), "files": collected}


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
