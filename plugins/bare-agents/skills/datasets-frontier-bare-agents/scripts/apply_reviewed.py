#!/usr/bin/env python3
r"""Copy reviewed candidate files over their live copies, only when every sha256 is the one reviewed.

    python apply_reviewed.py plan [MANIFEST.md] --candidate DIR --target DIR [--target DIR ...] --out PLAN.json
                                  [--file PATH ...] [--head COMMIT] [--receipt FILE] [--name TEXT]
    python apply_reviewed.py check PLAN.json
    python apply_reviewed.py apply PLAN.json [--write --by WHO --model MODEL]

`check` reads only, and so does `apply` until you add --write. `plan` writes PLAN.json and then checks it.
With a manifest, the hashes come from its table: a `path` in backticks, the candidate's sha256, then the live
sha256 or `absent` for a new file. Without one, `plan` pins what is on disk now: every file under the candidate
folder, or the ones named with --file. PLAN.json:

    {"name": "what this is", "candidate": "<folder of candidate files>",
     "targets": ["<live folder>", {"path": "<folder in a git work tree>", "head": "<reviewed commit>"}],
     "files": [{"path": "sub/file.md", "candidate": "<sha256>", "live": "<sha256 or absent>"}],
     "receipt": "<new file for the result>"}

"live" may also be a list with one value for each target, in order. Relative folders are read from the plan
file's folder. Every check runs before any live file is written, and one failed check stops the whole plan:
  - each path is plain and relative (no `..`, drive, `:` stream, device name, control character or `.git` part), it
    stays inside its folder through any link, and it is not a never-open name: one that usually holds a secret, such
    as .env or id_rsa (see never_open), which is refused without being opened; no two paths are the same file;
  - each candidate file has the plan's hash; each live file has the plan's live hash, or is the candidate already;
  - a target with a head is a git work tree at that commit, with nothing staged, and each file to write is
    tracked and has no uncommitted change, a deletion included (GIT_* variables from the caller are dropped, so git reads this tree);
  - the receipt and its backup folder do not exist yet;
  - no <file>.apply-tmp (left by a stopped run) sits beside a file to write.
With --write: each live file about to change is first copied to <receipt>.backup/<target number>/<path> and
checked; then each candidate is written beside its live file, flushed to disk, hashed, moved over it in one step
and read back. Nothing is deleted. Folders are made only for a listed file. A file that is the candidate already
is left alone, so a second run writes nothing and keeps the first receipt.

Exit: 0 check clean, nothing to write, or written and verified; 1 stopped, no live file written; 2 bad usage;
3 the write began and a file is not its candidate, or the receipt could not be written (the output says which).
"""
import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import time

HEX = re.compile(r"\b[0-9a-fA-F]{64}\b")
HEAD = re.compile(r"[0-9a-fA-F]{7,64}")
DEVICE = re.compile(r"(?i)^(con|prn|aux|nul|com[0-9]|lpt[0-9]|conin\$|conout\$)(\..*)?$")
TMP = ".apply-tmp"

# Never-open names: files and folders that usually hold a key, a password or a sign-in. They are never opened.
CLOSED_FOLDER = re.compile(r"\.(ssh|gnupg|aws|kube)$")
CLOSED_FILE = re.compile(
    r"(.*\.)env(\..*)?|\.env(rc|[-_~].*)|passwords?\.(txt|csv|json|ya?ml)|\.vault-token|([^.]*[-_.])?(credentials?|secrets?)([-_.].*)?|auth\.json|token\.json|"
    r".*\.(pem|key|pfx|p12|kdbx|keystore|jks|ppk|p8|token|tfvars|tfvars\.json)|id_(rsa|dsa|ecdsa|ed25519)(\..*)?|"
    r"deploy_key|service-account.*\.json|\.htpasswd|\.dockercfg|[._]netrc|\.npmrc|\.pypirc|\.pgpass|\.git-credentials|"
    r"cookies(-journal)?|cookies\.sqlite.*|login data.*|logins(-backup)?\.json|key[34]\.db")
# Code, pages and samples ABOUT secrets are open.
OPEN = tuple("-example -sample -template _example _sample _template .example .sample .template .dist .py .pyi .js .mjs .cjs .ts .jsx .tsx .go .rs .rb .php .java .kt .cs .c .h "
             ".cpp .hpp .sh .ps1 .css .html .md .rst".split())


def never_open(path, folder=False):
    """True when the path, or where a link on it leads, has a name that usually holds a secret."""
    try:
        spellings = {os.path.abspath(path), os.path.realpath(path)}
    except (OSError, ValueError):
        return True
    for s in spellings:
        names = [n.rstrip(" .").lower() for n in re.split(r"[/\\]" if os.name == "nt" else "/", s)]
        if any(CLOSED_FOLDER.match(n) for n in names):
            return True
        if not folder and CLOSED_FILE.fullmatch(names[-1]) and not names[-1].endswith(OPEN):
            return True
    return False


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def inside(inner, outer):
    """True when the path inner lies below the folder outer (compared without case on Windows)."""
    return os.path.normcase(inner).startswith(os.path.normcase(outer).rstrip("\\/") + os.sep)


def is_reparse(path):
    """True for a symlink, a junction or any other Windows reparse point. Raises OSError when it cannot be read."""
    st = os.lstat(path)
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & 0x400)


def git(folder, *args, timeout=90):
    """(exit code, output) of one read-only git command. 124 is a timeout, 127 git could not start.
    The caller's GIT_* variables are dropped: a hook sets GIT_DIR, and git would then read that repository."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", GCM_INTERACTIVE="never")
    cmd = ["git", "--no-optional-locks", "--literal-pathspecs", "-c", "core.fsmonitor=false",
           "-c", "core.untrackedCache=false", "-c", "core.quotepath=off", "-c", "core.longpaths=true",
           "-C", folder, *args]
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=timeout, env=env, stdin=subprocess.DEVNULL,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired:
        return 124, ""
    except OSError as e:
        return 127, str(e)
    return r.returncode, r.stdout.decode("utf-8", "surrogateescape")  # keeps names that are not UTF-8 apart


def safe_stdout():
    """A character outside the console's code page must not stop a report half-written."""
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(errors="backslashreplace")
        except (AttributeError, ValueError):
            pass


def parts(rel):
    return re.split(r"[/\\]", rel)


def bad_path(rel):
    """Why rel is not a plain relative path, or None."""
    if not isinstance(rel, str) or not rel:
        return "is empty"
    if any(ord(c) < 32 or ord(c) == 127 for c in rel):
        return "holds a control character"
    if rel[0] in "/\\" or ":" in rel:
        return "is not relative (or names a drive or a stream)"
    for part in parts(rel):
        if part in ("", ".", ".."):
            return "has an empty, . or .. part"
        if part != part.rstrip(" ."):
            return "has a part ending in a dot or a space"
        if DEVICE.match(part):
            return "names a device"
        if part.lower() in (".git", "git~1"):  # git~1 is its short name on Windows
            return "is git's own (.git)"
    return None


def locate(root, rel):
    """(file path, None), or (None, why) when the path is never-open, or really is outside root or in git's own folder."""
    p = os.path.join(root, *parts(rel))
    if never_open(p):
        return None, "path %s in %s is never-open: refused, not opened" % (rel, root)
    real = os.path.realpath(p)
    if never_open(real):
        return None, "path %s in %s links to a never-open file: refused, not opened" % (rel, root)
    if not inside(real, os.path.realpath(root)):
        return None, "path %s in %s leads outside it through a link" % (rel, root)
    if ".git" in (n.lower() for n in parts(real)):
        return None, "path %s in %s is in git's own folder (.git)" % (rel, root)
    return p, None


def digest(p):
    if not os.path.lexists(p):
        return "absent"
    if not os.path.isfile(p):
        return "not-a-file"
    try:
        return sha256_file(p)
    except OSError:  # locked, offline or no permission: matches no hash, so it is a stop or a failed read-back
        return "unreadable"


def git_problems(target, rows):
    """The head is the reviewed one, nothing is staged, each file to write is tracked and clean."""
    folder, head, name = target["path"], target["head"], target["name"]
    code, now = git(folder, "rev-parse", "--verify", "-q", "HEAD")
    now = now.strip()
    if code:
        return ["target %s: git cannot read a head there (not a git work tree?)" % name]
    out = []
    if not now.lower().startswith(head.lower()):
        out.append("target %s: head is %s, the reviewed head was %s" % (name, now[:12], head[:12]))
    code, staged = git(folder, "diff", "--cached", "--name-only", "--no-ext-diff")
    staged = staged.strip()
    if code or staged:
        out.append("target %s: someone has staged changes: %s" % (name, staged.replace("\n", ", ") or "unknown"))
    for r in rows:
        if r["before"] != "absent" and git(folder, "ls-files", "--error-unmatch", "--", r["path"])[0]:
            out.append("target %s: %s is not tracked by git" % (name, r["path"]))
            continue
        code, dirty = git(folder, "status", "--porcelain", "--", r["path"])  # an absent file: deleted, not committed
        if code or dirty.strip():
            out.append("target %s: %s has uncommitted changes" % (name, r["path"]))
    return out


def read_plan(path):
    def once(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("a JSON key is given twice")
        return obj

    try:
        with open(path, encoding="utf-8-sig") as fh:  # a byte order mark (PowerShell 5.1 writes one) is taken off
            return json.load(fh, object_pairs_hook=once)
    except RecursionError:
        raise ValueError("JSON nested too deeply") from None


def is_hash(v):
    return isinstance(v, str) and bool(HEX.fullmatch(v))


def load(plan_path):
    """(plan with folders made absolute, problems)."""
    try:
        raw = read_plan(plan_path)
    except (OSError, ValueError) as e:
        return None, ["cannot read the plan %s: %s" % (plan_path, e)]
    if not isinstance(raw, dict):
        return None, ["the plan is not a JSON object"]
    here = os.path.dirname(os.path.abspath(plan_path))
    probs = []

    def folder(v, what):
        try:
            if isinstance(v, str) and v and b"\0" not in os.fsencode(v):
                return os.path.normpath(os.path.join(here, v))
        except UnicodeEncodeError:  # half a character: no disk can hold that name
            pass
        probs.append("the plan names no %s" % what)
        return None

    plan = {"file": os.path.abspath(plan_path), "name": raw.get("name"),
            "candidate": folder(raw.get("candidate"), "candidate folder"),
            "receipt": folder(raw.get("receipt"), "receipt file"), "targets": [], "files": []}
    targets = raw.get("targets")
    if not isinstance(targets, list) or not targets:
        probs.append("the plan names no target folder")
        targets = []
    for t in targets:
        t = t if isinstance(t, dict) else {"path": t}
        head = t.get("head")
        if head is not None and not (isinstance(head, str) and HEAD.fullmatch(head)):
            probs.append("target %s: head must be a commit id (7 to 64 hex characters)" % t.get("path"))
        plan["targets"].append({"name": t.get("path"), "path": folder(t.get("path"), "target folder"), "head": head})
    files = raw.get("files")
    if not isinstance(files, list) or not files:
        probs.append("the plan lists no files")
        files = []
    for f in files:
        live = f.get("live") if isinstance(f, dict) else None
        live = live if isinstance(live, list) else [live] * len(targets)
        if not (isinstance(f, dict) and is_hash(f.get("candidate")) and len(live) == len(targets)
                and all(v == "absent" or is_hash(v) for v in live)):
            probs.append("file row %r needs path, candidate (sha256) and live (sha256 or absent, or a list of one for "
                         "each target)" % (f,))
            continue
        plan["files"].append({"path": f.get("path"), "candidate": f["candidate"].lower(),
                              "live": [v.lower() for v in live]})
    return plan, probs


def check(plan):
    """(rows, stops). Reads and hashes only; writes nothing."""
    stops, seen = [], {}
    for f in plan["files"]:
        why = bad_path(f["path"])
        if why:
            stops.append("path %r %s" % (f["path"], why))
            continue
        key = "/".join(parts(f["path"])).casefold()
        if key in seen:
            stops.append("path %s is listed twice" % f["path"])
        seen[key] = f["path"]
    for key, path in seen.items():
        above = key.split("/")[:-1]
        for n in range(1, len(above) + 1):
            if "/".join(above[:n]) in seen:
                stops.append("path %s needs a folder where the plan puts the file %s" % (path, seen["/".join(above[:n])]))
    if stops:
        return [], stops  # no disk access for a path that is not plain
    cand = {}
    for f in plan["files"]:
        p, why = locate(plan["candidate"], f["path"])
        if why:
            stops.append(why)
            continue
        cand[f["path"]] = p
        got = digest(p)
        if got == "absent":
            stops.append("candidate %s is missing from %s" % (f["path"], plan["candidate"]))
        elif got != f["candidate"]:
            stops.append("candidate %s is %s, the plan says %s" % (f["path"], got[:12], f["candidate"][:12]))
    rows, places = [], {}
    for i, t in enumerate(plan["targets"]):
        if not os.path.isdir(t["path"]):
            stops.append("target folder %s is missing" % t["name"])
            continue
        mine = []
        for f in plan["files"]:
            p, why = locate(t["path"], f["path"])
            if why:
                stops.append(why)
                continue
            shown, expected = os.path.join(t["name"], *parts(f["path"])), f["live"][i]
            real = os.path.normcase(os.path.realpath(p))
            if real in places:
                stops.append("%s and %s are the same live file" % (places[real], shown))
            places[real] = shown
            live = digest(p)
            state = ("already the candidate" if live == f["candidate"] else "to write" if live == expected
                     else "UNEXPECTED")
            if state == "UNEXPECTED":
                stops.append("live %s in %s is %s, the plan expects %s" % (f["path"], t["name"], live[:12], expected[:12]))
            if state == "to write" and live != "absent" and is_reparse(p):
                stops.append("%s is a link: name the file it leads to" % shown)
            if state == "to write" and len(os.fsencode(os.path.basename(p) + TMP)) > 255:
                stops.append("%s: the name is too long (%s is added while it is written)" % (shown, TMP))
            elif state == "to write" and os.path.lexists(p + TMP):
                stops.append("%s%s exists beside the live file (left by a stopped run): move it away first" % (shown, TMP))
            above = parts(f["path"])[:-1] if state == "to write" and live == "absent" else []
            for n in range(1, len(above) + 1):  # the folders a new file needs: a file in the way fails the write
                d = os.path.join(t["path"], *above[:n])
                if os.path.lexists(d) and not os.path.isdir(d):
                    stops.append("%s in %s cannot be made: %s is not a folder" % (f["path"], t["name"], d))
            mine.append({"target": t["name"], "number": i, "path": f["path"], "file": p, "real": real, "before": live,
                         "state": state, "source": cand.get(f["path"]), "want": f["candidate"]})
        if t["head"]:
            stops += git_problems(t, [r for r in mine if r["state"] == "to write"])
        rows += mine
    if any(r["state"] == "to write" for r in rows):
        for p in (plan["receipt"], plan["receipt"] + ".backup"):
            real = os.path.normcase(os.path.realpath(p))
            if os.path.lexists(p):
                stops.append("receipt %s exists: a receipt or its backup is never overwritten" % p)
            elif never_open(p):
                stops.append("receipt %s is a never-open path" % p)
            elif any(real == live or inside(live, real) or inside(real, live) for live in places):
                stops.append("receipt %s is in the way of a file the plan writes" % p)
        d = os.path.dirname(plan["receipt"])
        while not os.path.lexists(d) and os.path.dirname(d) != d:
            d = os.path.dirname(d)  # up to the nearest ancestor that exists
        if not os.path.isdir(d):
            stops.append("receipt %s cannot be made: %s is not a folder" % (plan["receipt"], d))
    return rows, stops


def show(rows, stops):
    for r in rows:
        print("%-22s %s  %s" % (r["state"], r["before"][:12], os.path.join(r["target"], *parts(r["path"]))))
    if stops:
        print("STOPPED, nothing written:")
        for s in stops:
            print("  " + s)


def replace_file(src, dst, want, before, real):
    """Write src's bytes beside dst, flush and hash them, then move them over dst in one step. real is where dst led
    when it was checked: a folder swapped for a link since then is not written through."""
    def same_place():
        if os.path.normcase(os.path.realpath(dst)) != real:
            raise OSError("a folder or link on the path changed after the checks")

    same_place()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp, h = dst + TMP, hashlib.sha256()
    with open(src, "rb") as a, open(tmp, "xb", opener=lambda p, flags: os.open(p, flags, 0o600)) as b:
        for block in iter(lambda: a.read(1 << 20), b""):
            h.update(block)
            b.write(block)
        b.flush()
        os.fsync(b.fileno())
    if h.hexdigest() != want:
        raise OSError("the candidate changed after the checks (its copy is left at %s)" % tmp)
    if digest(dst) != before:
        raise OSError("the live file changed after the checks (the candidate's copy is left at %s)" % tmp)
    same_place()
    if before != "absent" and hasattr(os, "chown"):
        old, new = os.stat(dst), os.stat(tmp)
        if (old.st_uid, old.st_gid) != (new.st_uid, new.st_gid):
            try:
                os.chown(tmp, old.st_uid, old.st_gid)
            except OSError:  # only root may give a file away: the file becomes the writer's, as with most editors
                pass
    shutil.copymode(src if before == "absent" else dst, tmp)  # an executable stays executable
    for wait in (0.05, 0.1, 0.2, 0.4, None):
        try:
            return os.replace(tmp, dst)
        except PermissionError:  # on Windows a reader can hold the live file open for a moment
            if wait is None:
                raise
            time.sleep(wait)


def write(plan, rows, who=("not given", "not given")):
    """Back up, write, read back, write the receipt. Returns the exit code."""
    todo = [r for r in rows if r["state"] == "to write"]
    backup = plan["receipt"] + ".backup"
    try:  # the receipt's folder and every backup are made and checked before any live file is touched
        os.makedirs(os.path.dirname(plan["receipt"]), exist_ok=True)
        for r in rows:
            r["backup"] = None
        for r in todo:
            if r["before"] != "absent":
                b = os.path.join(backup, str(r["number"]), *parts(r["path"]))
                os.makedirs(os.path.dirname(b), exist_ok=True)
                shutil.copy2(r["file"], b)
                if sha256_file(b) != r["before"]:
                    raise OSError("backup of %s does not match the live file" % r["file"])
                r["backup"] = b
    except OSError as e:
        print("STOPPED, no live file written: backup failed: %s (move %s away before the next run)" % (e, backup))
        return 1
    error, wrote = None, 0
    for r in todo:
        try:
            replace_file(r["source"], r["file"], r["want"], r["before"], r["real"])
            wrote += 1
        except OSError as e:
            error = "writing %s failed: %s; the files after it were not written" % (r["file"], e)
            break
        except KeyboardInterrupt:  # live files may have changed already, so the receipt is still written
            error = "interrupted while writing %s; the files after it were not written" % r["file"]
            break
    failed = []
    for r in rows:
        r["after"] = digest(r["file"])
        if r["after"] != r["want"]:
            failed.append(r["file"])
    receipt = {"tool": "apply_reviewed.py", "operator": who[0], "model": who[1], "plan": plan["file"], "name": plan["name"],
               "when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "candidate": plan["candidate"],
               "targets": [{"path": t["path"], "head": t["head"]} for t in plan["targets"]],
               "rows": [{k: r[k] for k in ("target", "path", "before", "state", "after", "backup")} for r in rows],
               "failed_after": failed, "error": error,
               "undo": "copy each row's backup over its target/path; delete a written file whose before is absent"}
    text = json.dumps(receipt, indent=1)
    lost = None
    try:
        with open(plan["receipt"], "x", encoding="utf-8", newline="\n") as fh:
            fh.write(text + "\n")
    except OSError as e:
        lost = "RECEIPT NOT WRITTEN: %s. Save it from here:\n%s" % (e, text)
    print("wrote %d; verified %d of %d; receipt: %s" % (wrote, len(rows) - len(failed), len(rows), plan["receipt"]))
    for t in plan["targets"]:
        mine = [r["path"] for r in todo if r["target"] == t["name"] and r["before"] != "absent"]
        if t["head"] and mine:
            cmd = ["git", "-C", t["path"], "--literal-pathspecs", "checkout", t["head"], "--", *mine]
            print("rollback: " + (subprocess.list2cmdline(cmd) if os.name == "nt" else shlex.join(cmd)))
    if error:
        print("  " + error)
    for f in failed:
        print("  AFTER-CHECK FAILED: " + f)
    if lost:
        print(lost)
    return 3 if failed or error or lost else 0


def run(plan_path, do_write, who=("not given", "not given")):
    plan, probs = load(plan_path)
    rows, stops = check(plan) if plan and not probs else ([], [])
    show(rows, probs + stops)
    if probs or stops:
        return 1
    todo = [r for r in rows if r["state"] == "to write"]
    if not todo:
        print("nothing to write: every file is already the candidate")
        return 0
    for r in todo:
        if r["before"] != "absent" and os.stat(r["file"]).st_nlink > 1:
            print("note: %s has another hard link, which will keep the old content" % r["file"])
    if not do_write:
        print("dry run clean: %d files, %d targets, %d to write; `apply` with --write writes them"
              % (len(plan["files"]), len(plan["targets"]), len(todo)))
        return 0
    return write(plan, rows, who)


def read_manifest(path):
    """(files, problems): one file per table row whose first cell holds a `path`; a row that does is never dropped."""
    files, probs = [], []
    with open(path, encoding="utf-8-sig") as fh:  # a byte order mark is taken off: it would hide a row on line 1
        for n, line in enumerate(fh, 1):
            if not (line.lstrip().startswith("|") or ("|" in line and HEX.search(line))):  # the first | may be left out
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")] + ["", ""]
            # a row with a hash or `absent` is a file row: its path may follow other text (bold, a link, NEW)
            # 50 digits or more: a mistyped sha256, and not a git commit id in a note row
            file_row = re.search(r"\b[0-9a-fA-F]{50,}\b", cells[1] + " " + cells[2]) or re.fullmatch(r"`?absent`?", cells[2])
            m = (re.search if file_row else re.match)(r"`([^`]+)`", cells[0])
            if not m:
                if file_row:
                    probs.append("BAD ROW line %d: the first cell needs the path in backticks" % n)
                    files.append({"path": cells[0], "candidate": "", "live": ""})
                continue  # else a heading, a rule or a note row
            cand, live = HEX.findall(cells[1]), HEX.findall(cells[2])
            if file_row and (len(cand) > 1 or len(live) > 1 or len(re.findall(r"`[^`]+`", cells[0])) > 1):
                probs.append("BAD ROW line %d: %s needs one path and one hash in each cell" % (n, m.group(1)))
                files.append({"path": m.group(1).replace("\\", "/"), "candidate": "", "live": ""})
                continue
            live = live or (["absent"] if re.fullmatch(r"`?absent`?", cells[2]) else [])
            if not cand or not live:
                probs.append("BAD ROW line %d: %s needs a candidate sha256 and a live sha256 or `absent`"
                             % (n, m.group(1)))
                cand, live = cand or [""], live or [""]  # kept in the plan with no hash, so `check` stops on it
            files.append({"path": m.group(1).replace("\\", "/"), "candidate": cand[0], "live": live[0]})
    return files, probs


def pin(candidate, targets, names):
    """The file rows for what is on disk now. Raises ValueError when a file cannot be pinned."""
    if not os.path.isdir(candidate):
        raise ValueError("no candidate folder %s" % candidate)
    if not names:
        names = []

        def cannot_list(e):
            raise ValueError("cannot list %s: %s" % (e.filename, e))

        for folder, folders, found in os.walk(candidate, onerror=cannot_list):
            for name in folders + found:
                rel = os.path.relpath(os.path.join(folder, name), candidate).replace(os.sep, "/")
                if name.lower() == ".git" or is_reparse(os.path.join(folder, name)):
                    raise ValueError("%s is a link or git's own folder: name the files to copy with --file" % rel)
                if name in found:
                    names.append(rel)
    files = []
    for rel in sorted({n.replace("\\", "/") if os.name == "nt" else n for n in names}):
        why = bad_path(rel)
        if why:
            raise ValueError("path %r %s" % (rel, why))
        got = []
        for root in [candidate, *targets]:
            p, why = locate(root, rel)
            if why:
                raise ValueError(why)
            got.append(digest(p))
            if not (is_hash(got[-1]) or (got[-1] == "absent" and len(got) > 1)):
                raise ValueError("%s in %s is %s" % (rel, root, got[-1]))
        files.append({"path": rel, "candidate": got[0], "live": got[1] if len(set(got[1:])) == 1 else got[1:]})
    if not files:
        raise ValueError("no files under %s" % candidate)
    return files


def make_plan(a):
    a.target = list({os.path.normcase(os.path.realpath(t)): t for t in reversed(a.target)}.values())[::-1]
    try:
        files, probs = read_manifest(a.manifest) if a.manifest else (pin(a.candidate, a.target, a.file), [])
    except (OSError, ValueError) as e:
        print("cannot make a plan%s: %s" % (" from " + a.manifest if a.manifest else "", e))
        return 2
    if os.path.lexists(a.out):  # an earlier plan may be made again; nothing else is written over
        try:
            old = read_plan(a.out)
        except (OSError, ValueError):
            old = None
        if not (isinstance(old, dict) and {"candidate", "targets", "files", "receipt"} <= set(old)):
            print("cannot write the plan: %s exists and is not a plan" % a.out)
            return 2
    out = os.path.abspath(a.out)
    out_dir = os.path.dirname(out)

    def rel(p):
        try:
            return os.path.relpath(os.path.abspath(p), out_dir)
        except ValueError:  # another drive
            return os.path.abspath(p)

    plan = {"name": a.name or os.path.basename(a.manifest or os.path.abspath(a.candidate)), "candidate": rel(a.candidate),
            "targets": [{"path": rel(t), "head": a.head} if a.head is not None else rel(t) for t in a.target],
            "files": files, "receipt": rel(a.receipt or os.path.splitext(out)[0] + "-receipt.json")}
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(plan, fh, indent=1)
            fh.write("\n")
    except OSError as e:
        print("cannot write the plan: %s" % e)
        return 2
    for f in files:
        if not bad_path(f["path"]) and not os.path.lexists(os.path.join(a.candidate, *parts(f["path"]))):
            probs.append("MISSING %s: not in the candidate folder (kept in the plan, so `check` stops on it)" % f["path"])
    for p in probs:
        print(p)
    code = run(out, False)
    if a.head is None:
        for t in a.target:
            if os.path.isdir(t) and git(t, "rev-parse", "--is-inside-work-tree")[1].strip() == "true":
                print("note: %s is in a git work tree; --head COMMIT also stops on a moved head or staged work" % t)
    ok = code == 0 and not probs
    print("%d files in the plan %s; %s" % (len(files), a.out, ("all as the manifest says" if a.manifest else
          "pinned as they are now: apply it only if these are the files reviewed") if ok
          else "SOMETHING DIFFERS: fix it before `apply`"))
    return 0 if ok else 1


def main(argv=None):
    safe_stdout()
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0] + " Dry run unless `apply --write`.",
                                 epilog="Exit: 0 clean or written and verified; 1 stopped, no live file written; "
                                        "2 bad usage; 3 the write began and something failed.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan", help="pin the hashes in PLAN.json, from a manifest table or the disk, and check it")
    p.add_argument("manifest", nargs="?", help="markdown table: `path` | candidate sha256 | live sha256 or `absent`")
    p.add_argument("--candidate", required=True, help="folder holding the candidate files")
    p.add_argument("--target", action="append", required=True, help="live folder (repeat for more)")
    p.add_argument("--file", action="append", default=[], metavar="PATH",
                   help="without a manifest: pin this file, relative to the candidate folder (repeat; default: all)")
    p.add_argument("--head", help="reviewed git commit of every target (adds the git checks)")
    p.add_argument("--receipt", help="new file for the result (default: PLAN-receipt.json beside the plan)")
    p.add_argument("--out", required=True, help="PLAN.json to write")
    p.add_argument("--name", help="what this plan is (default: the manifest's file name or the candidate folder's)")
    c = sub.add_parser("check", help="compare a plan with the disk; writes nothing")
    c.add_argument("plan", help="PLAN.json")
    r = sub.add_parser("apply", help="check a plan; with --write, back up, write, read back and write a receipt")
    r.add_argument("plan", help="PLAN.json")
    r.add_argument("--write", action="store_true", help="write (without it: a dry run)")
    r.add_argument("--by", help="who applies it, for the receipt (or APPLY_OPERATOR)")
    r.add_argument("--model", help="the model that made the files, for the receipt; `none` if none did (or APPLY_MODEL)")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        if a.manifest and a.file:
            p.error("--file goes without a manifest: the manifest names the files")
        return make_plan(a)
    if a.cmd == "check":
        return run(a.plan, False)
    by, model = a.by or os.environ.get("APPLY_OPERATOR"), a.model or os.environ.get("APPLY_MODEL")
    if a.write and not (by and model):
        print("refusing to write: a receipt names who and which model; give --by and --model (or APPLY_OPERATOR and "
              "APPLY_MODEL)")
        return 2
    return run(a.plan, a.write, (by or "not given", model or "not given"))


if __name__ == "__main__":
    sys.exit(main())
