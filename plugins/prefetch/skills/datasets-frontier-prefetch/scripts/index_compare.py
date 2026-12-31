"""Say which files of folder A have an identical copy in folder B or in a Git clone, and list near-copies.

  index_compare.py --a ROOT INDEX --b ROOT INDEX [--b ROOT INDEX ...] [--skip FOLDER] [--names] [--near]
  index_compare.py --a ROOT INDEX --git CLONE [--git CLONE ...] [--heads] [--refs pushed|branches|all] [--crlf-ok]
  index_compare.py --a ROOT INDEX --near

It reads indexes made by count.py build ROOT INDEX, and it only reads: no network, no fetch, no model, and nothing
in a compared folder, an index or a clone is changed or deleted. Keep each index outside the folder it lists.

--b compares bytes (SHA-256), never names. A file is opened only when its size is on both sides, or when A holds
two files of one size and the index has no hash for them. A may lie inside B: a file of A is never its own copy.
--skip names a folder inside B that never counts, such as one that is about to be deleted.

--git compares git blob hashes, and each match is read back from the clone to prove it is still whole. By default it looks in the whole history of the clone's remote-tracking refs, as of
its last fetch, so a commit that was never pushed does not count. --heads looks at the files on every branch head
instead, local branches included, and says which branch and path. --refs sets which refs count: pushed (refs of a
remote on another computer), branches (every remote-tracking and local branch) or all.

--near lists files that are nearly the same: files of A with no copy in B beside files of B, or files of A beside
each other when no --b is given. It uses MinHash over 5-word shingles, so a similarity is an estimate. Each pair says
what differs, true/false flips first. Planted copies are checked before the scan. It never changes the exit code of --b.

Every file of A gets one verdict:
  same       an identical file is there (the row says where)
  crlf       in the clone once its CRLF line ends are turned to LF. Counts as missing unless --crlf-ok
  differs    --heads only: no copy on a branch head, and the same path there holds other content
  only       no identical file there
  repeat     no identical file in B, but an identical file earlier in A (the row says which)
  named      a secret-looking name, not opened: --names found the same name and size in B. Not proof
  closed     a secret-looking name, not opened
  undecided  changed since the index, gone, online-only or unreadable, or its possible copy was: a file of its size
             in B, or its blob in the clone
  unlisted   in A now and not in its index. A folder that cannot be listed ends in a slash

Exit 0: every file of A has an identical file there (with --near alone: the pairs were listed). Exit 1: at least one
file of A has none. Exit 2: not decided, or refused.
"""
import argparse
from collections import Counter, OrderedDict, defaultdict
import difflib
import hashlib
import itertools
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import count  # noqa: E402  (the index form, the folder walk and the cloud-file rule)
import packet  # noqa: E402  (the secret-name rules and the folders never packed)

VERDICTS = ("same", "crlf", "differs", "only", "repeat", "named", "closed", "undecided", "unlisted")
MEANS = {"same": "an identical file is there",
         "crlf": "there once CRLF line ends are turned to LF",
         "differs": "no copy on a branch head, and the same path there holds other content",
         "only": "no identical file there",
         "repeat": "no identical file there, but an identical file earlier in A (1 of each is needed)",
         "named": "secret-looking name, not opened: a file of the same name and size is in B (not proof)",
         "closed": "secret-looking name, not opened",
         "undecided": "changed since the index, gone, online-only or unreadable, or its possible copy was",
         "unlisted": "in A now and not in its index: not compared"}
MISSING = ("differs", "only", "repeat")
UNSURE = ("named", "closed", "undecided", "unlisted")
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
CONTROL = re.compile(r"[\x00-\x1f\x80-\x9f\u2028-\u202e\u2066-\u2069]")    # line ends, terminal codes, direction marks
ESCAPE = re.compile(CONTROL.pattern[:-1] + r"\ud800-\udfff]")
LINK_CAP = 4096                                        # a longer blob is no link: no system takes such a target

BINS, BANDS = 64, 32                                   # MinHash values a file, and groups they are looked up in
BAND = BINS // BANDS
BUCKET_CAP = 2000                                      # files of one side compared inside one band
MIN_WORDS = 25                                         # fewer words are too few to estimate a similarity
TEXT_CAP = 32 << 20                                    # a larger file is not read for near-copies
DIFF_LINES = 20000                                     # a longer changed part is not compared line by line
DIFF_PAIRS = 1000                                      # pairs compared line by line, the most similar first
SHOWN = 5                                              # differences printed for one pair
THRESHOLDS = (0.1, 0.9)                                # the range the planted copies can prove
HIDDEN = "(hidden: may hold a password or token)"
SWITCH = frozenset(("true", "false", "0", "1", "on", "off", "yes", "no"))


class Refused(ValueError):
    """The run cannot start as asked."""


# ---- one listed file -------------------------------------------------------------------------------------------------

def full_path(root, rel):
    return os.path.join(str(root), *rel.split("/"))


def as_listed(full, size, mtime):
    """True when the file on disk is still the one the index listed. Nothing is opened and no link is followed."""
    try:
        st = os.lstat(full)
    except OSError:
        return False
    return stat.S_ISREG(st.st_mode) and (st.st_size, st.st_mtime_ns) == (size, mtime)


def open_listed(full, size, mtime):
    """The open file, or None when it is not the listed file any more, is online-only (a read would download it) or
    cannot be opened."""
    try:
        st = os.lstat(full)
        if not stat.S_ISREG(st.st_mode) or (st.st_size, st.st_mtime_ns) != (size, mtime) or count.online_only(st, full):
            return None
        return open(full, "rb", opener=lambda p, flags: os.open(p, flags | getattr(os, "O_NOFOLLOW", 0)))
    except OSError:
        return None


def digest_of(full, size, mtime):
    """The SHA-256 of a listed file, or None when open_listed refuses it or the read does not give its whole size."""
    fh = open_listed(full, size, mtime)
    if fh is None:
        return None
    h, seen = hashlib.sha256(), 0
    try:
        with fh:
            while block := fh.read(count.BLOCK):
                h.update(block)
                seen += len(block)
    except OSError:
        return None
    return h.hexdigest() if seen == size else None


def lf_blocks(fh):
    """The file's bytes with CRLF turned to LF. A CR at the end of a block waits for the next block."""
    held = b""
    while block := fh.read(count.BLOCK):
        block = held + block
        held = b"\r" if block.endswith(b"\r") else b""
        yield (block[:-1] if held else block).replace(b"\r\n", b"\n")
    yield held


def blob_ids(full, size, mtime, formats):
    """({hash name: git blob id}, the same with CRLF turned to LF or {}) for a listed file, or None."""
    fh = open_listed(full, size, mtime)
    if fh is None:
        return None

    def ids(length, blocks):
        hashes, seen = {name: hashlib.new(name, b"blob %d\0" % length) for name in formats}, 0
        for block in blocks:
            seen += len(block)
            for h in hashes.values():
                h.update(block)
        return {name: h.hexdigest() for name, h in hashes.items()} if seen == length else None
    try:
        with fh:
            pairs, before, binary = 0, b"", False

            def counted():
                nonlocal pairs, before, binary
                while block := fh.read(count.BLOCK):
                    binary = binary or not before and b"\0" in block[:8000]
                    pairs += block.count(b"\r\n") + (before == b"\r" and block[:1] == b"\n")
                    before = block[-1:]
                    yield block
            raw = ids(size, counted())
            if raw is None:
                return None
            if not pairs or binary:
                return raw, {}
            fh.seek(0)
            return raw, ids(size - pairs, lf_blocks(fh)) or {}
    except OSError:
        return None


# ---- folders and indexes ---------------------------------------------------------------------------------------------

def real_folder(path):
    """The one spelling of a folder: links, short names and letter case as the disk holds them."""
    path = Path(path).resolve()
    return count.disk_spelling(path) if path.is_dir() else path


def plain(path):
    r"""normcase, without the \\?\ form realpath keeps when it was given one."""
    path = os.path.normcase(str(path))
    if os.name == "nt" and path.startswith("\\\\?\\"):
        path = "\\\\" + path[8:] if path.startswith("\\\\?\\unc\\") else path[4:]
    return path


def under(path, folders):
    """True when path is one of the folders or lies inside one."""
    path = plain(path)
    return any(path == f or path.startswith(f.rstrip("\\/") + os.sep) for f in map(plain, folders))


def read_index(root, index):
    """[(path, size, mtime, closed?, hash or None)] in the index's order. A hash counts only when it was made for the
    size and time the list gives. closed: count.py's secret mark, or today's secret-name rule."""
    files, hashes = count.load(index)
    above = Path(root).parts
    return [(rel, size, mtime, secret or packet.secret_path(above + tuple(rel.split("/"))),
             hashes[rel][2] if hashes.get(rel, ())[:2] == (size, mtime) else None) for rel, size, mtime, secret in files]


def checked_folder(root, index):
    """The folder in its one spelling, once its index is known to be its own and readable. Else Refused."""
    if not Path(index, "files.tsv").is_file():
        raise Refused(f"no index at {index} (no files.tsv there). Make one: count.py build ROOT INDEX")
    try:
        root = count.bind_root(root, index, create=False)
    except ValueError as exc:
        raise Refused(f"{root} with {index}: {exc}. Make one: count.py build ROOT INDEX") from None
    try:
        files, _ = count.load(index)
    except ValueError:
        raise Refused(f"files.tsv in {index} is not in the form count.py writes. Run the count again") from None
    if not files and any(not under(full_path(root, f[0]), [real_folder(index)]) for f in count.walk(root)):
        raise Refused(f"{index} lists no files, but {root} holds some. Run the count again")
    return root


def listed_again(root, listed, facts):
    """[(path, bytes)] for what A holds now and its index does not list. A is walked by count.py's own rules: names
    only, no link followed. A folder that cannot be listed is given with a slash after it and 0 bytes.
    Names are held against the index by count, so README.md beside a listed readme.md is a second file."""
    skipped, unread = Counter(), set()
    found = count.walk(root, skipped=skipped, unread=unread)
    known, exact, now = Counter(os.path.normcase(rel) for rel in listed), set(listed), defaultdict(list)
    for rel, size, *_ in found:
        now[os.path.normcase(rel)].append((rel, size))
    late = [(rel + "/", 0) for rel in unread]
    for key, names in now.items():
        late += sorted(names, key=lambda n: (n[0] in exact, n))[:max(len(names) - known[key], 0)]
    facts["a_now"], facts["a_unlisted"] = len(found), len(late)
    facts["a_links"] = skipped["links"]
    facts["a_unnamed"] = skipped["line breaks"] + skipped["system folders"]
    return sorted(late)


# ---- A against B -----------------------------------------------------------------------------------------------------

def compare(a, bs, skip=(), names=False):
    """(rows, facts). a is (root, index), bs is [(root, index)], every root as checked_folder gives it.
    A row is (verdict, bytes, sha256 or "", path, where), one for each file of A in the index's order."""
    a_root = a[0]
    listed = read_index(*a)
    sizes_a = {size for _, size, _, closed, _ in listed if not closed}
    outside = [*skip, a_root]
    facts = Counter()
    in_b, named_b, sizes_b, unread = {}, {}, set(), set()
    for b_root, b_index in bs:
        for rel, size, mtime, closed, _ in read_index(b_root, b_index):
            full = full_path(b_root, rel)
            # A row can lead into A or a --skip folder through a link made since the count: not a copy either.
            if under(full, outside) or not closed and size in sizes_a and under(os.path.realpath(full), outside):
                facts["b_skipped"] += 1
                continue
            facts["b_listed"] += 1
            if closed:
                facts["b_closed"] += 1
                named_b.setdefault((os.path.basename(full).lower(), size), full)
                continue
            if size not in sizes_a:
                continue                               # no file of A has this size: it cannot be a copy, so not opened
            sizes_b.add(size)
            digest = digest_of(full, size, mtime)
            if digest is None:
                facts["b_undecided"] += 1
                unread.add(size)
            else:
                facts["hashed"] += 1
                in_b.setdefault(digest, (full, mtime))

    # First pass: closed names, files with a copy in B, and the rest, which wait for the repeat check.
    rows, waiting = [None] * len(listed), defaultdict(list)
    for i, (rel, size, mtime, closed, index_hash) in enumerate(listed):
        full = full_path(a_root, rel)
        if closed:
            hit = named_b.get((os.path.basename(full).lower(), size)) if names else None
            rows[i] = ("named" if hit else "closed", size, "", rel, hit or "")
        elif size in sizes_b:
            digest = digest_of(full, size, mtime)
            facts["hashed"] += digest is not None
            if digest is None:
                rows[i] = ("undecided", size, "", rel, "")
            elif digest in in_b:
                rows[i] = ("same", size, digest, rel, in_b[digest][0])
            else:
                waiting[size].append((i, rel, full, mtime, digest, index_hash))
        elif as_listed(full, size, mtime):
            waiting[size].append((i, rel, full, mtime, "", index_hash))
        else:
            rows[i] = ("undecided", size, "", rel, "")

    # Second pass: a file with no copy in B is `only`, or a `repeat` of an earlier file of A with the same bytes.
    for size, group in waiting.items():
        if size in unread:                             # a file of this size in B was not read: it may have been the copy
            for i, rel, _, _, digest, _ in group:
                rows[i] = ("undecided", size, digest, rel, "")
            continue
        keys = [digest for *_, digest, _ in group]
        if len(group) > 1 and not all(keys):
            keys = [index_hash for *_, index_hash in group]
            if not all(keys):                          # the count was stopped before it hashed: read them now
                keys = [digest_of(full, size, mtime) for _, _, full, mtime, _, _ in group]
                facts["hashed"] += sum(1 for k in keys if k)
        first = {}
        for (i, rel, _, _, digest, _), key in zip(group, keys):
            if len(group) > 1 and key is None:
                rows[i] = ("undecided", size, "", rel, "")
                continue
            digest = digest or (key if key and len(key) == 64 else "")
            if key and key in first:
                rows[i] = ("repeat", size, digest, rel, first[key])
            else:
                first.setdefault(key, rel)
                rows[i] = ("only", size, digest, rel, "")

    # A long pass can outlast a copy or an edit, so both ends of each match are checked again.
    checked_b = {}
    for i, (verdict, size, digest, rel, where) in enumerate(rows):
        if verdict != "same":
            continue
        if digest not in checked_b:
            checked_b[digest] = as_listed(where, size, in_b[digest][1])
            facts["b_undecided"] += not checked_b[digest]
        full = full_path(a_root, rel)
        if not as_listed(full, size, listed[i][2]):
            rows[i] = ("undecided", size, "", rel, "")
        elif not checked_b[digest] or plain(os.path.realpath(full)) == plain(os.path.realpath(where)):
            rows[i] = ("undecided", size, digest, rel, "")   # the copy went, or this row leads through a link to it
    return rows + [("unlisted", size, "", rel, "") for rel, size in listed_again(a_root, [f[0] for f in listed], facts)], facts


# ---- A against Git clones --------------------------------------------------------------------------------------------

def off_machine(url):
    """True for an address on another computer: a URL other than file://, or host:path. A folder is not."""
    if re.match(r"(?i)[a-z][a-z0-9+.-]*://", url):
        return not url.lower().startswith("file:")
    return re.match(r"(?:[^\s/\\:]+@)?[\w.-]{2,}:(?!:)", url) is not None


def git_bytes(repo, *args, stdin=""):
    """Git's output in blocks. Nothing the repository configures is run, nothing is written, nothing fetched."""
    quiet = ["-c", "core.fsmonitor=false", "-c", "core.quotePath=false", "-c", "core.longpaths=true",
             "-c", "core.hooksPath=" + os.devnull]
    # A hook sets GIT_DIR and others to its own repository. The user's own configuration files still count.
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_") or k.upper().startswith("GIT_CONFIG")}
    env.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0", GIT_PAGER="cat")
    with tempfile.TemporaryFile() as given, tempfile.TemporaryFile() as err:
        given.write(stdin.encode())
        given.seek(0)
        try:
            run = subprocess.Popen(["git", "--no-pager", "--no-replace-objects", *quiet, "-C", str(repo), *args],
                                   stdin=given, stdout=subprocess.PIPE, stderr=err, env=env, creationflags=NO_WINDOW)
        except OSError as exc:
            raise Refused(f"git could not start: {exc}") from None
        with run:
            while block := run.stdout.read1(count.BLOCK):
                yield block
        if run.returncode:
            err.seek(0)
            said = err.read(2000).decode("utf-8", "replace").strip().splitlines()
            raise Refused(f"git {args[0]} failed in {repo}: {said[0] if said else run.returncode}")


def git_lines(repo, *args, stdin="", end=b"\n"):
    """Git's output, record by record."""
    held = []                                          # the parts of a record whose end has not come yet
    for block in git_bytes(repo, *args, stdin=stdin):
        first, *more = block.split(end)
        held.append(first)
        for part in more:
            yield b"".join(held).decode("utf-8", "surrogateescape")
            held = [part]
    if rest := b"".join(held):
        yield rest.decode("utf-8", "surrogateescape")


def read_back(clone, oids):
    """(readable, may be a link, broken): the blobs of oids whose content the clone can read and that hash to their own
    id, those of them short enough, on one line, to be the target of a link stored in Git, and those that are missing or
    hold something else. Git stops at a blob it cannot unpack: that one and those after it are in none of the three."""
    good, linkish, bad = set(), set(), set()
    blocks, held = git_bytes(clone.path, "cat-file", "--batch", "--buffer", stdin="".join(f"{o}\n" for o in oids)), b""
    try:
        while True:
            while b"\n" not in held:
                held += next(blocks)
            head, _, held = held.partition(b"\n")
            oid, *rest = head.decode("ascii", "replace").split(" ")
            if len(rest) != 2:
                bad.add(oid)                           # "<id> missing"
                continue
            left = size = int(rest[1])
            h, short = hashlib.new(clone.format, b"blob %d\0" % size), b""
            while left:
                held = held or next(blocks)
                part, held = held[:left], held[left:]
                h.update(part)
                left -= len(part)
                if size <= LINK_CAP:
                    short += part
            while not held:
                held = next(blocks)
            held = held[1:]                            # the line end Git puts after each content
            if h.hexdigest() == oid:
                good.add(oid)
                if short and b"\n" not in short and b"\0" not in short:
                    linkish.add(oid)
            else:
                bad.add(oid)
    except (StopIteration, Refused):                   # Git stops at a blob it cannot unpack
        blocks.close()
    return good, linkish, bad


def readable_blobs(clone, oids):
    """(readable, may be a link) for all of oids. Git answers in order, so the first one with no answer is the one that
    stopped it: the rest are asked for again without it."""
    good, linkish, rest = set(), set(), sorted(oids)
    while rest:
        fine, short, bad = read_back(clone, rest)
        good |= fine
        linkish |= short
        rest = [oid for oid in rest if oid not in fine and oid not in bad][1:]
    return good, linkish


def stored_as_file(clone, oids):
    """{blob id: a path} for those of oids that a commit or tree of the refs holds as a file, not only as a link."""
    found, commits = {}, "".join(f"{r[1]}\n" for r in clone.refs if r[2] == "commit")
    for tree in {r[1] for r in clone.refs if r[2] == "tree"}:
        for record in git_lines(clone.path, "ls-tree", "-r", "-z", "--full-tree", tree, end=b"\0"):
            meta, _, path = record.partition("\t")
            mode, _, blob = meta.split(" ")
            if mode.startswith("100") and blob in oids:
                found.setdefault(blob, path)
    if not commits or len(found) == len(oids):
        return found
    every = "".join(f"{oid}\n" for oid in git_lines(clone.path, "rev-list", "--stdin", stdin=commits))
    changes = git_lines(clone.path, "diff-tree", "--stdin", "--root", "-r", "-m", "-z", "--raw", "--no-abbrev", "--no-renames",
                        "--no-ext-diff", "--no-commit-id", stdin=every, end=b"\0")
    for change, path in zip(changes, changes):         # ":old-mode new-mode old-id new-id letter", then the path
        _, mode, _, blob, _ = change.split(" ")
        if mode.startswith("100") and blob in oids:
            found.setdefault(blob, path)
            if len(found) == len(oids):
                changes.close()
                break
    return found


def open_clone(path, refs):
    """The clone's hash name and the refs that count, as (rank, object id, type, short name) with the best rank first.
    Rank 0 is a default branch, 1 another remote-tracking branch, 2 a local branch and 3 any other ref."""
    if not os.path.isdir(path):
        raise Refused(f"no such folder: {path}")
    config = [line.partition("\n") for line in git_lines(path, "config", "--list", "-z", end=b"\0")]
    remotes, fmt = defaultdict(list), "sha1"
    bare = next(git_lines(path, "rev-parse", "--is-bare-repository")) == "true"   # no repository here: refused
    for key, _, value in config:
        if key == "extensions.partialclone" or key.startswith("remote.") and key.endswith(".promisor") and value.lower() not in ("false", "no", "0", "off"):
            raise Refused(f"{path} is a partial clone: it does not hold every file, and reading it could fetch the rest")
        if key == "extensions.objectformat":
            fmt = value.lower()
        if key.startswith("remote.") and key.endswith(".url"):
            remotes[key[len("remote."):-len(".url")]].append(value)
    if fmt not in ("sha1", "sha256"):
        raise Refused(f"{path} uses an object format this script does not know: {fmt}")
    away = {name for name, urls in remotes.items() if all(map(off_machine, urls))}
    if refs == "pushed" and not away:
        raise Refused(f"{path} has no remote on another computer, so nothing in it is known to be pushed. "
                      "Use --refs branches or --refs all to look in its own refs")
    found = []
    for line in git_lines(path, "for-each-ref", "--format=%(objectname) %(objecttype) %(*objecttype) %(refname) %(symref)"):
        oid, kind, peeled, name, symref = line.split(" ")
        found.append((oid, peeled or kind, name, symref))
    defaults = {symref for *_, name, symref in found if symref and name.startswith("refs/remotes/")}
    if bare or not any(name.startswith("refs/remotes/") for _, _, name, _ in found):
        try:                                           # a bare or mirror clone: its own HEAD names the default branch
            defaults = set(git_lines(path, "symbolic-ref", "-q", "HEAD"))
        except Refused:
            pass                                       # a detached HEAD: no default branch is known
    shown = os.path.abspath(path)
    own = [shown, os.path.join(shown, next(git_lines(path, "rev-parse", "--git-common-dir")))]
    if next(git_lines(path, "rev-parse", "--is-inside-work-tree")) == "true":
        top = os.path.normpath(next(git_lines(path, "rev-parse", "--show-toplevel")))
        if under(real_folder(path), [real_folder(top)]):   # a folder inside a clone stands for the whole clone
            own.append(top)
            shown = shown if real_folder(shown) == real_folder(top) else top
    shallow = next(git_lines(path, "rev-parse", "--is-shallow-repository")) == "true"
    use = []
    for oid, kind, name, symref in found:
        tracked = name.startswith("refs/remotes/")
        if symref:
            continue                                   # another name for a branch that is listed itself
        if refs == "pushed":
            owner = max((r for r in remotes if name.startswith(f"refs/remotes/{r}/")), key=len, default=None)
            if owner not in away:
                continue
        elif refs == "branches" and not tracked and not name.startswith("refs/heads/"):
            continue
        rank = 0 if name in defaults else 1 if tracked else 2 if name.startswith("refs/heads/") else 3
        use.append((rank, oid, kind, name[len("refs/"):]))
    if not use:
        raise Refused(f"{path} has no refs to look in (--refs {refs}). Was it ever fetched?")
    return SimpleNamespace(path=shown, format=fmt, refs=sorted(use), own=own, shallow=shallow)


def git_compare(a, clones, heads=False):
    """(rows, facts) as compare() gives, with the git blob id in place of the SHA-256."""
    root = a[0]
    listed, facts = read_index(*a), Counter()
    formats = {c.format for c in clones}
    ids = {}
    for rel, size, mtime, closed, _ in listed:
        if not closed:
            ids[rel] = blob_ids(full_path(root, rel), size, mtime, formats)
            facts["hashed"] += ids[rel] is not None
    wanted = {oid for got in ids.values() if got for part in got for oid in part.values()}
    places, at_path = defaultdict(list), {}            # blob id -> [(rank, path, where)]; path -> where it holds a blob
    broken = set()                                     # wanted blobs that a clone lists and cannot give back
    for clone in clones:
        hits = defaultdict(list)
        if not heads:
            for line in git_lines(clone.path, "rev-list", "--objects", "--stdin", stdin="".join(f"{r[1]}\n" for r in clone.refs)):
                oid, _, path = line.partition(" ")
                if oid in wanted and oid not in places:
                    hits[oid].append((0, path, f"{clone.path}: {path}"))
        seen = set()
        for rank, oid, kind, name in clone.refs if heads else ():
            if oid in seen or kind not in ("commit", "tree"):
                continue
            seen.add(oid)
            for record in git_lines(clone.path, "ls-tree", "-r", "-z", "--full-tree", oid, end=b"\0"):
                meta, _, path = record.partition("\t")
                mode, _, blob = meta.split(" ")
                if not mode.startswith("100"):
                    continue                           # a link or a submodule is not a file
                if blob in wanted:
                    hits[blob].append((rank, path, f"{clone.path} {name}:{path}"))
                if path in ids and (path not in at_path or rank < at_path[path][0]):
                    at_path[path] = (rank, f"{clone.path} {name}:{path}")
        good, linkish = readable_blobs(clone, set(hits))
        broken |= set(hits) - good
        files = stored_as_file(clone, linkish) if linkish and not heads else {}
        for oid in good:
            if heads or oid not in linkish:
                places[oid] += hits[oid]
            elif oid in files:                         # the history lists a blob without saying file or link
                places[oid].append((0, files[oid], f"{clone.path}: {files[oid]}"))
    rows = []
    for rel, size, mtime, closed, _ in listed:
        got = ids.get(rel)
        if closed or not got:
            rows.append(("closed" if closed else "undecided", size, "", rel, ""))
            continue
        raw, lf = got
        first = raw.get("sha1") or raw["sha256"]
        for verdict, part in (("same", raw), ("crlf", lf)):
            hits = [p for oid in part.values() for p in places.get(oid, ())]
            if hits:
                rank, _, where = min(hits, key=lambda p: (p[0], p[1] != rel))
                facts[f"rank{rank}"] += 1
                rows.append((verdict, size, first, rel, where))
                break
        else:
            if any(oid in broken for part in got for oid in part.values()):
                facts["git_broken"] += 1
                rows.append(("undecided", size, first, rel, ""))
                continue
            rows.append(("differs", size, first, rel, at_path[rel][1]) if rel in at_path else ("only", size, first, rel, ""))
        if not as_listed(full_path(root, rel), size, mtime):
            rows[-1] = ("undecided", size, "", rel, "")      # edited while the clones were read
    return rows + [("unlisted", size, "", rel, "") for rel, size in listed_again(root, [f[0] for f in listed], facts)], facts


# ---- near-copies -----------------------------------------------------------------------------------------------------

def norm(text):
    """The words alone: case, punctuation, spacing and line ends folded."""
    return " ".join(re.sub(r"[^\w\s]", " ", text.lower()).split())


def signature(words):
    """One-permutation MinHash over 5-word shingles: 64 values of 32 bits, an empty one filled from the next."""
    if len(words) < MIN_WORDS:
        return None
    bins = [None] * BINS
    for i in range(len(words) - 4):
        h = int.from_bytes(hashlib.blake2b(" ".join(words[i:i + 5]).encode("utf-8", "replace"), digest_size=8).digest(), "little")
        b, v = h & (BINS - 1), h >> 32
        if bins[b] is None or v < bins[b]:
            bins[b] = v
    out = []
    for i in range(BINS):
        j, k = i, 0
        while bins[j] is None:
            j, k = (j + 1) % BINS, k + 1
        out.append((bins[j] ^ (k * 0x9E3779B1)) & 0xFFFFFFFF)
    return tuple(out)


def similarity(a, b):
    return sum(x == y for x, y in zip(a, b)) / BINS


def dotted(text):
    """The words with a dot before a digit (1.0.1, v1.0), in order: a 0 or 1 inside one is not a switch."""
    return re.findall(r"\b\w+(?:\.\d\w*)+", text.lower())


def read_text(doc):
    """(text, SHA-256) of a listed file, or None when it changed, is binary or too big, or cannot be read."""
    fh = open_listed(doc.full, doc.size, doc.mtime) if doc.size <= TEXT_CAP else None
    if fh is None:
        return None
    try:
        with fh:
            raw = fh.read(4096)
            if b"\0" in raw:
                return None
            raw += fh.read()
    except OSError:
        return None
    if len(raw) != doc.size:
        return None
    return raw.decode("utf-8", "replace").replace("\r\n", "\n"), hashlib.sha256(raw).hexdigest()


def documents(files, facts):
    """What near_pairs needs of each text file in [(name, full path, size, mtime)]. The first of each set of identical
    files stands for all of them. No text is kept."""
    docs, seen = [], set()
    for name, full, size, mtime in files:
        doc = SimpleNamespace(name=name, full=full, size=size, mtime=mtime)
        got = read_text(doc)
        if got is None:
            facts["near_skipped"] += 1
            continue
        facts["near_read"] += 1
        text, doc.sha = got
        if doc.sha in seen:
            continue
        seen.add(doc.sha)
        doc.norm = norm(text)
        words = doc.norm.split()
        if not words:
            continue
        doc.sig = signature(words)
        marked = "\n".join([" ".join("\0" if w in SWITCH else w for w in words), *dotted(text)])
        doc.shape = hashlib.sha256(marked.encode("utf-8", "replace")).hexdigest()
        doc.norm = hashlib.sha256(doc.norm.encode("utf-8", "replace")).hexdigest()
        docs.append(doc)
    return docs


def near_pairs(left, right, threshold):
    """([(x, y, similarity or None)], bands cut short): each file of left beside files of right, or beside the later
    files of left when right is None. Only files that share a band are compared, never all pairs. Files that hold the
    same words, or differ only by true/false, are a pair at any length."""
    inside = right is None
    others, found, tried = left if inside else right, {}, set()
    bands = defaultdict(lambda: ([], []))
    for side, docs in enumerate((left, others)):
        for i, doc in enumerate(docs):
            for b in range(BANDS) if doc.sig else ():
                bands[b, doc.sig[b * BAND:(b + 1) * BAND]][side].append(i)
    cut = 0
    for xs, ys in bands.values():
        cut += bool(xs and ys) and max(len(xs), len(ys)) > BUCKET_CAP
        for i in xs[:BUCKET_CAP]:
            for j in ys[:BUCKET_CAP]:
                if inside and j <= i or (i, j) in tried:
                    continue
                tried.add((i, j))
                if left[i].sha != others[j].sha:
                    value = similarity(left[i].sig, others[j].sig)
                    if value >= threshold:
                        found[i, j] = value
    for key in ("norm", "shape"):
        first = {}
        for j, doc in enumerate(others):
            first.setdefault(getattr(doc, key), j)
        for i, doc in enumerate(left):
            j = first.get(getattr(doc, key))
            if j is None or inside and j == i or others[j].sha == doc.sha:
                continue
            pair = (j, i) if inside else (i, j)        # inside one folder the first of the set comes first
            if pair not in found:
                found[pair] = similarity(doc.sig, others[j].sig) if doc.sig and others[j].sig else None
    return [(left[i], others[j], value) for (i, j), value in sorted(found.items())], cut


def kind_of(x, y):
    return "format" if x.norm == y.norm else "switch" if x.shape == y.shape else "near"


def flips(a, b):
    """True when two lines differ only by switch words, such as true and false."""
    ta, tb = re.findall(r"\w+|[^\w\s]", a.lower()), re.findall(r"\w+|[^\w\s]", b.lower())
    diff = [(x, y) for x, y in zip(ta, tb) if x != y]
    return len(ta) == len(tb) and bool(diff) and all(x in SWITCH and y in SWITCH for x, y in diff) and dotted(a) == dotted(b)


def differences(ta, tb):
    """[(line in a or None, line in b or None, switch?, text a, text b)], switches first, or None when the changed part
    is too long to compare. Lines of a changed block are paired in order."""
    la, lb = ta.split("\n"), tb.split("\n")
    head = next((i for i, (x, y) in enumerate(zip(la, lb)) if x != y), min(len(la), len(lb)))
    room = min(len(la), len(lb)) - head
    tail = next((i for i in range(room) if la[-1 - i] != lb[-1 - i]), room)
    la, lb = la[head:len(la) - tail], lb[head:len(lb) - tail]
    if max(len(la), len(lb)) > DIFF_LINES:
        return None
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, la, lb, autojunk=max(len(la), len(lb)) > 2000).get_opcodes():
        for k in range(max(i2 - i1, j2 - j1)) if op != "equal" else ():
            a = la[i1 + k] if i1 + k < i2 else None
            b = lb[j1 + k] if j1 + k < j2 else None
            out.append((None if a is None else head + i1 + k + 1, None if b is None else head + j1 + k + 1,
                        a is not None and b is not None and flips(a, b), a or "", b or ""))
    return sorted(out, key=lambda d: not d[2])


SECRET_WORD = (r"passw(?:or)?d|passphrase|(?<![a-z])pass(?![a-z])|pwd|secret|token|api[\s_-]?key|access[\s_-]?key|"
               r"private[\s_-]?key|credential|authorization|cookie|session[\s_-]?key|signature|bearer|oauth")
SECRET_LINE = re.compile(
    # A secret word, then a value. The {0,40} keeps a long run of such words from taking hours: TOKEN_RUN hides those.
    rf"(?i)(?:{SECRET_WORD})[\w-]{{0,40}}[\"']?(?:\s*(?:[:=]>?|>)\s*(?:(?:basic|bearer)\s+)?[\"']?[^\s\"']{{3,}}"
    r"|\s+(?:is|was)\s+[^\s]{3,}|\s+[\"']?[^\s\"']{6,})"
    r"|://[^\s/:]*:[^\s/]+@"                                                       # a password in an address
    r"|\b(?:[sr]k[-_]|gh[pousr]_|github_pat_|glpat-|xox[a-z]-|AKIA|ASIA|AIza|hf_|npm_|eyJ)[\w-]{8,}|-----BEGIN ")
TOKEN_RUN = re.compile(r"[A-Za-z0-9_+=-]{24,}")


def looks_secret(line):
    """True when a line may hold a password or token, so it is not printed. Broad on purpose."""
    return bool(SECRET_LINE.search(line)) or any(
        len(run) >= 40 or re.search(r"[A-Za-z]", run) and re.search(r"\d", run) for run in TOKEN_RUN.findall(line))


def snip(a, b, room=5):
    """Two changed lines as printed: whole when short, else the changed part with a little either side."""
    if max(len(a), len(b)) <= 100:
        return a.strip(), b.strip()
    n = min(len(a), len(b))
    p = next((k for k in range(n) if a[k] != b[k]), n)
    q = next((k for k in range(n - p) if a[-1 - k] != b[-1 - k]), n - p)

    def part(t):
        start, stop = max(0, p - 60), min(len(t), len(t) - q + 60)
        s = t[start:stop]
        if len(s) > 600:
            s = f"{s[:300]} ... ({len(s) - 600} characters left out) ... {s[-300:]}"
        return ("..." if start else "") + s + ("..." if stop < len(t) else "")
    return part(a), part(b)


def printable(text):
    """A line of a file as printed: a code that would steer the terminal is shown, not sent."""
    return CONTROL.sub(lambda m: "\t" if m[0] == "\t" else m[0].encode("unicode_escape").decode("ascii"), text)


def told(difference):
    """One difference as printed."""
    at, bt, _, a, b = difference
    hidden = looks_secret(a) or looks_secret(b)
    if at and bt:
        line = f"line {at}" if at == bt else f"line {at}/{bt}"
        x, y = snip(a, b)
        spacing = "  (only the spacing differs)" if a.split() == b.split() else ""
        return f"{line}: {HIDDEN if hidden else printable(f'{x} -> {y}')}{spacing}"
    side, line = ("the first", at) if at else ("the second", bt)
    return f"only in {side}, line {line}: {HIDDEN if hidden else printable(snip(a or b, '')[0]) or '(blank)'}"


def near_copies(left, right, threshold, facts):
    """Ranked pairs, each (x, y, similarity, kind, differences or None): true/false flips first, then the most alike."""
    pairs, facts["near_cut"] = near_pairs(left, right, threshold)
    pairs.sort(key=lambda p: (kind_of(*p[:2]) != "switch", -(1.0 if p[2] is None else p[2]), p[0].name, p[1].name))
    cache, out = OrderedDict(), []

    def text(doc):
        if doc.full not in cache:
            got = read_text(doc)
            cache[doc.full] = got[0] if got and got[1] == doc.sha else None
            while len(cache) > 32:
                cache.popitem(last=False)
        return cache[doc.full]
    for n, (x, y, value) in enumerate(pairs):
        diffs = None
        if n < DIFF_PAIRS:
            tx, ty = text(x), text(y)
            if tx is None or ty is None:
                facts["near_changed"] += 1             # changed since its first read: left out, never compared as empty
                continue
            diffs = differences(tx, ty)
        out.append((x, y, value, kind_of(x, y), diffs))
    return sorted(out, key=lambda p: (p[3] != "switch", not any(d[2] for d in p[4] or ())))


# Planted copies, checked at the user's threshold before every near-copy scan.
_P = ["The library opens at nine and closes at five except on Thursday when it stays open late so that people who work "
      "during the day can return their books choose new ones and sit for an hour in the quiet room upstairs before the bus leaves",
      "To plant a hedge dig a trench as deep as the roots and twice as wide mix compost into the soil set each plant one "
      "stride from the next firm the ground with your boot and water it well every evening until the first cold week of autumn",
      "The ferry crosses the harbour in twenty minutes and carries bicycles for free but a car needs a booking and drivers must "
      "arrive half an hour early turn off the engine and wait in the marked lane until the crew waves them on board",
      "A sourdough loaf needs flour water salt and patience because the wild yeast works slowly through the night and the dough "
      "should double in size before it is shaped rested again and slid into an oven that is as hot as it will go"]
_U = ["Tides follow the pull of the moon and to a lesser degree the sun so most coasts see two high waters and two low waters "
      "each day and the range between them grows at new and full moon and shrinks at the quarters",
      "A bicycle chain carries the effort of the rider from the chainring to a sprocket on the rear wheel and changing gear moves "
      "the chain to a larger or smaller sprocket which trades speed for force so hills feel lighter and flat roads faster"]
PLANTED = {"orig": "\n\n".join(_P) + "\n",
           "format": "\r\n\r\n\r\n".join(p.upper().replace(" ", "  ") + " ." for p in _P),
           "one-word": "\n\n".join(_P).replace("quiet room", "reading room") + "\n",
           "edited": "\n\n".join(_P[:3] + [_U[1]]) + "\n",
           "half": "\n\n".join(_P[:2] + _U) + "\n",
           "unrelated": _U[0] + "\n",
           "switch-on": "sync: true\ntheme: dark\n",
           "switch-off": "sync: false\ntheme: dark\n"}


def control_problems(threshold):
    """[] when the scan finds the planted near-copies at this threshold, inside one folder and across two. A pair 0.1
    or more above it (by exact similarity) must be found, and one 0.1 or more below it must not."""
    def shingles(text):
        w = norm(text).split()
        return {tuple(w[i:i + 5]) for i in range(len(w) - 4)}
    problems = []
    with tempfile.TemporaryDirectory() as folder:
        files = []
        for name, text in PLANTED.items():
            full = os.path.join(folder, name)
            Path(full).write_bytes(text.encode())
            st = os.lstat(full)
            files.append((name, full, st.st_size, st.st_mtime_ns))
        docs = documents(files, Counter())
    for way, right in (("inside", None), ("across", docs)):
        found = {frozenset((x.name, y.name)): kind_of(x, y) for x, y, _ in near_pairs(docs, right, threshold)[0]}
        for a, b in itertools.combinations(PLANTED, 2):
            sa, sb, got = shingles(PLANTED[a]), shingles(PLANTED[b]), found.get(frozenset((a, b)))
            if not sa or not sb:
                continue
            true = len(sa & sb) / len(sa | sb)
            if true >= threshold + 0.1 and got is None or true <= threshold - 0.1 and got is not None:
                problems.append(f"{way}: {a} and {b} (similarity {true:.2f}) {'missed' if got is None else 'wrongly found'}")
        for a, b, kind in (("orig", "format", "format"), ("switch-on", "switch-off", "switch")):
            if found.get(frozenset((a, b))) != kind:
                problems.append(f"{way}: {a} and {b} not found as {kind}")
    return problems


def near_run(a, bs, skip, rows, threshold, facts):
    """The near-copies the command line asks for."""
    def readable(root, listed):
        for rel, size, mtime, closed, _ in listed:
            if not closed and size and not packet.SKIP_FOLDERS & set(rel.split("/")[:-1]):
                yield rel, full_path(root, rel), size, mtime
    mine = readable(a[0], read_index(*a))
    if not bs:
        return near_copies(documents(mine, facts), None, threshold, facts)
    alone = {rel for verdict, _, _, rel, _ in rows if verdict == "only"}
    left = documents((f for f in mine if f[0] in alone), facts)
    outside = [*skip, a[0]]
    theirs = ((full, full, size, mtime) for root, index in bs for _, full, size, mtime in readable(root, read_index(root, index))
              if not under(full, outside) and not under(os.path.realpath(full), outside))
    return near_copies(left, documents(theirs, facts) if left else [], threshold, facts)


# ---- report and command line -----------------------------------------------------------------------------------------

def cell(text):
    """One field of a table or line of the report: as it is, or as count.decode_path reads it back when it holds a tab,
    a line break, another control character or bytes that are not UTF-8."""
    text = str(text)
    return "./" + json.dumps(text) if ESCAPE.search(text) else text


def write_new(path, head, rows):
    data = "".join("\t".join(map(cell, row)) + "\n" for row in rows)
    with open(path, "x", encoding="utf-8", newline="\n") as fh:
        fh.write("# " + "\t".join(head) + "\n" + data)


def verdict_report(rows, facts, place, crlf_ok):
    """(lines with the answer first, exit code)."""
    n, size = Counter(r[0] for r in rows), Counter()
    for r in rows:
        size[r[0]] += r[1]
    missing = MISSING if crlf_ok else (*MISSING, "crlf")
    none = sum(n[v] for v in missing)
    unsure = sum(n[v] for v in UNSURE) + facts["a_unnamed"]
    if none:
        head, code = f"NOT ALL THERE: {none:,} of {len(rows):,} files in A have no identical file in {place} ({sum(size[v] for v in missing) / 1e6:.1f} MB)", 1
    elif not rows and not unsure:
        head, code = "CANNOT DECIDE: the index of A lists no file", 2
    elif n["unlisted"]:
        first = next(r[3] for r in rows if r[0] == "unlisted")
        head, code = (f"CANNOT DECIDE: A holds {n['unlisted']:,} files its index does not list (first: {cell(first)}). They were made "
                      "since the count, or could not be listed. Count A again, then compare again: count.py build ROOT INDEX"), 2
    elif unsure:
        head, code = f"CANNOT DECIDE: no file of A is known to be missing from {place}, but {unsure:,} are not decided", 2
    else:
        head, code = f"ALL THERE: every one of the {len(rows):,} files in A has an identical file in {place}", 0
    lines = [head, ""] + [f"  {v:<9} {n[v]:>7,} files {size[v] / 1e6:>10.1f} MB   {MEANS[v]}" for v in VERDICTS if n[v]] + [""]
    if n["crlf"]:
        lines.append(f"{n['crlf']:,} files differ from the clone only by CRLF line ends. "
                     + ("--crlf-ok counts them as there." if crlf_ok else "They count as missing. Add --crlf-ok to count them as there."))
    lines.append(f"A listed again, names only: {facts['a_now']:,} files now, {facts['a_unlisted']:,} not in its index.")
    if facts["a_links"]:
        lines.append(f"{facts['a_links']:,} links in A were not followed and are not part of the answer.")
    if facts["a_unnamed"]:
        lines.append(f"{facts['a_unnamed']:,} entries of A cannot be listed (a line break in the name, or a system folder): not compared.")
    return lines, code


def ready_output(path, flag, folders):
    """Refuse an output file that exists, has no folder or would lie inside something that was compared."""
    if os.path.lexists(path):
        raise Refused(f"{path} exists; nothing written")
    parent = os.path.dirname(os.path.abspath(path))
    if not os.path.isdir(parent):
        raise Refused(f"the folder of {flag} is not there: {parent}")
    if under(real_folder(parent), folders):
        raise Refused(f"{flag} may not be inside a compared folder, an index or a clone: {path}")


def run(a):
    if a.git and (a.skip or a.names or a.near):
        raise Refused("--git takes no --skip, --names or --near")
    if not a.git and (a.heads or a.refs or a.crlf_ok):
        raise Refused("--heads, --refs and --crlf-ok need --git")
    if not a.near and (a.near_out or a.threshold is not None):
        raise Refused("--near-out and --threshold need --near")
    if not a.b and not a.git and (a.skip or a.names or a.out or a.rows):
        raise Refused("--skip, --names, --out and --rows need --b or --git")
    if a.rows and not a.out:
        raise Refused("--rows needs --out")
    keep = set(a.rows.split(",")) if a.rows else set(VERDICTS)
    if keep - set(VERDICTS):
        raise Refused("--rows takes " + ", ".join(VERDICTS))
    threshold = 0.5 if a.threshold is None else a.threshold
    if not THRESHOLDS[0] <= threshold <= THRESHOLDS[1]:
        raise Refused(f"--threshold is {THRESHOLDS[0]} to {THRESHOLDS[1]}: the planted copies cannot prove the check outside it")

    mine = (checked_folder(*a.a), a.a[1])
    bs = [(checked_folder(root, index), index) for root, index in a.b or ()]
    roots = [root for root, _ in bs]
    skip = []
    for folder in a.skip:
        if not os.path.isdir(folder) or not under(real_folder(folder), roots):
            raise Refused(f"--skip {folder} is not a folder inside a --b folder: it would leave out nothing")
        skip.append(real_folder(folder))
    if a.out and a.near_out and plain(os.path.abspath(a.out)) == plain(os.path.abspath(a.near_out)):
        raise Refused("--out and --near-out name the same file")
    refs = a.refs or ("branches" if a.heads else "pushed")
    clones = [open_clone(os.path.abspath(c), refs) for c in a.git or ()]
    for path, flag in ((a.out, "--out"), (a.near_out, "--near-out")):
        if path:
            ready_output(path, flag, [mine[0], *roots, *(real_folder(f) for f in [a.a[1], *(index for _, index in bs), *(own for c in clones for own in c.own)])])
    if a.near and (problems := control_problems(threshold)):
        raise Refused("a control failed, so nothing was scanned: the near-copy check does not find its planted copies. " + "; ".join(problems))

    rows, code, lines = [], 0, []
    if bs:
        rows, facts = compare(mine, bs, skip, a.names)
        lines, code = verdict_report(rows, facts, "B", False)
        lines += [f"B: {facts['b_listed']:,} files listed, {facts['b_skipped']:,} left out (inside A or a --skip folder), "
                  f"{facts['b_closed']:,} secret-looking and not opened, {facts['b_undecided']:,} that could not be read.",
                  f"Opened to hash: {facts['hashed']:,} files."]
        if facts["b_closed"] and any(r[0] == "closed" for r in rows) and not a.names:
            lines.append("--names matches secret-looking names by name and size, without opening one.")
        lines += [f"A: {mine[0]}", *(f"B: {root}" for root in roots)]
    elif clones:
        rows, facts = git_compare(mine, clones, a.heads)
        what = {"pushed": "remote-tracking refs", "branches": "local and remote-tracking branches", "all": "refs"}[refs]
        place = f"the {'heads' if a.heads else 'history'} of the clone's {what}"
        lines, code = verdict_report(rows, facts, place, a.crlf_ok)
        if facts["git_broken"]:
            lines.append(f"{facts['git_broken']:,} files are listed in a clone but could not be read back from it whole. Check it with git fsck.")
        for c in clones:
            if c.shallow and not a.heads:
                lines.append(f"{c.path} is a shallow clone: a file that only its missing older commits hold looks missing here.")
        if a.heads:
            lines.append(f"Of those found: {facts['rank0']:,} on a default branch, {facts['rank1']:,} only on another remote branch, "
                         f"{facts['rank2']:,} only on a local branch, {facts['rank3']:,} only on another ref.")
        if refs != "pushed":
            lines.append("Local refs count here, so this does not prove that a file was pushed. Use --refs pushed for that.")
        lines += ["Remote-tracking refs are as of each clone's last fetch. Nothing was fetched.", f"A: {mine[0]}"]
        lines += [f"clone: {c.path} ({len(c.refs):,} refs)" for c in clones]
    if rows:
        shown = [r for r in rows if r[0] != "same" and not (r[0] == "crlf" and a.crlf_ok)]
        lines += ["", *(f"  {v}: {cell(rel)}" + (f"  ({cell(where)})" if where else "") for v, _, _, rel, where in shown[:a.top])]
        if len(shown) > a.top:
            lines.append(f"  ... {len(shown) - a.top:,} more" + ("" if a.out else ". --out FILE writes every row"))
    if a.near:
        facts = Counter()
        pairs = near_run(mine, bs, skip, rows, threshold, facts)
        lines += ["", f"{len(pairs):,} near-copies at similarity {threshold} or more "
                  + ("(files of A with no copy in B, beside B)" if bs else f"(inside {mine[0]})"),
                  f"{facts['near_read']:,} text files read, {facts['near_skipped']:,} not read (binary, too big, changed or unreadable). "
                  "A similarity is an estimate: a pair near the threshold can be missed."]
        if facts["near_cut"]:
            lines.append(f"{facts['near_cut']:,} groups held too many like files: only the first {BUCKET_CAP:,} of each side were compared.")
        if facts["near_changed"]:
            lines.append(f"{facts['near_changed']:,} pairs left out: a file changed during the scan.")
        for x, y, value, kind, diffs in pairs[:a.top]:
            what = {"switch": "differ only by true/false", "format": "same words, other case, punctuation or spacing"}.get(kind)
            what = what or ("not compared line by line" if diffs is None else f"{len(diffs):,} lines differ")
            lines.append(f"- {'  -  ' if value is None else f'{value:.3f}'} {cell(x.name)} ~ {cell(y.name)}: {what}")
            lines += ["    " + told(d) for d in (diffs or ())[:SHOWN]]
            if len(diffs or ()) > SHOWN:
                lines.append(f"    ... {len(diffs) - SHOWN:,} more")
        if len(pairs) > a.top:
            lines.append(f"... {len(pairs) - a.top:,} more pairs" + ("" if a.near_out else ". --near-out FILE writes every pair"))
    if a.out:
        write_new(a.out, ("verdict", "bytes", "blob" if clones else "sha256", "where", "path"),
                  ((v, size, digest, where, rel) for v, size, digest, rel, where in rows if v in keep))
        lines.append(f"Rows written: {a.out}")
    if a.near_out:
        write_new(a.near_out, ("similarity", "kind", "lines that differ", "other", "path"),
                  (("" if v is None else f"{v:.3f}", kind, "" if d is None else len(d), y.name, x.name) for x, y, v, kind, d in pairs))
        lines.append(f"Pairs written: {a.near_out}")
    print("\n".join(lines))
    return code


def whole(text):
    n = int(text)
    if n < 0:
        raise ValueError
    return n


def main(argv=None):
    ap = argparse.ArgumentParser(prog="index_compare.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--a", nargs=2, required=True, metavar=("ROOT", "INDEX"), help="the folder asked about, and its count.py index")
    where = ap.add_mutually_exclusive_group()
    where.add_argument("--b", nargs=2, action="append", metavar=("ROOT", "INDEX"), help="a folder to look in, and its index; repeat for more")
    where.add_argument("--git", action="append", metavar="CLONE", help="a local clone to look in by git blob hash; repeat for more")
    ap.add_argument("--skip", action="append", default=[], metavar="FOLDER", help="a folder inside B that never counts as a copy; repeat for more")
    ap.add_argument("--names", action="store_true", help="match secret-looking names by name and size, opening none")
    ap.add_argument("--heads", action="store_true", help="with --git: look at the files on every branch head, not in the history")
    ap.add_argument("--refs", choices=("pushed", "branches", "all"), help="with --git: which refs count (default pushed, or branches with --heads)")
    ap.add_argument("--crlf-ok", action="store_true", help="with --git: count a file that matches once CRLF is turned to LF as there")
    ap.add_argument("--near", action="store_true", help="list near-copies too")
    ap.add_argument("--threshold", type=float, help="with --near: lowest similarity listed, 0.1 to 0.9 (default 0.5)")
    ap.add_argument("--top", type=whole, default=30, help="files and pairs printed (default %(default)s)")
    ap.add_argument("--out", metavar="FILE.tsv", help="write one row for each file of A here (a new file)")
    ap.add_argument("--rows", metavar="VERDICTS", help="with --out: only these verdicts, such as only or same,repeat")
    ap.add_argument("--near-out", metavar="FILE.tsv", help="with --near: write every pair here (a new file)")
    a = ap.parse_args(argv)
    if not (a.b or a.git or a.near):
        ap.error("give --b, --git or --near")
    try:
        return run(a)
    except (ValueError, OSError) as exc:
        print(f"{ap.prog}: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
