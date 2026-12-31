#!/usr/bin/env python3
"""Take a hash list of files and folders, and check later that nothing in them changed. Reads only.

  python proof.py take PATH [PATH ...] --out LIST.tsv [--git REPO ...]
  python proof.py check LIST.tsv [--at FOLDER] [--allow PLACE ...]

Take a list before a worker runs and check it after: each file that changed, is gone or is new is named, so
"the worker left everything else unchanged" is proved, not claimed. --allow names a place the worker may change:
a change there is shown as `allowed` and not flagged; a change anywhere else is.

take writes one row per file: root, path, sha256, bytes. A never-open name (one that usually holds a secret, such as
.env or id_rsa: see never_open in apply_reviewed.py) is listed and never opened, so a change inside it is not seen. Nor
is a changed file mode, or an empty folder that came or went inside a listed one. A link or junction is not
followed (cannot decide), and a folder that cannot be read in full is not listed in part.
A folder with no file in it is still in the list, so a file that turns up in it later is seen.
The list is never written over, and never put inside a folder it lists.

check lists the same places again, says how many bytes each place grew or shrank, and names each file that
changed, is gone, or is new; a never-open name that went or came is named too. With --at it checks a copy instead:
the list of one folder, held against another folder (a copy on another drive, a clone, a restored backup, or the
outputs of a program before and after it was simplified). Nothing is deleted, moved or repaired.

--git also records a repository's `git status --porcelain` lines and its pack count (git is run read-only, and not
at all where the repository's own config would run a program). --git alone does not show a commit made by the
worker, or another edit to a file that was already changed; list the repo folder as a PATH too to catch both.

Exit: 0 everything unchanged; 1 something changed, is gone or is new; 2 refused or cannot decide (the list
exists already, cannot be written, cannot be read or names no place; a never-open path; a link; a folder that
cannot be read; a missing path).
"""
import argparse
import os
import re
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from apply_reviewed import git, inside, is_reparse, never_open, safe_stdout, sha256_file

HEAD = ["root", "path", "sha256", "bytes"]
NEVER = "never-open"  # in the sha256 cell: the name is listed, the file is not opened
ONE_FILE = "."        # in the path cell: the root is one file, not a folder
FOLDER = "/"          # in the path cell: the root itself, a folder (so an empty folder is still in the list)
GIT = "git:"          # in front of the root cell: the rows are a repository's git state, not its files
STATUS = "status "    # in the path cell of a git row: one `git status --porcelain` line follows
SHOWN = 20


# Repository settings that make a git read run a program.
# git reads on after a section header's ] on the same line, and skips a byte-order mark at the start of the file.
RISKY_CONFIG = re.compile(r"(?:^|\])[\s\ufeff]*"
                          r"(?:(fsmonitor|hookspath|sshcommand|gitproxy|askpass|textconv|clean|smudge|process)\s*="
                          r"|\[\s*(filter|include|includeif)\b)", re.I | re.M)


class CannotDecide(Exception):
    pass


def git_dirs(top):
    """The git folder of the checkout at top, and its common folder for a worktree; None when unreadable."""
    dotgit = os.path.join(top, ".git")
    if not os.path.lexists(dotgit):
        gitdir = top  # a bare repository
    elif os.path.isdir(dotgit):
        gitdir = dotgit
    else:
        try:
            with open(dotgit, encoding="utf-8", errors="replace") as fh:
                first = fh.readline().strip()
        except OSError:
            return None
        if not first.lower().startswith("gitdir:"):
            return None
        gitdir = os.path.join(top, first[7:].strip())
    dirs = [gitdir]
    common = os.path.join(gitdir, "commondir")
    if os.path.isfile(common):
        try:
            with open(common, encoding="utf-8", errors="replace") as fh:
                dirs.append(os.path.join(gitdir, fh.readline().strip()))
        except OSError:
            return None
    return dirs


def risky_config(top):
    """Names of settings in the checkout's own config that make git run a program; None if unreadable."""
    dirs = git_dirs(top)
    if dirs is None or any(never_open(d, folder=True) for d in dirs):
        return None
    found = set()
    for f in (os.path.join(d, n) for d in dirs for n in ("config", "config.worktree")):
        if os.path.exists(f):
            try:
                with open(f, encoding="utf-8-sig", errors="replace") as fh:
                    text = fh.read()
            except OSError:
                return None
            found |= {(m.group(1) or m.group(2)).lower() for m in RISKY_CONFIG.finditer(text)}
    return sorted(found)


def posix(rel):
    return rel.replace(os.sep, "/")


def names(root):
    """(files, never-open names) under the folder root, as posix paths relative to it."""
    files, never = [], []

    def cannot_list(e):
        raise e

    try:
        for folder, folders, found in os.walk(root, onerror=cannot_list):
            for name in folders + found:
                if is_reparse(os.path.join(folder, name)):
                    raise CannotDecide("%s is a link or junction (where it leads is not followed)"
                                       % os.path.join(folder, name))
                if re.search(r"[\t\r\n]", name):
                    raise CannotDecide("a name in %s holds a tab or a line break: %r" % (folder, name))
            for name in list(folders):
                if never_open(os.path.join(folder, name), folder=True):
                    folders.remove(name)
                    never.append(posix(os.path.relpath(os.path.join(folder, name), root)) + "/")
            for name in found:
                p = os.path.join(folder, name)
                if not os.path.isfile(p):
                    raise CannotDecide("%s is not a plain file" % p)  # a pipe would hold the read for ever
                (never if never_open(p) else files).append(posix(os.path.relpath(p, root)))
    except OSError as e:
        raise CannotDecide("%s cannot be read in full: %s" % (root, e))
    return files, never


def place(path):
    """The absolute path of a file or folder that may be read, or CannotDecide."""
    root = os.path.abspath(path)
    if not os.path.lexists(root):
        raise CannotDecide("no such file or folder: %s" % root)
    if never_open(root, folder=os.path.isdir(root)):
        raise CannotDecide("a never-open path, not opened: %s" % root)
    if re.search(r"[\t\r\n]", root):
        raise CannotDecide("a path holds a tab or a line break: %r" % root)
    if is_reparse(root):
        raise CannotDecide("%s is a link or junction: give the folder it leads to" % root)
    return root


def git_state(top):
    """{"packs": count, "status XY path": "status"} of the repository at top."""
    if not os.path.lexists(os.path.join(top, ".git")):
        raise CannotDecide("--git is not the top of a repository: %s" % top)
    risky = risky_config(top)
    if risky is None or risky:
        raise CannotDecide("git is not run on %s: its config %s" % (
            top, "cannot be read" if risky is None else "would run a program (%s)" % ", ".join(risky)))
    code, up = git(top, "rev-parse", "--show-cdup")  # a broken .git is passed over: git walks up to an outer repository
    if code:
        raise CannotDecide("git rev-parse failed on %s (exit %d)" % (top, code))
    if up.strip():
        raise CannotDecide("--git is not the top of a repository: %s" % top)
    state = {}
    for args in (("count-objects", "-v"), ("status", "--porcelain", "--ignore-submodules=all", "--untracked-files=all")):
        code, text = git(top, *args)
        if code:
            raise CannotDecide("git %s failed on %s (exit %d)" % (args[0], top, code))
        if args[0] == "status":
            state.update((STATUS + line, "status") for line in text.split("\n") if line)
        else:
            state.update(("packs", line[7:].strip()) for line in text.splitlines() if line.startswith("packs: "))
    if "packs" not in state:
        raise CannotDecide("git gave no pack count for %s" % top)
    return state


def take(paths, out, repos=()):
    """Write the hash list of paths to the new file out; return (exit code, message)."""
    rows = []
    try:
        out = os.path.realpath(out)
        if os.path.lexists(out):
            raise CannotDecide("the list exists already: %s" % out)
        for p in dict.fromkeys(map(os.path.abspath, paths)):  # a place given twice is listed once
            root = place(p)
            if os.path.isfile(root):
                rows.append((root, ONE_FILE, sha256_file(root), os.path.getsize(root)))
                continue
            if inside(out, os.path.realpath(root)):
                raise CannotDecide("the list would sit inside a folder it lists: %s" % root)
            files, never = names(root)
            rows.append((root, FOLDER, "folder", 0))
            rows += [(root, f, sha256_file(os.path.join(root, f)), os.path.getsize(os.path.join(root, f)))
                     for f in sorted(files)]
            rows += [(root, f, NEVER, 0) for f in sorted(never)]
        for r in repos:
            top = place(r)
            state = git_state(top)
            rows += [(GIT + top, k, v, 0) for k, v in state.items()]
        data = ("\t".join(HEAD) + "\n" + "".join("%s\t%s\t%s\t%d\n" % r for r in rows)).encode("utf-8", "surrogateescape")
        with open(out, "xb") as fh:
            fh.write(data)
    except (CannotDecide, OSError) as e:
        return 2, "proof: cannot decide, nothing written: %s" % e
    never = sum(1 for r in rows if r[2] == NEVER)
    files = sum(1 for r in rows if r[1] != FOLDER and not r[0].startswith(GIT)) - never
    return 0, "proof: %d files listed%s%s -> %s" % (
        files, ", %d never-open name%s left unopened" % (never, "" if never == 1 else "s") if never else "",
        ", git state of %d repo%s" % (len(repos), "" if len(repos) == 1 else "s") if repos else "", out)


def read_list(path, sizes=None):
    """{root: {path: sha256}} in the list's order (sizes, when given, gets {root: bytes listed}); raises
    CannotDecide when it is not a list this tool wrote."""
    try:
        with open(path, encoding="utf-8", errors="surrogateescape", newline="") as fh:
            lines = fh.read().split("\n")
    except OSError as e:
        raise CannotDecide("the list cannot be read: %s" % e)
    if lines[:1] != ["\t".join(HEAD)] or lines[-1] != "":
        raise CannotDecide("%s is not a list written by `proof.py take`" % path)
    roots = {}
    for n, line in enumerate(lines[1:-1], 2):
        cells = line.split("\t")
        if len(cells) != 4 or not cells[3].isdigit() or not cells[0] or not cells[1]:
            raise CannotDecide("%s line %d is not a row of the list" % (path, n))
        roots.setdefault(cells[0], {})[cells[1]] = cells[2]
        if sizes is not None:
            sizes[cells[0]] = sizes.get(cells[0], 0) + int(cells[3])
    if not roots:
        raise CannotDecide("%s names no place, so there is nothing to hold" % path)
    return roots


def compare(root, listed):
    """One listed root against what is at root now: (same, changed, gone, new, how many files were listed, how
    many never-open names are still there)."""
    if never_open(root, folder=list(listed) != [ONE_FILE]):
        raise CannotDecide("a never-open path, not opened: %s" % root)
    want = {p: sha for p, sha in listed.items() if sha != NEVER and p != FOLDER}
    never = {p for p, sha in listed.items() if sha == NEVER}
    if list(listed) == [ONE_FILE]:
        name = os.path.basename(root)
        if os.path.lexists(root) and is_reparse(root):
            raise CannotDecide("%s is now a link or junction (where it leads is not followed)" % root)
        if not os.path.isfile(root):
            return [], [], [name], [], 1, 0
        same = sha256_file(root) == want[ONE_FILE]
        return ([name] if same else []), ([] if same else [name]), [], [], 1, 0
    if os.path.lexists(root) and is_reparse(root):
        raise CannotDecide("%s is now a link or junction (where it leads is not followed)" % root)
    if not os.path.isdir(root):
        return [], [], sorted(set(want) | never) or [FOLDER], [], len(want), 0
    files, never_now = names(root)
    now, never_now = set(files), set(never_now)
    both = sorted(now & set(want))
    changed = [p for p in both if sha256_file(os.path.join(root, p)) != want[p]]
    return (sorted(set(both) - set(changed)), changed, sorted((set(want) - now) | (never - never_now)),
            sorted((now - set(want)) | (never_now - never)), len(want), len(never & never_now))


def size_of(root):
    """The bytes at root now: one file, or every file under a folder (never-open ones not counted, as listed)."""
    if os.path.isfile(root):
        return os.path.getsize(root)
    if not os.path.isdir(root):
        return 0
    return sum(os.path.getsize(os.path.join(root, f)) for f in names(root)[0])


def compare_git(top, listed):
    """A repository's listed git state against now, as (kind, text, full path) changes."""
    if never_open(top, folder=True):
        raise CannotDecide("a never-open path, not opened: %s" % top)
    now = git_state(top)
    moved = []
    if now["packs"] != listed.get("packs"):
        moved.append(("changed", "packs %s -> %s" % (listed.get("packs"), now["packs"]),
                      [os.path.join(git_dirs(top)[-1], "objects", "pack")]))
    was = {k for k in listed if k.startswith(STATUS)}
    is_now = {k for k in now if k.startswith(STATUS)}
    for kind, keys in (("gone", was - is_now), ("new", is_now - was)):
        for key in sorted(keys):
            # "XY path", or "XY old -> new": every path named must be allowed
            named = key[len(STATUS) + 3:].split(" -> ")
            moved.append((kind, key, [os.path.join(top, n.strip('"')) for n in named]))
    return moved


def within(full, places):
    full = os.path.abspath(full)
    return any(os.path.normcase(full) == os.path.normcase(p) or inside(full, p) for p in places)


def check(path, at=None, allow=()):
    """Hold the list at path against the disk, or against the copy at `at`; return (exit code, report lines).
    A change inside a place named in allow is shown and not flagged."""
    try:
        sizes = {}
        roots = read_list(path, sizes)
        if at is not None:
            if len(roots) != 1 or ONE_FILE in next(iter(roots.values())):
                raise CannotDecide("--at needs a list of one folder; %s lists %d places" % (path, len(roots)))
            if not os.path.isdir(at):
                raise CannotDecide("--at is not a folder that is there: %s" % at)
            sizes = {os.path.abspath(at): next(iter(sizes.values()))}
            roots = {os.path.abspath(at): next(iter(roots.values()))}
        out, bad, unread = [], 0, 0
        if any(not str(p).strip() for p in allow):
            raise CannotDecide("--allow was given an empty value, which names no place")
        allow = [os.path.abspath(p) for p in allow]
        for root, listed in roots.items():
            if root.startswith(GIT):
                moved = compare_git(root[len(GIT):], listed)
                # the list itself is not a change: `take` read the status before it wrote the list, so a list in the
                # repository comes back as one new untracked line; only that line, naming only that file, is dropped
                own = os.path.normcase(os.path.abspath(path))
                moved = [m for m in moved if not (m[0] == "new" and m[1].startswith(STATUS + "?? ") and len(m[2]) == 1
                                                  and os.path.normcase(os.path.abspath(m[2][0])) == own)]
                out.append("%s: %s" % (root, "CHANGED" if moved else "unchanged"))
            else:
                same, changed, gone, new, total, never = compare(root, listed)
                moved = [(kind, p, [root if p == FOLDER or list(listed) == [ONE_FILE] else os.path.join(root, p)])
                         for kind, found in (("changed", changed), ("gone", gone), ("new", new)) for p in found]
                grown = size_of(root) - sizes[root]
                unread += never
                out.append("%s: %s | same %d of %d | changed %d | gone %d | new %d%s%s" % (
                    root, "CHANGED" if moved else "unchanged", len(same), total, len(changed), len(gone), len(new),
                    " | never-open, not hashed %d" % never if never else "",
                    " | %s %d bytes" % ("grew" if grown > 0 else "shrank", abs(grown)) if grown else ""))
            flagged, allowed = [], []
            for kind, text, fulls in moved:
                if allow and all(within(f, allow) for f in fulls):
                    allowed.append("    allowed, %s: %s" % (kind, text))
                else:
                    flagged.append("    %s: %s" % (kind, text))
            bad += len(flagged)
            for lines in (flagged, allowed):  # the flagged first, so allowed changes never crowd them out
                out += lines[:SHOWN]
                if len(lines) > SHOWN:
                    out.append("    and %d more" % (len(lines) - SHOWN))
    except (CannotDecide, OSError) as e:
        return 2, ["proof: cannot decide: %s" % e]
    out.append("everything unchanged%s: %s" % (" outside the allowed places" if allow else "", "NO" if bad else "yes") + (
        " (%d never-open name%s not hashed)" % (unread, "" if unread == 1 else "s") if unread else ""))
    return (1 if bad else 0), out


def main(argv=None):
    safe_stdout()
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0],
                                 epilog="Exit: 0 everything unchanged; 1 something changed, is gone or is new; "
                                        "2 refused or cannot decide.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("take", help="write the hash list")
    t.add_argument("paths", nargs="+", metavar="PATH", help="a folder (every file under it) or one file")
    t.add_argument("--out", required=True, help="the list to write; must not exist, and not inside a listed folder")
    t.add_argument("--git", action="append", default=[], metavar="REPO",
                   help="also record this repository's git status and pack count (repeatable)")
    c = sub.add_parser("check", help="hold the list against the disk, or against a copy")
    c.add_argument("list")
    c.add_argument("--at", metavar="FOLDER", help="check this folder (a copy) against a list of one folder")
    c.add_argument("--allow", action="append", default=[], metavar="PLACE",
                   help="a file or folder the run may change; changes anywhere else are flagged (repeatable)")
    a = ap.parse_args(argv)
    if a.cmd == "take":
        code, message = take(a.paths, a.out, a.git)
        print(message)
        return code
    code, lines = check(a.list, a.at, a.allow)
    print("\n".join(lines))
    return code


if __name__ == "__main__":
    sys.exit(main())
