"""Lane : hold a big run's folder open, and close it with one short page.

The chat that conducts a run opens a lane when it decides to, before the run. The agents inside the run never use
it. A second chat, on another login on the same computer, can enter the lane to confirm findings and compare.

  lane.py open ROOT LANE [--model DIR] [--every 60] [--reserve] [--gpu-idle 30] [--note "what the run is"]
  lane.py changed LANE [--no-refresh]
  lane.py check LANE FINDINGS [--out FILE]
  lane.py compare FILE_A FILE_B
  lane.py close LANE [--page FILE] [--holder-ended]
  lane.py status LANE

open     counts ROOT into LANE/count-open (how things were; nothing is opened), builds the index in LANE/index and
         starts `holder.py keep` on it, detached, then writes LANE/LANE.json. While it waits for the holder the state
           is "opening"; an open cut short there leaves that state, and close ends it. Without the model or its packages the
         lane is still opened, by the count alone ("held": false). A holder that is not live in time is stopped with
         every process it started; "why_not_held" says so, or names the processes it could not confirm stopped.
         A model value ending in @mean is refused: the holder supports cls pooling only.
changed  every file added, changed (size or time) and deleted since open, of any kind. LANE is left out. Only this
         lane's own holder, as status judges it, is asked to refresh first; the lists are always this command's own walk.
         A lane an earlier version opened names no open, so its holder is judged by root alone, by status as here.
check    FINDINGS has one finding a line: path, line, quoted words, separated by tabs. Each is confirmed through this
         lane's own holder when it is live (the call `bridge.py confirm` makes), else from the file on disk. Which
         holder is judged once, as status judges it, and every batch goes to that one; any other is asked nothing. A line starting
         with # is a comment, unless it is a row for a file whose name starts with # (no space after the #).
compare  two check outputs, or two findings files: which rows agree, which differ, which only one has.
close    runs changed, writes the closing page (default LANE/CLOSE.md), stops the holder this lane's own open
         started, sets the state "closed". Run it on the computer and login that opened the lane: a lane opened
         elsewhere, or a held lane of an earlier version, is refused and nothing is stopped. --holder-ended is your own word
         that the holder has ended, for a held lane with no notice left; it asks nothing of a holder.
         Close never deletes or moves anything in ROOT. --page FILE must be outside ROOT, and a new name or the page of
         an earlier close of this ROOT: any other file is refused before the holder is asked, and the lane stays open.
status   opening, open or closed, held or not, since when, and the holder's own status when it is live. "notice" says
         whose holder LIVE.json names. Only this lane's own holder is asked: one for this ROOT, started by this lane's
         open. A holder of another root or another open is named there and asked nothing.

Examples:
  python lane.py open "C:/work/project" "C:/lanes/run-12" --note "fix the parser, 40 agents"
  python lane.py changed "C:/lanes/run-12"
  python lane.py check "C:/lanes/run-12" findings.tsv --out checked-b.tsv
  python lane.py compare checked-a.tsv checked-b.tsv
  python lane.py close "C:/lanes/run-12"
On Linux and macOS the command is python3 and the folders are written the POSIX way:
  python3 lane.py open ~/work/project ~/lanes/run-12 --note "fix the parser, 40 agents"
  python3 lane.py close ~/lanes/run-12

Every command prints one JSON object. Exit codes: 0 done; 2 bad usage; 3 the lane is in the wrong state (open on an
open lane, close on a closed one) or close refused it and stopped nothing (opened elsewhere, a holder that is not
shown to be its own); 4 not a lane; 5 check: at least one finding not confirmed; 6 compare: the two
differ; 7 a step failed. Standard library only: the other scripts are started as processes.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import contextlib
import errno
import getpass
import hashlib
import http.client
import io
import json
import os
from pathlib import Path
import platform
import re
import signal
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import count  # noqa: E402
EXIT_OK, EXIT_USAGE, EXIT_STATE, EXIT_NO_LANE, EXIT_NOT_CONFIRMED, EXIT_DIFFER, EXIT_FAILED = 0, 2, 3, 4, 5, 6, 7
PAGE_HEAD_BYTES, PAGE_MARK_BYTES, DRAFT_TRIES = 65_536, 4_000_000, 20     # how much of a file close reads to know its own page;
#                                                                           the most it hashes to see a change; names tried for a draft
PAGE_LIST = 200          # each list on the closing page is cut here, with a count of the rest
LIVE_WAIT = 300          # seconds open waits for the holder's LIVE.json
STOP_WAIT = 60           # seconds close waits for LIVE.json to go
KEEPER_WAIT = 5          # seconds close then waits for the holder's keeper to end
KILL_WAIT = 10           # seconds a failed open waits for the processes it ends to be gone
ASK_AT_ONCE = 4          # findings check puts to the holder at one time; its listen queue takes five
FIRST_LINE = 300         # characters of a verdict's first line the closing page shows
MARGIN = 3               # lines either side a quote may sit on, as the holder's confirm allows
LINE_MAX = 64 * 1024 * 1024    # characters of one line the disk check holds in memory; a longer one is refused,
                               # and all of a verdict's first line that close reads


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def say(obj, code=EXIT_OK):
    print(json.dumps(obj, indent=1, ensure_ascii=False))
    return code


def child_env():
    return {**os.environ, "PYTHONUTF8": "1"}


# ---- the lane's own notes -----------------------------------------------------------------------------------------

def read_note(path, encoding):
    """The text of a note. Windows can refuse it for a moment while another process replaces or deletes it, so a
    refusal is tried again for about a second, as write_lane does."""
    for n in range(20):
        try:
            return path.read_text(encoding=encoding)
        except PermissionError:
            if n == 19:
                raise
            time.sleep(0.05)


def read_lane(lane):
    """LANE.json as a dict, or None when there is none. ValueError when it is there but cannot be used."""
    p = Path(lane) / "LANE.json"
    if not p.is_file():
        return None
    try:
        info = json.loads(read_note(p, "utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"not a lane: LANE.json in {lane} cannot be read: {exc}") from exc
    if not isinstance(info, dict) or not isinstance(info.get("root"), str):
        raise ValueError(f"not a lane: LANE.json in {lane} is not an object with a root")
    return info


def write_lane(lane, info):
    p = Path(lane) / "LANE.json"
    tmp = p.with_name(f"LANE.json.{os.getpid()}.tmp")    # its own: a close and a second chat can write at one time
    try:
        tmp.write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding="utf-8")
        for n in range(20):
            try:
                return os.replace(tmp, p)
            except PermissionError:                   # Windows, while another chat reads it: tried for about a second
                if n == 19:
                    raise
                time.sleep(0.05)
    except BaseException:
        with contextlib.suppress(OSError):
            tmp.unlink(missing_ok=True)
        raise


@contextlib.contextmanager
def opening(lane):
    """True while this command alone may open or close LANE, False when another open or close has it, None when the
    lock cannot be taken at all (a drive or a system without locks, or another error). None is never taken as held: an
    open or close then refuses. The system drops the lock when the process ends, however it ends, so a crash leaves
    nothing to clear."""
    with open(Path(lane) / "open.lock", "a+b") as fh:
        mine = True
        try:
            if sys.platform == "win32":               # the system itself, as bridge.live_lock asks it
                import msvcrt
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (BlockingIOError, PermissionError):
            mine = False
        except (OSError, ImportError):                # a drive, or a system, without locks: not held, so nothing may go on
            mine = None
        yield mine


NO_LANE_LOCK = "The lane could not be locked. No lane was opened or closed. Check this folder or use a local drive."


def live_note(lane):
    return Path(lane) / "index" / "LIVE.json"


def read_live(lane):
    """LIVE.json as a dict, or None when it is not there. ValueError when it cannot be read as one."""
    try:
        live = json.loads(read_note(live_note(lane), "utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as exc:
        raise ValueError(f"LIVE.json cannot be read: {exc}") from exc
    if not isinstance(live, dict):
        raise ValueError("LIVE.json is not an object")
    return live


def endpoint(live):
    """(port, token) of the holder this notice names, or None when it names none that can be asked."""
    try:
        port, token = int(live["port"]), live["token"]
    except (KeyError, TypeError, ValueError, OverflowError):
        return None
    return (port, token) if isinstance(token, str) and token and 0 < port < 65536 else None


def ask_holder(lane, path, payload, at=False):
    """The bridge's own call, made in this process. None when the holder is not live or refused. at: the (port, token) of a
    notice the caller has read and judged; the question then goes to that holder and no other, and LIVE.json is not read
    again. at=None: the judged notice named no holder that can be asked, so nothing is sent."""
    if at is None or not live_note(lane).is_file():
        return None
    sys.path.insert(0, str(HERE))
    import bridge                                     # standard library only, like this file
    try:
        with contextlib.redirect_stdout(io.StringIO()):     # the bridge prints its own notes; this command prints one object
            if at:
                return bridge.call_at(at[0], at[1], path, payload)
            return bridge.call(str(Path(lane) / "index"), path, payload)
    except (SystemExit, OSError, ValueError, KeyError, TypeError, http.client.HTTPException):
        return None                                   # the last five: a damaged LIVE.json, or an answer cut short


# ---- counting -----------------------------------------------------------------------------------------------------

def same_folder(a, b):
    """True when two paths name one folder, however each is typed. False when either is not there."""
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


_MACHINE = []                                         # worked out once a run


def windows_sid():
    """The security id of the login this process runs as, as text. Windows only. OSError when it cannot be asked for."""
    import ctypes
    from ctypes import wintypes
    advapi, kernel = ctypes.WinDLL("advapi32", use_last_error=True), ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes, kernel.LocalFree.argtypes = [wintypes.HANDLE], [ctypes.c_void_p]
    advapi.OpenProcessToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE)]
    advapi.GetTokenInformation.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
    advapi.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.LPWSTR)]
    access = wintypes.HANDLE()
    if not advapi.OpenProcessToken(kernel.GetCurrentProcess(), 0x0008, ctypes.byref(access)):      # TOKEN_QUERY
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        size = wintypes.DWORD()
        advapi.GetTokenInformation(access, 1, None, 0, ctypes.byref(size))                        # 1: TokenUser; asks its size
        held = ctypes.create_string_buffer(size.value)
        if not size.value or not advapi.GetTokenInformation(access, 1, held, size, ctypes.byref(size)):
            raise ctypes.WinError(ctypes.get_last_error())
        text = wintypes.LPWSTR()
        if not advapi.ConvertSidToStringSidW(ctypes.cast(held, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.byref(text)):
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            return str(text.value)
        finally:
            kernel.LocalFree(text)
    finally:
        kernel.CloseHandle(access)


def machine_key():
    """(key, kind, host): a word for this computer and login that another computer or login does not share, how it is
    known, and the computer's name for messages. The key is a hash of the system's machine id and the system's own id for
    the login (the user id; on Windows the security id); neither is kept as it is. kind is "machine-id" only when the
    system gave both. Without them the key is made of names, and kind is "name": a name can be changed, shared or handed
    on, so it can show a lane is from elsewhere, and is never proof that a lane, a notice or a process is this login's own."""
    if not _MACHINE:
        ident = who = ""
        windows = sys.platform == "win32"             # the system itself, whatever this module's `os` is made to say
        with contextlib.suppress(OSError, ValueError, ImportError, AttributeError):
            if windows:
                import winreg
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography") as key:
                    ident = str(winreg.QueryValueEx(key, "MachineGuid")[0]).strip()
            else:
                for place in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
                    with contextlib.suppress(OSError):
                        with open(place, encoding="ascii", errors="replace") as fh:
                            ident = fh.read(200).strip()
                    if ident:
                        break
        with contextlib.suppress(OSError, ValueError, ImportError, AttributeError):
            who = windows_sid() if windows else str(os.getuid())
        host = platform.node() or "this computer"
        if ident and who:
            parts, kind = ("id", ident, who), "machine-id"
        else:                                         # a child started with no environment has no user name either: that is said, not guessed
            try:
                name = getpass.getuser()
            except (OSError, KeyError, ImportError):
                name = ""
            parts, kind = ("name", ident, who, host, name), "name"
        key = hashlib.sha256("\0".join(parts).encode("utf-8", "backslashreplace")).hexdigest()[:32]
        _MACHINE.append((key, kind, host))
    return _MACHINE[0]


def recorded(info):
    """True when LANE.json names its open and says where it was opened, in the form this version writes. A lane of an
    earlier version does neither, and one whose record is empty or damaged counts the same: not shown, so not assumed."""
    on, word = info.get("opened_on"), info.get("opening")
    return (isinstance(word, str) and bool(word) and isinstance(on, dict) and isinstance(on.get("key"), str) and bool(on["key"])
            and on.get("kind") in ("machine-id", "name"))


def is_own(info):
    """True when LANE.json shows this lane was opened by this login on this computer, by the system's own ids, and names
    the open that made it. Only then do process ids, a holder's silence or a notice left behind say anything here."""
    return (recorded(info) and info["opened_on"]["kind"] == "machine-id" and machine_key()[1] == "machine-id"
            and info["opened_on"]["key"] == machine_key()[0])


def not_here(info):
    """Why this lane is not this computer's to close, or an empty string. Told by what open recorded in LANE.json. A lane
    that records nothing (one opened by an earlier version) is not refused: what cannot be shown of it is in may_clear."""
    on = info.get("opened_on")
    if isinstance(on, dict) and on.get("key") and on["key"] != machine_key()[0]:
        return (f"this lane was opened on {on.get('host') or 'another computer'}, by another computer or login. "
                "Close it there. Nothing was stopped or written here")
    return ""


LEGACY = ("this lane was opened by an earlier version and does not name the open that started its holder, so close cannot "
          "tell that holder from another")


def whose(info, live):
    """Why the holder this notice names is not shown to be this lane's own, or an empty string. Asked before anything is
    sent to it. A holder publishes the word its lane gave it at the open, and a restart by keep carries the word on."""
    if not recorded(info):
        return LEGACY
    if live.get("opening") != info["opening"]:
        return "the notice is from a holder that this lane's open did not start"
    return ""


def may_clear(info, live, judged):
    """Why close may not clear a silent, ended holder's notice by itself, or an empty string when it may. Process ids say
    nothing about another computer or login. So the lane must be shown to be this login's own, by the system's ids; the
    notice must carry this lane's own word for its open; and the bytes compared at the removal must be the notice that
    was judged."""
    if not recorded(info):
        return LEGACY
    if not is_own(info):
        return "this computer gives no machine id or login id to know its own lanes by"
    try:
        if whose(info, live) or judged is None or json.loads(judged) != live:
            return "the notice is not the one that was judged, or is not this lane's holder's"
    except ValueError:
        return "the notice is not the one that was judged, or is not this lane's holder's"
    return ""


def clear_note(note, judged):
    """Remove the notice whose bytes were judged to be a dead holder's. The look at it and the removal are one step, under
    the lock that every writer of LIVE.json shares (bridge.live_lock): a holder publishing its own waits, or is waited
    for. Returns an empty string when the judged notice is gone, by this or by its holder; else why it was kept: another
    notice is there now, or the lock could not be taken. Nothing is renamed or hidden on the way."""
    sys.path.insert(0, str(HERE))
    import bridge                                     # standard library only, like this file
    with bridge.live_lock(note.parent) as alone:
        if alone is not True:
            return "the lock on LIVE.json could not be taken, so it was left as it is"
        try:
            there = note.read_bytes()
        except FileNotFoundError:
            return ""
        if there != judged:
            return "a holder wrote its notice while the old one was being judged"
        note.unlink()
        return ""


def under(path, folder):
    """True when `path` lies in `folder`, however either is typed: by the resolved names, and by each parent that is there."""
    with contextlib.suppress(OSError, ValueError):
        if path != Path(folder).resolve() and path.is_relative_to(Path(folder).resolve()):
            return True
    return any(same_folder(p, folder) for p in path.parents)


def own_page(dest, root):
    """True when the file is a closing page of this project: what an earlier close wrote, and so what a close may replace.
    Told by the lines close itself writes, the root among them. A title that looks like a page's is not enough."""
    said = f"- Root: {root}".encode("utf-8", "backslashreplace").decode("utf-8")      # as close writes it
    try:
        with open(dest, "rb") as fh:                  # the start only: the title, a note of any number of lines, then these lines
            head = fh.read(PAGE_HEAD_BYTES).decode("utf-8", "replace").replace("\r\n", "\n")
    except OSError:
        return False
    return head.startswith("# Lane closed: ") and re.search(
        "\n\n" + re.escape(said) + r"\n- Opened: [^\n]*\n- Closed: [^\n]*\n- Held by the holder: ", head) is not None


def page_refusal(dest, root, lane):
    """Why close may not write its page at `dest`, or an empty string. Close puts the page in place over whatever is there,
    so the page may not be a file of the project, and may replace only an earlier closing page of this project.
    One file under the project is its own: the CLOSE.md of a lane that is itself inside the project (a count-only lane).
    The place is judged by the folder it is really in and the name as given: what is replaced is that entry, so a link
    there is refused wherever it leads, and so is anything that is not an ordinary file."""
    try:
        place, mine = dest.parent.resolve() / dest.name, Path(lane).resolve()
    except OSError as exc:
        return f"{dest} could not be found: {exc}"
    if under(place, root) and not (under(mine, root) and place == mine / "CLOSE.md"):
        return f"{dest} is inside the project. Give a page outside {root}, or leave --page out"
    try:
        there = os.lstat(dest)
    except FileNotFoundError:
        return ""
    except OSError as exc:
        return f"{dest} could not be looked at: {exc}"
    if not stat.S_ISREG(there.st_mode):
        return f"{dest} is there and is a link or not an ordinary file. Give a new name"
    if not own_page(dest, root):
        return f"{dest} is there and is not an earlier closing page of this project. Give a new name, or move it away first"
    return ""


def page_mark(dest):
    """What is at the page's place now: None when nothing is, else a hash of its bytes ("" when it cannot be read; its kind,
    size and time when it is no ordinary file or is too big to be a page). Taken when the page is first allowed and again
    before it is put in place, so a file that came or changed meanwhile is seen."""
    try:
        there = os.lstat(dest)
    except FileNotFoundError:
        return None
    except OSError:
        return ""
    if not stat.S_ISREG(there.st_mode) or there.st_size > PAGE_MARK_BYTES:
        return f"{there.st_mode}:{there.st_size}:{there.st_mtime_ns}"
    try:
        return hashlib.sha256(Path(dest).read_bytes()).hexdigest()
    except OSError:
        return ""


def place_page(draft, dest, over):
    """Put the draft at the page's place. `over` is True when an earlier page of this project is being replaced. A new page
    is placed only where nothing is: by a hard link, which fails when a file has appeared, or where the volume has no hard
    links by a rename (Windows refuses to rename over a file). Elsewhere one last look comes first, and is the only gap left."""
    if over:
        os.replace(draft, dest)
        return
    try:
        os.link(draft, dest)
    except FileExistsError:
        raise
    except OSError:
        if os.name != "nt" and os.path.lexists(dest):
            raise FileExistsError(errno.EEXIST, "a file has appeared at the page's place", str(dest)) from None
        (os.rename if os.name == "nt" else os.replace)(draft, dest)


def disk_name(folder, name):
    """`name` as the disk spells it in `folder`: a volume that ignores case takes it typed in any case."""
    try:
        names = os.listdir(folder)
    except OSError:
        return name
    if name in names or not os.path.lexists(folder / name):
        return name
    return next((n for n in names if same_folder(folder / n, folder / name)), name)


def lane_prefix(root, lane):
    """LANE's path relative to ROOT with forward slashes, or None when it is outside ROOT. ROOT is found by what it
    is, not by how it is typed, and each name below it is taken as the disk has it, as the walk gives it."""
    root, lane = Path(root).resolve(), Path(lane).resolve()
    up = next((p for p in (lane, *lane.parents) if p == root or same_folder(p, root)), None)
    if up is None:
        return None
    at = root
    for part in lane.relative_to(up).parts:
        at = at / disk_name(at, part)
    rel = at.relative_to(root).as_posix()
    return rel if rel != "." else ""


def in_lane(rel, prefix):
    if prefix is None:
        return False
    a, b = (rel.lower(), prefix.lower()) if os.name == "nt" else (rel, prefix)
    return b == "" or a == b or a.startswith(b + "/")


class Walked(dict):
    """What walk found, and the folders and entries it could not read: their files are in neither."""
    unread = frozenset()


def walk(root):
    """Match the opening snapshot exactly, including link and junction exclusions."""
    sys.path.insert(0, str(HERE))
    import count
    unread = set()
    found = Walked((rel, (size, modified)) for rel, size, modified, _ in count.walk(root, unread=unread))
    found.unread = unread
    return found


def load_snapshot(lane):
    files = {}
    for line in (Path(lane) / "count-open" / "files.tsv").read_text(encoding="utf-8").splitlines():
        parts = line.split("\t", 3)
        if len(parts) == 4:
            files[count.decode_path(parts[3])] = (int(parts[0]), int(parts[1]))
    return files


def drop_lane_rows(folder, prefix):
    """count.py counts the whole root; when LANE sits inside it, take LANE's own files back out."""
    if prefix is None:
        return
    for name in ("files.tsv", "hashes.tsv"):
        p = Path(folder) / name
        if p.is_file():
            keep = [line for line in p.read_text(encoding="utf-8").splitlines(True)
                    if not in_lane(count.decode_path(line.rstrip("\n").split("\t", 3)[-1]), prefix)]
            tmp = p.with_name(f"{name}.{os.getpid()}.tmp")    # replaced whole, as write_lane does: a cut one reads as files added
            try:
                with open(tmp, "w", encoding="utf-8", newline="\n") as fh:    # Path.write_text takes newline only from Python 3.10
                    fh.write("".join(keep))
                count.replace_file(tmp, p)
            except BaseException:
                with contextlib.suppress(OSError):
                    tmp.unlink(missing_ok=True)
                raise


# ---- open ---------------------------------------------------------------------------------------------------------

def missing(model):
    """What the holder lacks on this machine (meaning_packet.missing_parts), and the model folder it would use."""
    sys.path.insert(0, str(HERE))
    import meaning_packet as mp                       # its import needs nothing outside the standard library
    return mp.missing_parts(model), str(mp.model_dir(model)[0])


def mean_suffix(model):
    """The raw model value open would use (--model, else meaning_packet's variable) when it ends with @mean, else None."""
    sys.path.insert(0, str(HERE))
    import meaning_packet as mp
    raw = model or os.environ.get(mp.MODEL_ENV) or ""
    return raw if raw.endswith("@mean") else None


def windows_kernel():
    """kernel32 with the calls stop_tree needs, and the record its process list is read into."""
    import ctypes
    from ctypes import wintypes as w

    class Entry(ctypes.Structure):                    # PROCESSENTRY32W
        _fields_ = [("size", w.DWORD), ("usage", w.DWORD), ("pid", w.DWORD), ("heap", ctypes.c_size_t), ("module", w.DWORD),
                    ("threads", w.DWORD), ("parent", w.DWORD), ("priority", w.LONG), ("flags", w.DWORD), ("exe", w.WCHAR * 260)]
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    for name, result, args in (("CreateToolhelp32Snapshot", w.HANDLE, [w.DWORD, w.DWORD]),
                               ("Process32FirstW", w.BOOL, [w.HANDLE, ctypes.POINTER(Entry)]),
                               ("Process32NextW", w.BOOL, [w.HANDLE, ctypes.POINTER(Entry)]),
                               ("OpenProcess", w.HANDLE, [w.DWORD, w.BOOL, w.DWORD]),
                               ("GetProcessTimes", w.BOOL, [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4),
                               ("TerminateProcess", w.BOOL, [w.HANDLE, w.UINT]),
                               ("WaitForSingleObject", w.DWORD, [w.HANDLE, w.DWORD]),
                               ("CloseHandle", w.BOOL, [w.HANDLE])):
        call = getattr(k, name)
        call.restype, call.argtypes = result, args
    return k, Entry


def started_at(k, handle):
    """When a process started, as a Windows file time (100 ns steps since 1601), or None."""
    import ctypes
    from ctypes import wintypes as w
    t = [w.FILETIME() for _ in range(4)]
    ok = k.GetProcessTimes(handle, *(ctypes.byref(x) for x in t))
    return (t[0].dwHighDateTime << 32) + t[0].dwLowDateTime if ok else None


def start_times():
    """{process id: when it started, as started_at gives it} of every process, read without opening any: Windows refuses
    to open some, such as another login's. {} when Windows does not give the list."""
    import ctypes
    from ctypes import wintypes as w

    class Info(ctypes.Structure):                     # the first part of SYSTEM_PROCESS_INFORMATION
        _fields_ = [("next", ctypes.c_uint32), ("threads", ctypes.c_uint32), ("skipped", ctypes.c_int64 * 3),
                    ("created", ctypes.c_int64), ("used", ctypes.c_int64 * 2), ("name_size", ctypes.c_uint32),
                    ("name", ctypes.c_void_p), ("priority", ctypes.c_int32), ("pid", ctypes.c_size_t)]
    query = ctypes.WinDLL("ntdll").NtQuerySystemInformation
    query.restype, query.argtypes = w.LONG, [w.ULONG, ctypes.c_void_p, w.ULONG, ctypes.POINTER(w.ULONG)]
    size = 1 << 19
    for _ in range(5):                                # the list can grow between two calls
        buf, needed = ctypes.create_string_buffer(size), w.ULONG()
        status = query(5, buf, size, ctypes.byref(needed))    # SystemProcessInformation
        if status == 0:
            break
        if status & 0xFFFFFFFF != 0xC0000004:         # STATUS_INFO_LENGTH_MISMATCH: the buffer is too small
            return {}
        size = max(size * 2, needed.value + 65536)
    else:
        return {}
    at, times = 0, {}
    while True:
        info = Info.from_buffer(buf, at)
        times[info.pid] = info.created
        if not info.next:
            return times
        at += info.next


def file_time(unix_ns):
    return unix_ns // 100 + 116_444_736_000_000_000


def stop_tree_windows(proc):
    """Windows keeps no process groups to end, so follow the parent ids. The list is read before anything is ended,
    because a venv's python.exe is a launcher that takes its own child with it and so cuts the chain. It is read again
    until a pass finds nothing new and nothing alive. Every process found is held open, so its id cannot be reused. One
    that had already ended cannot be held: only what started before that was seen can be its child."""
    import ctypes
    from time import time_ns
    k, Entry = windows_kernel()

    def born(handle):
        return started_at(k, handle)

    def parents():
        """[(process id, parent id)] of every process, or None when Windows does not give the list."""
        snap = k.CreateToolhelp32Snapshot(2, 0)       # TH32CS_SNAPPROCESS
        if snap in (None, ctypes.c_void_p(-1).value):
            return None
        try:
            e, rows = Entry(size=ctypes.sizeof(Entry)), []
            more = k.Process32FirstW(snap, ctypes.byref(e))
            while more:
                rows.append((e.pid, e.parent))
                more = k.Process32NextW(snap, ctypes.byref(e))
            return rows or None
        finally:
            k.CloseHandle(snap)

    def grab(pid):
        return k.OpenProcess(0x00101001, False, pid)  # SYNCHRONIZE | QUERY_LIMITED_INFORMATION | TERMINATE

    def alive():
        return [pid for pid, (handle, _) in tree.items() if handle and k.WaitForSingleObject(handle, 0) != 0]
    tree, refused = {}, set()                         # process id: (handle, when it started)
    ended = {}                                        # process id: when it was found already ended
    end = time.monotonic() + KILL_WAIT
    try:
        handle = grab(proc.pid)                       # proc still holds the process, so this id is the right one
        tree[proc.pid] = (handle, born(handle) if handle else None)
        if tree[proc.pid][1] is None:                 # without its start time, a reused id could pass for its child
            proc.kill()
            return [proc.pid]
        while True:
            left, times, rows, new = alive(), start_times(), parents(), False      # the times first: an id in both is no newer than its row
            refused.clear()                           # one that was only on its way out is gone by the next pass
            again = rows is not None
            while again:                              # children of children, in whatever order the list gives them
                again = False
                for pid, parent in rows:
                    if parent not in tree or pid in tree or pid in refused:
                        continue
                    handle = grab(pid)
                    if not handle:
                        if ctypes.get_last_error() != 87:      # 87: it has already ended
                            started = start_times().get(pid)
                            if started is None or tree[parent][1] <= started <= ended.get(parent, started):
                                refused.add(pid)      # else a reused id, as below
                            continue
                        started = times.get(pid)      # its own start, where known: a stranger's child left under this id is older
                        if started is None or not tree[parent][1] <= started <= ended.get(parent, started):
                            started = tree[parent][1]
                        tree[pid], again = (None, started), True
                        ended[pid] = file_time(time_ns())
                        continue
                    started = born(handle)
                    if started is None or not tree[parent][1] <= started <= ended.get(parent, started):
                        # older than its parent, or younger than its parent's end: a reused id, not ours
                        k.CloseHandle(handle)
                        if started is None:
                            refused.add(pid)
                        continue
                    tree[pid], again, new = (handle, started), True, True
            if rows is not None and not new and not left and not refused:
                return []
            if time.monotonic() >= end:
                return sorted({*alive(), *refused}) or [proc.pid]
            for pid in alive():
                k.TerminateProcess(tree[pid][0], 1)
            time.sleep(0.05)
    finally:
        for handle, _ in tree.values():
            if handle:
                k.CloseHandle(handle)


PROC = "/proc"           # Linux lists its processes here; where there is none (macOS), nothing below changes


def proc_stat(pid):
    """(state, process group) of a process as Linux's /proc gives them, or None when it cannot be read."""
    try:
        with open(os.path.join(PROC, str(pid), "stat"), encoding="utf-8", errors="replace") as fh:
            rest = fh.read().rsplit(")", 1)[1].split()    # the name before the ) may hold spaces and brackets
        return rest[0], int(rest[2])
    except (OSError, IndexError, ValueError):
        return None


def only_zombies(group):
    """True when every process still in this group has ended and only waits to be collected. A container whose
    first process collects nothing keeps them for good, and a signal to the group goes on succeeding."""
    try:
        names = os.listdir(PROC)
    except OSError:
        return False
    found = [s for s in (proc_stat(n) for n in names if n.isdecimal()) if s and s[1] == group]
    return bool(found) and all(state == "Z" for state, _ in found)


def group_members(group):
    """(pid, state) of each process in this group, or None when they cannot be listed."""
    try:
        names = os.listdir(PROC)
    except OSError:                                   # macOS has no /proc: ask ps
        try:
            r = subprocess.run(["ps", "-A", "-o", "pid=,pgid=,stat="], capture_output=True, text=True, env=child_env(),
                               stdin=subprocess.DEVNULL, timeout=10, check=True)
            rows = [line.split() for line in r.stdout.splitlines()]
            return [(int(pid), state[0]) for pid, pgid, state in rows if int(pgid) == group]
        except (OSError, ValueError, subprocess.SubprocessError):
            return None
    found = ((int(n), proc_stat(n)) for n in names if n.isdecimal())
    return [(pid, s[0]) for pid, s in found if s and s[1] == group]


def group_left(group, wait=2.0):
    """Linux and macOS, once keep is gone: the ids in its process group not confirmed gone, after up to `wait` s for
    them to end. A holder still loading has no notice and outlives keep. Nothing is ended here."""
    if os.name == "nt" or type(group) is not int or group <= 0:
        return []
    end = time.monotonic() + wait
    while True:
        try:
            os.killpg(group, 0)                       # signal 0 sends nothing, it only asks
        except ProcessLookupError:
            return []
        except PermissionError:                       # not proof that the group is empty
            pass
        members = group_members(group)
        left = [pid for pid, state in members if state != "Z"] if members else [group]
        if not left or members and group in left:     # only zombies, or a later process has keep's old id
            return []
        if time.monotonic() >= end:
            return left
        time.sleep(0.05)


def stop_tree(proc):
    """End `holder.py keep` and everything it started: the holder itself is keep's child, and outlives it otherwise.
    Returns the process ids not confirmed gone, so [] means that all of them have ended."""
    if os.name == "nt":
        left = stop_tree_windows(proc)
        proc.poll()
        return left
    end = time.monotonic() + KILL_WAIT
    while True:
        try:
            os.killpg(proc.pid, signal.SIGKILL)       # keep leads its own session, so this is its group and no other
        except ProcessLookupError:
            return []
        except PermissionError:                       # macOS says this of a group whose last members are ending
            pass
        proc.poll()                                   # collect keep, or its group never empties
        if only_zombies(proc.pid):                    # all ended; nothing on this machine collects them
            return []
        if time.monotonic() >= end:
            return [proc.pid]
        time.sleep(0.05)


def drop_dead_note(lane, all_gone=False, opening=None):
    """Remove the LIVE.json a stopped holder wrote on its way out: it would refuse the next open. One whose process
    still runs stays. all_gone: stop_tree confirmed the whole tree ended, so a notice that names no process goes too.
    opening: the word of the open whose holder was just stopped. A notice that can be read is judged only if it carries
    that word: one with another word, or none, was written by a holder this open did not start, and is left as it is.
    A notice that cannot be read names no open either, so it is not shown to be this one's and is left too: that this
    open's tree has ended says nothing about who wrote it. note_left says what to do about a notice that stayed."""
    try:
        said = live_note(lane).read_bytes()           # the notice that is judged here, and no later one, is what goes
        try:
            told = json.loads(said)
            pid, word = told.get("pid"), told.get("opening")
        except (ValueError, AttributeError):          # not JSON, or not an object: nothing shows whose it is
            return
        if not opening or word != opening:
            return
        if type(pid) is not int or pid <= 0:
            if all_gone:
                clear_note(live_note(lane), said)
            return
        if os.name == "nt":
            gone = wait_for_keeper(pid)
        else:
            try:
                os.kill(pid, 0)
                gone = (proc_stat(pid) or ("",))[0] == "Z"    # ended, and only waits to be collected
            except ProcessLookupError:
                gone = True
        if gone:
            clear_note(live_note(lane), said)
    except (OSError, ValueError, AttributeError):
        return


def note_left(lane):
    """What to add to an error when a notice is still there after a holder was stopped. '' when none is."""
    note = live_note(lane)
    if not note.is_file():
        return ""
    return (f"; {note} was left as it is, because it is not shown to be the notice of a holder that has ended. Check "
            "whose it is, and move it away only once you have confirmed that no holder is running")


def start_holder(root, lane, model, every, reserve=False, gpu_idle=30, named=None, opening=""):
    """Start `holder.py keep` detached, so it outlives this command. Returns (process, None) once LIVE.json is this
    open's own, as status judges a notice (this root, this open's word), or (None, why). Any other notice is waited past
    until the same deadline. After that, the clean-up judges the notice by drop_dead_note's own rule (this open's word
    and whether its process has ended), not by this one. named: called with the process before the wait, to record it.
    opening: this open's own word, which the holder publishes in LIVE.json and keep hands on to every restart, so close
    knows its own lane's holder."""
    log = open(Path(lane) / "holder.log", "a", encoding="utf-8")
    cmd = [sys.executable, "-u", "-B", str(HERE / "holder.py"), "keep", str(root), str(Path(lane) / "index"),
           "--model", model, "--count", str(Path(lane) / "count-open"), "--every", str(every)]
    cmd.extend(["--gpu-idle", str(gpu_idle)])
    if opening:
        cmd.extend(["--opening", opening])
    if reserve:
        cmd.append("--reserve")
    kw = {"stdin": subprocess.DEVNULL, "stdout": log, "stderr": subprocess.STDOUT, "env": child_env(), "close_fds": True}
    proc = None
    try:                                              # from before the start: Ctrl+C does not reach the detached holder
        pressed, old = [], signal.getsignal(signal.SIGINT)
        try:
            # Ctrl+C waits until the process has a name here: one raised inside Popen would leave it running, unnamed.
            if old not in (None, signal.SIG_IGN):     # None: a handler Python did not set, and could not put back
                with contextlib.suppress(ValueError):     # not the main thread: Ctrl+C does not come here
                    signal.signal(signal.SIGINT, lambda *_: pressed.append(1))
            if os.name == "nt":
                flags = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
                try:
                    proc = subprocess.Popen(cmd, creationflags=flags | 0x01000000, **kw)     # CREATE_BREAKAWAY_FROM_JOB
                except OSError:
                    proc = subprocess.Popen(cmd, creationflags=flags, **kw)           # the job does not allow breakaway
            else:
                proc = subprocess.Popen(cmd, start_new_session=True, **kw)
        finally:
            log.close()
            if old is not None:
                with contextlib.suppress(ValueError):
                    signal.signal(signal.SIGINT, old)
        if pressed:
            raise KeyboardInterrupt
        end = time.monotonic() + LIVE_WAIT
        if named:
            named(proc)
        while True:
            late = time.monotonic() >= end            # read before the look, so a holder live at the last moment is kept
            gone = proc.poll() is not None            # before the note: a holder that fails writes one on its way out
            if not gone and live_note(lane).is_file():
                with contextlib.suppress(ValueError):     # a note cut short is not there yet
                    live = read_live(lane)
                    if live is not None and whose_notice(live, {"root": str(root), "opening": opening})[0]:
                        return proc, None
            if gone or late:
                break
            time.sleep(0.5)
    except BaseException:                             # Ctrl+C: no LANE.json will name this holder, so nothing would stop it
        if proc:
            left = stop_tree(proc)
            drop_dead_note(lane, left == [], opening)
        raise
    code = proc.returncode
    left = stop_tree(proc)
    drop_dead_note(lane, left == [], opening)
    unsure = f"the holder is not confirmed stopped, check process {', '.join(map(str, left))}" if left else ""
    kept = note_left(lane)                            # a notice this clean-up could not show to be its own holder's
    if code is not None:
        return None, f"holder.py keep ended with code {code}; " + (f"{unsure}; " if left else "") + f"see holder.log in the lane{kept}"
    return None, (f"no notice from this open's holder after {LIVE_WAIT} s (LIVE.json absent, or not this open's); "
                  f"{unsure or 'the holder was stopped'}; see holder.log in the lane{kept}")


def put_back(lane, old):
    """Leave LANE.json as it was before a failed open: the closed lane's own, or none."""
    with contextlib.suppress(OSError):
        if old:
            write_lane(lane, old)
        else:
            (Path(lane) / "LANE.json").unlink(missing_ok=True)


def cmd_open(a):
    root, lane = Path(a.root), Path(a.lane)
    if not root.is_dir():
        return say({"error": f"ROOT is not a folder: {root}"}, EXIT_USAGE)
    if root.resolve() == lane.resolve() or same_folder(root, lane) or a.every < 0 or a.gpu_idle < 0:
        return say({"error": "use separate folders and non-negative intervals"}, EXIT_USAGE)
    raw = mean_suffix(a.model) if lane_prefix(root, lane) is None else None
    if raw:                                           # only when the holder would be given this model
        return say({"error": f"the model value ends with the @mean suffix: {raw}. The holder supports cls pooling only; "
                             "give --model or PREFETCH_MODEL_DIR a folder without @mean"}, EXIT_USAGE)
    with contextlib.ExitStack() as stack:
        try:                                          # only the folder and its lock: open_lane reports its own failures
            lane.mkdir(parents=True, exist_ok=True)
            mine = stack.enter_context(opening(lane))
        except OSError as exc:
            return say({"error": f"the lane could not be opened for writing: {exc}; it may belong to another login",
                        "lane": str(lane)}, EXIT_FAILED)
        if mine is None:
            return say({"error": NO_LANE_LOCK, "lane": str(lane)}, EXIT_FAILED)
        if not mine:
            return say({"error": "another open or close of this lane is still running", "lane": str(lane)}, EXIT_STATE)
        return open_lane(a, root, lane)


def open_lane(a, root, lane):
    try:
        old = read_lane(lane)
    except ValueError as exc:
        return say({"error": str(exc)}, EXIT_NO_LANE)
    if old and old.get("state") == "open":
        return say({"error": f"this lane is already open (since {old.get('opened')}); close it first", "lane": str(lane)}, EXIT_STATE)
    if old and old.get("state") == "opening":         # this command has the lock, so the open that wrote it is gone
        return say({"error": f"an earlier open of this lane was cut short (since {old.get('opened')}); close it first",
                    "lane": str(lane)}, EXIT_STATE)
    if live_note(lane).exists():
        return say({"error": "holder notice already exists. Check its status before opening this lane."}, EXIT_STATE)
    if old and Path(old["root"]).resolve() != root.resolve() and not same_folder(old["root"], root):
        return say({"error": "lane belongs to another root. Use a new lane."}, EXIT_STATE)
    prefix = lane_prefix(root, lane)
    t = time.perf_counter()
    r = subprocess.run([sys.executable, "-B", str(HERE / "count.py"), "build", str(root), str(lane / "count-open"), "--seconds", "60"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=child_env(), stdin=subprocess.DEVNULL)
    try:
        (lane / "count.log").write_text(r.stdout + r.stderr, encoding="utf-8")
    except OSError as exc:                            # a full disk, or a log another program holds
        return say({"error": f"count.log could not be written: {exc}"}, EXIT_FAILED)
    if r.returncode != 0 or not (lane / "count-open" / "files.tsv").is_file():
        return say({"error": f"count.py build failed with code {r.returncode}; see count.log in the lane"}, EXIT_FAILED)
    drop_lane_rows(lane / "count-open", prefix)
    sys.path.insert(0, str(HERE))
    import packet                                     # the size note; standard library only
    snap = load_snapshot(lane)                        # read once, before LANE.json: nothing may fail between that and the answer
    counted, size_note = len(snap), packet.size_note(sum(s for s, _ in snap.values()), len(snap))
    info = {"root": str(root.resolve()), "lane": str(lane.resolve()), "opened": now(), "note": a.note or "", "state": "open",
            # For close: whose lane this is, and which holder is its own. `opening` is this open's own word, made new each
            # time, given to the holder and published by it; `opened_on` says which computer and login ran the open.
            "opening": os.urandom(8).hex(), "opened_on": dict(zip(("key", "kind", "host"), machine_key())),
            "held": False, "why_not_held": None, "holder_pid": None, "model": None, "every": a.every, "files_at_open": counted,
            "count_seconds": round(time.perf_counter() - t, 1), "closed": None}
    proc = None
    if prefix is not None:
        info["why_not_held"] = "count only. Put the lane outside the root for a held index."
    else:
        lacking, model = missing(a.model)
        info["model"] = model
        if lacking:
            info["why_not_held"] = "missing: " + "; ".join(lacking) + ". The count and the closing page work without the holder."
        else:
            try:
                log = open(lane / "index.log", "w", encoding="utf-8")
            except OSError as exc:
                return say({"error": f"index.log could not be written: {exc}"}, EXIT_FAILED)
            with log:
                b = subprocess.run([sys.executable, "-B", str(HERE / "index.py"), "build", str(root), str(lane / "index"), "--model", model],
                                   stdout=log, stderr=subprocess.STDOUT, env=child_env(), stdin=subprocess.DEVNULL)
            if b.returncode != 0:
                info["why_not_held"] = f"index.py build failed with code {b.returncode}; see index.log in the lane"
            else:
                def named(keeper):
                    with contextlib.suppress(OSError):        # the write after the wait reports a lane that cannot be written
                        write_lane(lane, {**info, "state": "opening", "holder_pid": keeper.pid})
                try:
                    proc, why = start_holder(root, lane, model, a.every, a.reserve, a.gpu_idle, named, info["opening"])
                except Exception:                     # start_holder has stopped the holder
                    put_back(lane, old)
                    raise
                except BaseException:                 # Ctrl-C: the record goes only when the holder is known to be gone
                    with contextlib.suppress(OSError, ValueError):
                        pid = (read_lane(lane) or {}).get("holder_pid")
                        if not pid or wait_for_keeper(pid, Path(lane) / "LANE.json", 0) is True:
                            put_back(lane, old)
                    raise
                info["held"], info["holder_pid"], info["why_not_held"] = proc is not None, proc and proc.pid, why
    try:
        write_lane(lane, info)
    except BaseException as exc:                      # no LANE.json names this holder, so nothing else would stop it
        left = stop_tree(proc) if proc else []
        if proc:
            drop_dead_note(lane, left == [], info["opening"])
        put_back(lane, old)
        if not isinstance(exc, OSError):
            raise
        unsure = f"; the holder is not confirmed stopped, check process {', '.join(map(str, left))}" if left else ""
        return say({"error": f"LANE.json could not be written: {exc}{unsure}{note_left(lane) if proc else ''}"}, EXIT_FAILED)
    return say(info | ({"size_note": size_note} if size_note else {}))


# ---- changed ------------------------------------------------------------------------------------------------------

def changes(lane, info, refresh=True):
    """The lists come from lane's own walk. refresh=False skips the holder's refresh: for
    close, which stops the holder anyway, and for changed --no-refresh. {"error": why} when the root cannot be read.
    Only this lane's own holder is asked to refresh, judged as status judges it; another one is asked nothing."""
    refresh = ask_holder(lane, "/refresh", {}, status_notice(lane, info)[0]) if refresh else None
    root = info["root"]
    prefix = lane_prefix(root, lane)
    before = load_snapshot(lane)
    found = walk(root)
    after = {r: v for r, v in found.items() if not in_lane(r, prefix)}
    before = {r: v for r, v in before.items() if not in_lane(r, prefix)}
    added = sorted(r for r in after if r not in before)
    deleted = sorted(r for r in before if r not in after)
    changed = sorted(r for r in after if r in before and after[r] != before[r])
    unread = getattr(found, "unread", ())
    hidden = [r for r in deleted if any(u in ("", r) or r.startswith(u + "/") for u in unread)]
    if hidden:                                        # a folder that cannot be listed hides its files: they are not deleted
        return {"error": f"{len(unread)} folder(s) or entries under the root cannot be read, and {len(hidden)} file(s) counted at "
                         f"open sit there: they may still be there. Root: {root}; nothing was compared"}
    return {"lane": str(Path(lane).resolve()), "root": root, "since": info.get("opened"), "holder_refresh": refresh,
            "counts": {"added": len(added), "changed": len(changed), "deleted": len(deleted)},
            "added": added, "changed": changed, "deleted": deleted}


def need_lane(lane):
    try:
        info = read_lane(lane)
    except ValueError as exc:
        say({"error": str(exc)})
        return None
    if info is None:
        say({"error": f"not a lane: no LANE.json in {lane}"})
    return info


def root_gone(info):
    """Why the lists cannot be made, when the root is not a folder now or cannot be listed: an unplugged drive, a
    rename, a share that is offline, another login's folder. The walk would find nothing, and every file would be
    listed as deleted."""
    try:
        with os.scandir(info["root"]):
            there = True
    except (OSError, ValueError):
        there = False
    return None if there else f"the root is not there or cannot be read: {info['root']}; nothing was compared"


def cmd_changed(a):
    info = need_lane(a.lane)
    if info is None:
        return EXIT_NO_LANE
    gone = root_gone(info)
    if gone:
        return say({"error": gone}, EXIT_FAILED)
    ch = changes(a.lane, info, refresh=not a.no_refresh)
    return say(ch, EXIT_FAILED if "error" in ch else EXIT_OK)


# ---- check and compare --------------------------------------------------------------------------------------------

def unquote(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        s = s[1:-1]
    return s


def squash(s):
    return " ".join(s.split())


def safe_rel(rel):
    """A path the disk check may open: inside the root, no secret name or folder. Same refusals as the holder."""
    if not rel or rel.startswith("/") or ":" in rel:
        return False
    parts = rel.split("/")
    if any(p in ("", ".", "..") for p in parts):
        return False
    sys.path.insert(0, str(HERE))
    import packet                                     # the secret-name rules; standard library only
    return not (packet.secret_path(parts) or packet.looks_secret(parts[-1]))


def disk_lines(root, rel, wanted):
    """({line number: text} of the lines within MARGIN of a wanted one, None), or (None, why not). The text is None for
    a line longer than LINE_MAX. One pass over the file, and none past the last line needed."""
    if not safe_rel(rel):
        return None, "refused: outside the root, or a secret"
    p = Path(root) / rel
    try:
        real, base = p.resolve(), Path(root).resolve()
        if not real.is_relative_to(base):
            return None, "refused: outside the root"
        from packet import looks_secret, secret_path
        inside = real.relative_to(base).parts
        if secret_path(inside) or (inside and looks_secret(inside[-1])):     # a link, or a spelling Windows reads as another name
            return None, "refused: outside the root, or a secret"
        if not real.is_file():                        # a named pipe would block the open for ever; a folder has no lines
            return None, "the file is not on disk"
        need = {n for line in wanted for n in range(line - MARGIN, line + MARGIN + 1)}
        last, got, n = max(need), {}, 1
        # The path checked is the one opened, without waiting: a pipe put there since the check is seen on the handle.
        with open(real, encoding="utf-8", errors="replace", newline="\n",     # lines end at LF only, as in the rest of the tool
                  opener=lambda f, flags: os.open(f, flags | getattr(os, "O_NONBLOCK", 0))) as fh:
            if not stat.S_ISREG(os.fstat(fh.fileno()).st_mode):
                return None, "the file is not on disk"
            while n <= last:
                s = fh.readline(LINE_MAX + 1)             # a longer line comes in pieces, so one not needed is passed over
                if not s:
                    break
                if n in need and n not in got:            # already there: a later piece of a line too long to read
                    got[n] = None if len(s) > LINE_MAX and not s.endswith("\n") else s.rstrip("\r\n")
                if s.endswith("\n"):
                    n += 1
    except PermissionError:                           # another login's folder, or a file another program holds
        return None, "the file cannot be read: permission denied"
    except (FileNotFoundError, NotADirectoryError, IsADirectoryError):
        return None, "the file is not on disk"
    except OSError as exc:                            # there, but not read: a cloud file not fetched, a share that dropped
        if exc.errno in (errno.EINVAL, errno.ENAMETOOLONG):       # no file can have this name: nothing says it is there
            return None, "the path cannot be read"
        return None, f"the file cannot be read: {exc.strerror or type(exc).__name__}"
    except (ValueError, RuntimeError):                # a NUL in the path, or a link that loops (Python 3.12 or older)
        return None, "the path cannot be read"
    return got, None


def confirm_on_disk(root, rel, line, quote, read=None):
    """read: what disk_lines gave for this file, when the caller already has it."""
    lines, why = read or disk_lines(root, rel, [line])
    if lines is None:
        return {"confirmed": False, "on_that_exact_line": False, "note": why}
    got = [(n, lines[n]) for n in range(line - MARGIN, line + MARGIN + 1) if n in lines]
    if any(s is None for _, s in got):
        return {"confirmed": False, "on_that_exact_line": False, "note": "refused: a line is too long to read"}
    q = squash(quote)
    window = squash(" ".join(s for _, s in got))
    from packet import has_quote
    return {"confirmed": has_quote(q, window), "on_that_exact_line": any(n == line and has_quote(q, squash(s)) for n, s in got),
            "note": "read from disk"}


def is_comment(raw):
    """A line starting with # is a comment, unless it is a row for a file named so: no space after the #, then a tab
    and a line number."""
    parts = raw.split("\t", 2)
    return raw.startswith("#") and not (len(parts) == 3 and not raw[1:2].isspace() and parts[1].strip().isdecimal())


def plain_rel(text):
    """A finding's path with forward slashes and without the "." and empty parts a model reply adds (./a, a//b, a/).
    ".." and a leading slash stay, to be refused."""
    rel = text.strip().replace("\\", "/")
    kept = "/".join(p for p in rel.split("/") if p not in ("", "."))
    return rel if rel.startswith("/") or not kept else kept


def tsv_lines(path):
    """The numbered lines of a findings or check file. Split at LF only: a form feed can sit in a quote, and so can a
    lone CR, which read_text would turn into LF. The CR of a CRLF ending is dropped."""
    for n, raw in enumerate(Path(path).read_bytes().decode("utf-8-sig").split("\n"), 1):
        yield n, raw[:-1] if raw.endswith("\r") else raw


def read_findings(path):
    rows = []
    for n, raw in tsv_lines(path):
        if not raw.strip() or is_comment(raw):
            continue
        parts = raw.split("\t", 2)
        if len(parts) < 3:
            raise ValueError(f"a finding needs path, line and quoted words, separated by tabs: {raw!r}")
        try:
            line = int(parts[1])
        except ValueError:
            raise ValueError(f"row {n}: line number must be a whole number: {parts[1]!r}") from None
        rel, quote = plain_rel(parts[0]), unquote(parts[2])
        if not rel or line < 1 or not quote.strip():
            raise ValueError(f"row {n} needs a path, positive line number and non-empty quote")
        rows.append((rel, line, quote))
    if not rows:
        raise ValueError("no findings to check")
    return rows


def open_out(a):
    """(path, open file) for check's rows. The default name never takes the file of another check in the same second."""
    if a.out:
        return Path(a.out), open(a.out, "w", encoding="utf-8", newline="\n")
    stem, n = f"check-{time.strftime('%Y%m%d-%H%M%S')}", 1
    while True:
        dest = Path(a.lane) / (f"{stem}.tsv" if n == 1 else f"{stem}-{n}.tsv")
        try:
            return dest, open(dest, "x", encoding="utf-8", newline="\n")
        except FileExistsError:
            n += 1


def cmd_check(a):
    info = need_lane(a.lane)
    if info is None:
        return EXIT_NO_LANE
    try:
        findings = read_findings(a.findings)
    except (OSError, ValueError) as exc:
        return say({"error": str(exc)}, EXIT_USAGE)
    answers = [None] * len(findings)
    # Judged once, as status judges it: a holder over another tree, or another open, could confirm words that are not
    # in this one. Every batch and its status fallback go to the holder judged here, whatever LIVE.json says later.
    at = status_notice(a.lane, info)[0]
    if at:
        # The outer redirect is the one that puts stdout back: those inside ask_holder overlap between threads.
        with contextlib.redirect_stdout(io.StringIO()), ThreadPoolExecutor(ASK_AT_ONCE) as pool:
            for i in range(0, len(findings), ASK_AT_ONCE):
                # No answer can be a refusal of one path. A holder that does not give its status either is not
                # answering at all: the rest go straight to the disk, not each through its own timeout.
                if None in answers[max(0, i - ASK_AT_ONCE):i] and ask_holder(a.lane, "/status", {}, at) is None:
                    break
                answers[i:i + ASK_AT_ONCE] = list(pool.map(
                    lambda f: ask_holder(a.lane, "/confirm", {"path": f[0], "line": f[1], "quote": f[2]}, at),
                    findings[i:i + ASK_AT_ONCE]))
    wanted, read = {}, {}
    for rel, line, _ in findings:
        wanted.setdefault(rel, []).append(line)
    results = []
    for (rel, line, quote), out in zip(findings, answers):
        how = "holder"
        if out is None or (not out.get("confirmed") and out.get("found") is False):
            if rel not in read:
                read[rel] = disk_lines(info["root"], rel, wanted[rel])            # each file once, however many findings
            out, how = confirm_on_disk(info["root"], rel, line, quote, read[rel]), "disk"    # no holder, or a file it does not hold
        results.append({"path": rel, "line": line, "verdict": "CONFIRMED" if out.get("confirmed") else "NOT CONFIRMED",
                        "on_that_exact_line": bool(out.get("on_that_exact_line")), "quote": quote, "how": how, "note": out.get("note", "")})
    try:
        dest, fh = open_out(a)
        with fh:
            fh.write("# lane check: path, line, verdict, on that exact line, quoted words, how checked\n")
            for r in results:
                fh.write("\t".join([r["path"], str(r["line"]), r["verdict"], "yes" if r["on_that_exact_line"] else "no",
                                    squash(r["quote"]), r["how"]]) + "\n")
    except OSError as exc:
        return say({"error": f"the output file could not be written: {exc}", "results": results}, EXIT_FAILED)
    ok = sum(r["verdict"] == "CONFIRMED" for r in results)
    return say({"out": str(dest), "findings": len(results), "confirmed": ok, "not_confirmed": len(results) - ok, "results": results},
               EXIT_OK if ok == len(results) else EXIT_NOT_CONFIRMED)


def read_rows(path):
    """Keep all quotes at each location. Order and the choice of disk or holder are immaterial."""
    rows = {}
    for n, raw in tsv_lines(path):
        if not raw.strip() or is_comment(raw):
            continue
        p = raw.split("\t")
        if len(p) < 3:
            raise ValueError(f"{path}: a row needs at least path, line and a third column: {raw!r}")
        try:
            key = (plain_rel(p[0]), int(p[1]))
        except ValueError:
            raise ValueError(f"{path}: row {n}: line number must be a whole number: {p[1]!r} in {raw!r}") from None
        if p[2] in ("CONFIRMED", "NOT CONFIRMED") and len(p) >= 5:
            quote = squash(p[4])
            value = ("check", p[2], p[3], quote)
        else:
            quote = squash(unquote("\t".join(p[2:])))
            value = ("quote", quote)
        if not key[0] or key[1] < 1 or not quote:
            raise ValueError(f"{path}: expected a path, positive line number and non-empty quote: {raw!r}")
        rows.setdefault(key, []).append(value)
    if not rows:
        raise ValueError("no rows to compare")
    return {key: sorted(values) for key, values in rows.items()}


def cmd_compare(a):
    try:
        ra, rb = read_rows(a.file_a), read_rows(a.file_b)
    except (OSError, ValueError) as exc:
        return say({"error": str(exc)}, EXIT_USAGE)
    agree = [{"path": k[0], "line": k[1], "both": ra[k]} for k in sorted(ra) if k in rb and ra[k] == rb[k]]
    differ = [{"path": k[0], "line": k[1], "a": ra[k], "b": rb[k]} for k in sorted(ra) if k in rb and ra[k] != rb[k]]
    only_a = [{"path": k[0], "line": k[1], "a": ra[k]} for k in sorted(ra) if k not in rb]
    only_b = [{"path": k[0], "line": k[1], "b": rb[k]} for k in sorted(rb) if k not in ra]
    same = not (differ or only_a or only_b)
    return say({"agree_all": same, "counts": {"agree": len(agree), "differ": len(differ), "only_a": len(only_a), "only_b": len(only_b)},
                "differ": differ, "only_a": only_a, "only_b": only_b, "agree": agree}, EXIT_OK if same else EXIT_DIFFER)


# ---- close and status ---------------------------------------------------------------------------------------------

def verdicts(root, paths):
    out = []
    for rel in paths:
        if rel.rsplit("/", 1)[-1].upper() != "VERIFY-REPORT.MD":
            continue
        try:
            with open(Path(root) / rel, "rb") as raw:
                mark = raw.read(2)                    # Windows PowerShell 5.1 writes UTF-16, or UTF-8 with a mark
                raw.seek(0)
                encoding = "utf-16" if mark in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
                fh = io.TextIOWrapper(raw, encoding=encoding, errors="replace")
                # A line is taken LINE_MAX characters at a time: a huge report with no line end is not held whole.
                first = next((s.strip() for s in iter(lambda: fh.readline(LINE_MAX), "") if s.strip()), "(empty)")
        except OSError:
            first = "(could not be read)"
        out.append((rel, first))
    return out


def page_list(title, items):
    lines = [f"## {title} ({len(items)})", ""]
    lines += [f"- {r}" for r in items[:PAGE_LIST]] or ["- none"]
    if len(items) > PAGE_LIST:
        lines.append(f"- ... and {len(items) - PAGE_LIST} more (`lane.py changed` lists them all)")
    return lines + [""]


def wait_for_keeper(pid, seen=None, wait=5000):
    """Windows may still have holder.log open after the child has removed LIVE.json. True when the process has gone,
    False when it is still there after `wait` ms, None when Windows does not let this login look.
    seen: a file written while the holder ran. A process younger than that only has the holder's old id."""
    if type(pid) is not int or pid <= 0:
        return True
    if os.name != "nt":                               # no handle to wait on: look until it has gone or `wait` ms have passed
        end = time.monotonic() + wait / 1000
        while True:
            try:
                os.waitpid(pid, os.WNOHANG)           # collect it when open ran in this same process
            except OSError:                           # not a child of this process, as is usual
                pass
            try:
                os.kill(pid, 0)                       # signal 0 sends nothing, it only asks
            except ProcessLookupError:
                return True
            except OSError:                           # another login's process: the id is in use
                pass
            if (proc_stat(pid) or ("",))[0] == "Z":   # ended, and only waits to be collected
                return True
            if time.monotonic() >= end:
                return started_after(pid, seen)       # True when a later process only has the holder's old id
            time.sleep(0.05)
    import ctypes
    k, _ = windows_kernel()
    # SYNCHRONIZE, with QUERY_LIMITED_INFORMATION where that is given. Never terminate another process.
    handle = k.OpenProcess(0x00101000, False, pid) or k.OpenProcess(0x00100000, False, pid)
    if not handle:
        return True if ctypes.get_last_error() == 87 else None  # ERROR_INVALID_PARAMETER when the PID has gone
    try:
        started = started_at(k, handle) if seen else None
        try:
            if started and started > file_time(Path(seen).stat().st_mtime_ns + 2_000_000_000):    # FAT keeps even seconds
                return True
        except OSError:
            pass
        return k.WaitForSingleObject(handle, wait) == 0
    finally:
        k.CloseHandle(handle)


def started_after(pid, seen):
    """Linux and macOS: True when process `pid` started after the file `seen` was last written, so it only has the
    holder's old id. False when that cannot be told. `ps -o etime=` gives the age as [[dd-]hh:]mm:ss."""
    if not seen:
        return False
    try:
        r = subprocess.run(["ps", "-o", "etime=", "-p", str(pid)], capture_output=True, text=True, env=child_env(),
                           stdin=subprocess.DEVNULL, timeout=10)
        days, _, clock = r.stdout.strip().rpartition("-")
        age = 0
        for part in clock.split(":"):
            age = age * 60 + int(part)
        age += int(days or 0) * 86400
        return time.time() - age - 1 > os.stat(seen).st_mtime + 2     # a second for ps's grain; FAT keeps even seconds
    except (OSError, ValueError, subprocess.SubprocessError):
        return False


def has_ended(pid, seen):
    """True only when this process is known to be gone. Nothing is waited for."""
    if type(pid) is not int or pid <= 0:
        return False
    if os.name == "nt":
        return wait_for_keeper(pid, seen, 0) is True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except OSError:
        pass
    return started_after(pid, seen)                   # the id is in use: by the holder, or by a process born later


class Keeper:
    """The keeper an open that was cut short left behind, known by its process id alone, in the shape stop_tree takes."""

    def __init__(self, pid):
        self.pid = pid

    def poll(self):
        if os.name != "nt":                           # collect it when open ran in this same process
            with contextlib.suppress(OSError):
                os.waitpid(self.pid, os.WNOHANG)

    def kill(self):
        """Nothing: stop_tree asks this only when Windows does not say when the process started."""


def stop_abandoned(lane, pid, written, at=False, opening=None):
    """Stop the holder of an open that was cut short: by /stop when it is live, else by ending keep and all it started.
    Returns the process ids not confirmed gone. written: LANE.json, which tells the keeper from a later process.
    at: as ask_holder takes it, the holder whose notice the caller judged to be this lane's own. opening: that open's
    word, so a notice another holder writes in the meantime is not taken for the one being cleaned up after."""
    note = live_note(lane)
    if note.is_file() and ask_holder(lane, "/stop", {}, at) is not None:
        end = time.monotonic() + STOP_WAIT
        while note.is_file() and time.monotonic() < end:
            time.sleep(0.05)
        wait_for_keeper(pid, written)
    left = group_left(pid) if wait_for_keeper(pid, written, 0) is True else stop_tree(Keeper(pid))
    drop_dead_note(lane, left == [], opening)
    return left


def cmd_close(a):
    info = need_lane(a.lane)
    if info is None:
        return EXIT_NO_LANE
    if info.get("state") not in ("open", "opening") or not_here(info):
        return close_lane(a, info)                    # refused there, as before, with nothing locked, stopped or written
    with contextlib.ExitStack() as stack:             # the lock is kept to the end: no other close and no new open meanwhile
        try:
            mine = stack.enter_context(opening(a.lane))
        except OSError as exc:
            return say({"error": f"the lane could not be opened for writing: {exc}; it may belong to another login",
                        "lane": str(a.lane)}, EXIT_FAILED)
        if mine is None:
            return say({"error": NO_LANE_LOCK, "lane": str(a.lane)}, EXIT_FAILED)
        if not mine:
            return say({"error": "another open or close of this lane is still running", "lane": str(a.lane)}, EXIT_STATE)
        now = need_lane(a.lane)                       # read again: another close or open may have ended just before the lock
        if now is None:
            return EXIT_NO_LANE
        if now.get("opening") != info.get("opening") or now.get("opened") != info.get("opened"):
            if now.get("state") not in ("open", "opening"):  # an open cut short put the earlier record back
                return say({"error": f"this lane is not open (state {now.get('state')}, closed {now.get('closed')})",
                            "lane": str(a.lane)}, EXIT_STATE)
            return say({"error": "this lane was closed and opened again after this close began. The new open is left as it "
                                 "is. Run status, and close it only if it is yours", "lane": str(a.lane)}, EXIT_STATE)
        return close_lane(a, now)


def close_lane(a, info):
    abandoned = info.get("state") == "opening"        # cmd_close has the lock, so the open that wrote it is gone
    if info.get("state") != "open" and not abandoned:
        return say({"error": f"this lane is not open (state {info.get('state')}, closed {info.get('closed')})"}, EXIT_STATE)
    away = not_here(info)                             # before the walk, the page and /stop: another computer's lane is left whole
    if away:
        return say({"error": away, "lane": str(a.lane)}, EXIT_STATE)
    told = bool(getattr(a, "holder_ended", False))    # the user's own word that the holder has ended: taken, and said to be theirs
    if told and live_note(a.lane).is_file():          # that word is for a lane with no notice left. With one there, nothing is done
        return say({"error": "--holder-ended is your word that the holder has ended and left no notice, but LIVE.json is there. "
                             "Close without --holder-ended. Nothing was stopped or written here", "lane": str(a.lane)}, EXIT_STATE)
    if abandoned:
        info["held"] = live_note(a.lane).is_file()    # the holder may have become live after its open was cut short
    judged = None                                     # the notice's own bytes: only this notice may be cleared later, and no other
    try:                                              # before the walk and the page: a close refused for an unreadable note or a foreign holder writes nothing
        live = read_live(a.lane) if info.get("held") else None
        if live is not None:
            with contextlib.suppress(OSError):
                judged = live_note(a.lane).read_bytes()
    except ValueError as exc:
        return say({"error": f"{exc}; lane remains open"}, EXIT_FAILED)
    if live is not None and (not isinstance(live.get("root"), str) or not live["root"]
                             or (Path(live["root"]).resolve() != Path(info["root"]).resolve()
                                 and not same_folder(live["root"], info["root"]))):   # as open: one folder, typed two ways
        return say({"error": "foreign holder: check the lane before closing"}, EXIT_STATE)
    doubt = whose(info, live) if live is not None else ""     # before the walk, the page and /stop: nothing is sent to a holder
    if doubt is LEGACY:                                        # that is not shown to be this lane's own
        return say({"error": f"{LEGACY}. On the computer and login that opened it, stop the holder yourself (bridge.py "
                             f"{Path(a.lane) / 'index'} stop) and check that its process has ended and that {live_note(a.lane)} "
                             "is gone. If the holder had already ended and left that file, remove it yourself. Then close again "
                             "with --holder-ended. Nothing was stopped or written here", "lane": str(a.lane)}, EXIT_STATE)
    if doubt:
        return say({"error": f"foreign holder: {doubt}. Check the lane before closing"}, EXIT_STATE)
    pid = info.get("holder_pid")
    if abandoned and not is_own(info) and (pid or live is not None):
        return say({"error": "this lane's open was cut short and the lane is not shown to be this login's own on this computer, so "
                             f"its holder (process {pid}) is neither stopped nor taken to have ended. Check it yourself, on the "
                             "computer that opened the lane; the lane is not closed", "lane": str(a.lane)}, EXIT_STATE)
    if (info.get("held") and live is None and not abandoned and not told
            and not (is_own(info) and type(pid) is int and pid > 0)):
        # No notice is left, and nothing here can show that the holder has ended: the lane is not this login's own by the
        # system's ids, or it names no process. A lane closed on a guess could not be closed again once the truth is known.
        return say({"error": "this held lane has no notice left, and close cannot show that its holder has ended: "
                             + ("the lane names no holder process" if is_own(info) else LEGACY if not recorded(info) else
                                "this computer gives no machine id or login id to know its own lanes by")
                             + f". On the computer that opened it, check that the holder (process {pid}) has ended, then close "
                             "again with --holder-ended. Nothing was written here; the lane remains open", "lane": str(a.lane)}, EXIT_STATE)
    gone = root_gone(info)
    ch = {"error": gone} if gone else changes(a.lane, info, refresh=False)
    lost = ch.get("error")                            # close still stops the holder; the page says so and lists nothing as deleted
    if lost:
        ch = {"counts": None, "added": [], "changed": [], "deleted": []}
    closed = now()
    found = verdicts(info["root"], ch["added"] + ch["changed"])
    page = [f"# Lane closed: {info.get('note') or '(no note)'}", "",
            f"- Root: {info['root']}", f"- Opened: {info.get('opened')}", f"- Closed: {closed}",
            f"- Held by the holder: {'yes' if info.get('held') else 'no, by the count alone'}",
            f"- Not compared: {lost}" if lost else
            f"- Added {ch['counts']['added']}, changed {ch['counts']['changed']}, deleted {ch['counts']['deleted']}", "",
            "## Checkers' verdicts (first line of each VERIFY-REPORT.md added or changed)", ""]
    page += [f"- {rel}: {first if len(first) <= FIRST_LINE else first[:FIRST_LINE] + ' ...'}" for rel, first in found[:PAGE_LIST]] or ["- none found", ""]
    if len(found) > PAGE_LIST:
        page.append(f"- ... and {len(found) - PAGE_LIST} more (the output of this close lists them all)")
    if found:
        page.append("")
    if not lost:
        page += page_list("Added", ch["added"]) + page_list("Changed", ch["changed"]) + page_list("Deleted", ch["deleted"])
    dest = Path(a.page) if a.page else Path(a.lane) / "CLOSE.md"
    if dest.is_dir():                                 # found now, not after the holder has stopped
        return say({"error": f"the closing page could not be written: {dest} is a folder; lane remains open"}, EXIT_FAILED)
    refused = page_refusal(dest, info["root"], a.lane)    # also before the holder is asked: a refused page stops nothing
    if refused:
        return say({"error": f"the closing page could not be written: {refused}; lane remains open"}, EXIT_FAILED)
    was = page_mark(dest)                             # nothing, or the earlier page this close may replace: looked at again later
    draft = None                                      # beside the page, and put in its place only once the holder has stopped
    try:
        try:
            for _ in range(DRAFT_TRIES):              # made new, never opened over a file that is there: its name alone proves nothing
                made = dest.with_name(f"{dest.name}.{os.getpid()}.{os.urandom(4).hex()}.tmp")
                try:
                    # A file name can hold what UTF-8 cannot, an unpaired surrogate: written as \udc80, not refused.
                    with open(made, "x", encoding="utf-8", errors="backslashreplace", newline="\n") as fh:
                        draft = made                  # ours from here on, so ours to remove
                        fh.write("\n".join(page))
                    break
                except FileExistsError:
                    continue
            else:
                raise OSError(errno.EEXIST, "no free name for the draft beside the page", str(dest))
        except OSError as exc:
            return say({"error": f"the closing page could not be written: {exc}; lane remains open"}, EXIT_FAILED)
        stopped, code, note, keeper = None, EXIT_OK, live_note(a.lane), info.get("holder_pid")
        written = Path(a.lane) / "LANE.json"              # open wrote it while the holder ran
        silent = False                                    # True when /stop got no answer: the holder may be gone
        ran_out, absent = None, False                     # the wait that ran out (which, seconds, limit); no notice at the start
        at = endpoint(live) if live is not None else None      # the holder that was judged, and no other: LIVE.json is not read again
        if abandoned and told:                            # on the user's word nothing is asked of a holder and no process is ended
            stopped = None
        elif abandoned:
            left = stop_abandoned(a.lane, keeper, written, at, info.get("opening"))
            if left or note.is_file():
                which = f", check process {', '.join(map(str, left))}" if left else ""
                stale = f". If no holder is running, remove {note} and close again" if note.is_file() else ""
                return say({"error": f"the holder is not confirmed stopped{which}; the lane is not closed{stale}"}, EXIT_FAILED)
            stopped = True
        elif info.get("held") and note.is_file():
            silent = ask_holder(a.lane, "/stop", {}, at) is None
            if (silent and live and has_ended(live.get("pid"), note) and has_ended(keeper, written)
                    and note.is_file()):                  # looked at again: a holder that removed it on its way out did stop
                kept = may_clear(info, live, judged)      # is it shown to be this lane's own holder, on this computer?
                try:                                  # its own notice only, and by its bytes: another holder may have started since
                    kept = kept or clear_note(note, judged)
                except OSError as exc:
                    return say({"error": f"the holder has already ended but {note} could not be removed: {exc}; lane remains open. "
                                         "Remove it and close again"}, EXIT_FAILED)
                if kept:                              # not waited for: the processes are gone, and what is left is a question of whose
                    return say({"error": f"the holder has already ended but its notice was kept: {kept}; lane remains open. "
                                         f"If no holder is running, remove {note} and close again"}, EXIT_FAILED)
            begun = time.monotonic()                      # each wait is timed by itself: /stop's own answer is in neither
            while note.is_file() and time.monotonic() < begun + STOP_WAIT:
                time.sleep(0.05)
            spent = time.monotonic() - begun
            known = type(keeper) is int and keeper > 0        # a lane that names no keeper shows nothing about one
            if note.is_file():
                stopped, ran_out = False, ("notice", spent, STOP_WAIT)
            elif known:
                begun = time.monotonic()
                stopped = wait_for_keeper(keeper, written, int(KEEPER_WAIT * 1000))
                ran_out = ("keeper", time.monotonic() - begun, KEEPER_WAIT)
            else:
                stopped = None
            if stopped is False:
                code = EXIT_FAILED
            elif stopped is None:                         # the notice went, but its keeper cannot be seen or is not named
                return say({"error": f"the holder took its notice away, but its keeper (process {keeper}) cannot be seen from "
                                     "here, so it is not taken to have ended; lane remains open. Check that it has ended, then "
                                     "close again with --holder-ended", "holder_stopped": None}, EXIT_FAILED)
        elif info.get("held"):                            # no notice, but an earlier close may have left the process ending
            proven = is_own(info) and type(keeper) is int and keeper > 0
            begun, absent = time.monotonic(), True        # this close saw no notice go: there was none when it began
            stopped = wait_for_keeper(keeper, written, int(KEEPER_WAIT * 1000)) if proven else None      # elsewhere a process id says nothing
            ran_out = ("keeper", time.monotonic() - begun, KEEPER_WAIT)
            if stopped is False:
                code = EXIT_FAILED
            elif stopped is None and not told:            # it cannot be seen: not taken to have ended, and the lane stays open
                return say({"error": f"the holder (process {keeper}) cannot be seen from here, so it is not taken to have ended; "
                                     "lane remains open. Check that it has ended, then close again with --holder-ended"}, EXIT_FAILED)
        left = group_left(keeper) if stopped and not abandoned else []     # stop_abandoned has looked already
        if left:
            return say({"error": f"the holder is not confirmed stopped, check process {', '.join(map(str, left))}; "
                                 "the lane is not closed", "holder_stopped": False}, EXIT_FAILED)
        if code:                                          # one of the two waits ran out: say which, and for how long it waited
            which, spent, limit = ran_out
            error = "holder has not stopped yet; lane remains open. "
            if which == "notice":
                error += (f"Its notice, {note}, was still there after {spent:.1f} s (close waits {limit:g} s for the "
                          "notice to go)")
            else:
                error += (("No notice was there when this close began" if absent else "Its notice went")
                          + f", but its keeper (process {keeper}) was still running after {spent:.1f} s (close waits "
                          f"{limit:g} s for the keeper to end)")
            error += ". Run status on this lane, and close it again only once the holder has gone"
            if silent and note.is_file():                 # a holder that died can leave LIVE.json, and its id to another process
                error += f". The holder did not answer /stop and {note} may be stale: if no holder is running, remove it and close again"
            return say({"error": error, "state": info.get("state"), "wait": which, "waited_seconds": round(spent, 3),
                        "wait_limit_seconds": limit}, code)
        with contextlib.ExitStack() as final:             # a last look for a holder's notice, and the close made final, as one step
            if info.get("held"):
                sys.path.insert(0, str(HERE))
                import bridge                             # standard library only, like this file
                alone = final.enter_context(bridge.live_lock(note.parent))    # no holder publishes while this is decided
                if note.is_file():                        # one wrote its notice while this lane's holder was waited for: it is left whole
                    return say({"error": f"a holder's notice, {note}, appeared while the lane was being closed; lane remains open. "
                                         "Find out whose holder it is before you close again", "holder_stopped": stopped}, EXIT_FAILED)
                if alone is False:
                    return say({"error": "another process keeps the lock on LIVE.json, so the close was not made final; lane "
                                         "remains open. Close again", "holder_stopped": stopped}, EXIT_FAILED)
            late = page_refusal(dest, info["root"], a.lane)   # the holder took time to stop: is the place still what was allowed?
            if not late and page_mark(dest) != was:
                late = f"{dest} was written by something else while the holder was stopping"
            if late:                                      # whatever came is left as it is; the holder has stopped, the lane has not closed
                return say({"error": f"the closing page could not be put in place: {late}; lane remains open. "
                                     "Close again, with another --page if the file is still there",
                            "page": str(dest), "holder_stopped": stopped}, EXIT_FAILED)
            try:
                place_page(draft, dest, over=was is not None)
            except OSError as exc:                        # the holder has stopped; an earlier page, or a file that came, is as it was
                return say({"error": f"the closing page could not be put in place: {exc}; lane remains open. Close again",
                            "page": str(dest), "holder_stopped": stopped}, EXIT_FAILED)
            info.update(state="closed", closed=closed, page=str(dest), holder_stopped=stopped)
            try:
                write_lane(a.lane, info)
            except OSError as exc:                            # the page is written and the holder stopped; only the state is not
                return say({"error": f"the closed state could not be recorded: LANE.json could not be written: {exc}; lane remains "
                                     "open. Close again", "page": str(dest), "holder_stopped": stopped}, EXIT_FAILED)
            done = {"state": "closed", "page": str(dest), "closed": closed, "counts": ch["counts"],
                    "verdicts": [{"path": r, "first_line": f} for r, f in found], "holder_stopped": stopped}
            if lost:                                          # closed, but the step that compares failed: not a clean close
                return say({"error": f"{lost}. The lane is closed all the same. Do not close it again", **done}, EXIT_FAILED)
            return say(done)
    finally:                                          # a close that was refused or cut short leaves no draft of its own
        if draft is not None:
            with contextlib.suppress(OSError):
                draft.unlink()


OWN_HOLDER = "this lane's holder"


def whose_notice(live, info):
    """(own, what status says of it) for the notice LIVE, a dict, and a lane INFO with its root and its open's word. The
    holder is this lane's own when the notice names this lane's root (the same path resolved, or the same folder) and
    carries the word of this lane's open. A lane of an earlier version names no open, so its holder is judged by root."""
    held, root = live.get("root"), info.get("root")
    if not isinstance(held, str) or not held:
        return False, "the notice names no root, so it is not shown to be this lane's holder. It was asked nothing"
    word = info.get("opening")
    recorded = isinstance(word, str) and bool(word)
    if recorded and live.get("opening") != word:     # judged first: another open's notice names no path that is looked up
        return False, "the notice is from a holder that this lane's open did not start. It was asked nothing"
    if not same_root(held, root):
        return False, f"the notice is from a holder of another root ({held}). It was asked nothing"
    if not recorded:
        return True, f"{OWN_HOLDER}, judged by its root alone: this lane was opened by an earlier version"
    return True, OWN_HOLDER


def same_root(held, root):
    """True when two roots name one folder. The same text, as this system compares names, settles it without asking the
    disk; otherwise each resolved, then the same folder. A root that cannot be resolved is still compared as a folder."""
    try:
        if os.path.normcase(os.path.normpath(held)) == os.path.normcase(os.path.normpath(root)):
            return True
    except (TypeError, ValueError):                   # a root that is not text, or holds a NUL
        return False
    with contextlib.suppress(OSError, ValueError, RuntimeError):
        if Path(held).resolve() == Path(root).resolve():
            return True
    return same_folder(held, root)


def status_notice(lane, info):
    """(port, token) of the holder status may ask, or None; and what status says of the notice. LIVE.json is read once,
    here, and judged by whose_notice."""
    try:
        live = read_live(lane)
    except ValueError:
        return None, "the holder notice cannot be read"
    if live is None:
        return None, "no holder notice found"
    own, said = whose_notice(live, info)
    return (endpoint(live) if own else None), said


def cmd_status(a):
    info = need_lane(a.lane)
    if info is None:
        return EXIT_NO_LANE
    at, notice = status_notice(a.lane, info)
    holder = ask_holder(a.lane, "/status", {}, at)    # at=None sends nothing; otherwise only the holder judged here
    return say({"state": info.get("state"), "held": info.get("held"), "live": holder is not None, "notice": notice,
                "since": info.get("closed") if info.get("state") == "closed" else info.get("opened"), "opened": info.get("opened"),
                "closed": info.get("closed"), "note": info.get("note"), "root": info.get("root"), "why_not_held": info.get("why_not_held"),
                "holder": holder})


def main(argv=None):
    ap = argparse.ArgumentParser(prog="lane.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("open", help="count ROOT, start the holder, write LANE.json")
    o.add_argument("root")
    o.add_argument("lane")
    o.add_argument("--model", help="the model folder for the holder (default: the one meaning_packet.py uses)")
    o.add_argument("--every", type=int, default=60, help="seconds between the holder's own refreshes")
    o.add_argument("--reserve", action="store_true", help="request Windows holder reservations until close")
    o.add_argument("--gpu-idle", type=int, default=30, help="release the embedding device when idle this long, 0 to retain it")
    o.add_argument("--note", default="", help="what the run is, for the closing page")
    c = sub.add_parser("changed", help="files added, changed and deleted since open")
    c.add_argument("lane")
    c.add_argument("--no-refresh", action="store_true",
                   help="do not ask the holder to re-read the changed files first: faster, and the lists are the same, "
                        "but a search straight after can miss recent edits")
    k = sub.add_parser("check", help="confirm each finding: path, line, quoted words, separated by tabs")
    k.add_argument("lane")
    k.add_argument("findings")
    k.add_argument("--out")
    m = sub.add_parser("compare", help="two check outputs or two findings files")
    m.add_argument("file_a")
    m.add_argument("file_b")
    s = sub.add_parser("close", help="write the closing page, stop the holder, set the state closed")
    s.add_argument("lane")
    s.add_argument("--holder-ended", action="store_true",
                   help="your own word that this lane's holder has ended, for a held lane with no notice left whose holder close "
                        "cannot check (a lane of an earlier version, or a process it cannot see). Check first: nothing is stopped")
    s.add_argument("--page", help="where the closing page goes (default LANE/CLOSE.md): outside ROOT, and a new name or the "
                                  "page of an earlier close of this project")
    t = sub.add_parser("status", help="opening, open or closed, held or not, since when")
    t.add_argument("lane")
    a = ap.parse_args(argv)
    return {"open": cmd_open, "changed": cmd_changed, "check": cmd_check, "compare": cmd_compare,
            "close": cmd_close, "status": cmd_status}[a.cmd](a)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
