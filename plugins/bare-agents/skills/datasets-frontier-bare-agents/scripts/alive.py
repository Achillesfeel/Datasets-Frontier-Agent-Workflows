#!/usr/bin/env python3
"""Say whether a long job is still running, and wait for it to end, by asking the operating system about its process.

  alive.py PID [--output FILE] [--wait [--every SECONDS]]

It prints the answer on one line, and a script can trust the exit code:
  0  running (verified)   the system was asked now and the process is live. With --wait: it was live, and has ended
  1  not found            no such process, or it has ended
  2  cannot decide        PID is not a whole number above 0, or the system would not let it be looked at, or the
                          job named with --output has no line to show. Bad arguments also give 2
A log line, a lock file or a pid file is not proof that a job is running. Only the process is asked.

--wait returns when the process has ended. Start it as a background task when the job starts, so the end is noticed.
A pid that is not there at the start gives 1.

--output names the file the job writes to. Its last line that is not blank is printed under the answer, with values
that look like secrets hidden. The line can lower the answer and never raise it: a live process with no line to read
is "cannot decide", and a line never turns an ended process into a running one.

It only looks. On Windows the process is opened for a query and a zero-length wait. Elsewhere signal 0 is sent, which
delivers nothing. The system can give a pid to a new process after the old one ends, so this proves that a process
with the number is live, not that it is the job you started.
"""
from __future__ import annotations

import argparse
import math
import os
import re
import sys
import time

RUNNING, GONE = "running", "gone"  # probe() gives one of these, or the reason it cannot decide
TAIL = 65536  # bytes read from the end of --output; a last line that starts before them is not shown
SHOWN = 200   # characters of the last line printed
NOISE = re.compile(  # escape sequences, window titles, control and text-direction marks, a stray byte-order mark
    r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[ -/]*[0-~]|[\x00-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069\ufeff]")

HIDDEN = "<hidden>"
_NAME = r"(?:token|secret|password|passwd|pwd|api[_-]?key|access[_-]?key|private[_-]?key|credentials?)"
# A value: quoted (perhaps with escaped quotes in it, perhaps never closed), quoted inside a JSON string, or one word.
_VALUE = r"""(?:"(?:\\.|[^"\\])*(?:"|\\?$)|'(?:\\.|[^'\\])*(?:'|\\?$)|\\+["'][^"']*["']?|[^\s"',;]+)"""
SECRETS = (  # (pattern, what replaces it)
    (re.compile(r"(?<![A-Za-z0-9])(?:sk-|gh[opsur]_|github_pat_|glpat-|xox[abeoprs]-|hf_|npm_|pypi-|AKIA|ASIA|AIza|ya29\.|eyJ)"
                r"[\w.-]{12,}"), HIDDEN),
    (re.compile(r"(\b(?:bearer|basic)\s+)[\w.~+/=-]{8,}", re.I), r"\1" + HIDDEN),
    (re.compile(r"(://[^\s/:@]*:)[^\s/@]+(@)"), r"\1" + HIDDEN + r"\2"),
    # The look-behind keeps a long line of dashes from being tried again at every dash.
    (re.compile(rf"((?<![\w-])-[\w-]*{_NAME}(?:\s+|=)){_VALUE}", re.I), r"\1" + HIDDEN),
    (re.compile(rf"({_NAME}\\*[\"']?\s*[:=]\s*){_VALUE}", re.I), r"\1" + HIDDEN),
)


def mask(line: str) -> str:
    """The line with well-known token shapes and the values of secret-looking names hidden. Not a full scanner."""
    for pattern, instead in SECRETS:
        line = pattern.sub(instead, line)
    return line


def probe_windows(pid: int) -> str:
    # os.kill is never used on Windows: there it ends the process.
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.OpenProcess.argtypes, k32.OpenProcess.restype = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD), wintypes.HANDLE
    k32.WaitForSingleObject.argtypes, k32.WaitForSingleObject.restype = (wintypes.HANDLE, wintypes.DWORD), wintypes.DWORD
    k32.CloseHandle.argtypes, k32.CloseHandle.restype = (wintypes.HANDLE,), wintypes.BOOL
    k32.GetProcessId.argtypes, k32.GetProcessId.restype = (wintypes.HANDLE,), wintypes.DWORD
    handle = k32.OpenProcess(0x00100000 | 0x1000, False, pid)  # SYNCHRONIZE, PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        error = ctypes.get_last_error()
        if error == 87:  # ERROR_INVALID_PARAMETER: no process has this pid
            return GONE
        return "access denied" if error == 5 else f"Windows error {error}"
    try:
        opened = k32.GetProcessId(handle)  # OpenProcess ignores a pid's low 2 bits: N+1..N+3 open process N
        if opened != pid:
            return GONE if opened else f"Windows error {ctypes.get_last_error()}"
        waited = k32.WaitForSingleObject(handle, 0)
    finally:
        k32.CloseHandle(handle)
    if waited == 258:  # WAIT_TIMEOUT: it has not ended
        return RUNNING
    return GONE if waited == 0 else f"the wait gave {waited}"  # 0 is WAIT_OBJECT_0: it has ended


def probe_posix(pid: int) -> str:
    try:
        os.kill(pid, 0)  # signal 0: only the check is done, nothing is delivered
    except ProcessLookupError:
        return GONE
    except PermissionError:
        return "not permitted to signal it"
    except (OSError, OverflowError) as e:
        return str(e)
    try:  # Linux: a process that has ended but was not collected by its parent still has a pid
        with open(f"/proc/{pid}/stat", encoding="utf-8", errors="replace") as fh:
            if fh.read().rpartition(")")[2].split()[:1] == ["Z"]:
                return GONE
    except OSError:
        pass  # no /proc here, or it went away: the signal check above stands
    return RUNNING


def probe(pid: int) -> str:
    """RUNNING, GONE, or the reason the system gave no answer."""
    return probe_windows(pid) if os.name == "nt" else probe_posix(pid)


def decode(data: bytes) -> str:
    """UTF-8 text, or UTF-16 when it looks like it: Windows PowerShell 5.1 writes a > redirect as UTF-16."""
    head = data[:4096]
    encoding = "utf-8-sig"
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        encoding = "utf-16"
    elif len(head) >= 8:
        even, odd, half = head[0::2].count(0), head[1::2].count(0), len(head) // 2
        if odd > 0.6 * half and even < 0.1 * len(head):
            encoding = "utf-16-le"
        elif even > 0.6 * half and odd < 0.1 * len(head):
            encoding = "utf-16-be"
    return data.decode(encoding, "replace")


def last_line(path: str) -> tuple[str, str]:
    """(the last line of path that is not blank, "") or ("", why there is none to show)."""
    if os.path.exists(path) and not os.path.isfile(path):  # opening a named pipe would hang
        return "", "it is not an ordinary file"
    try:
        with open(path, "rb") as fh:
            start = fh.seek(max(0, fh.seek(0, os.SEEK_END) - TAIL))
            tail = fh.read(TAIL)
    except (OSError, ValueError) as e:
        return "", f"it cannot be read: {e}"
    lines = decode(tail).splitlines()
    if start and lines and lines[0].strip():  # its start was not read, so the mask could miss a secret in it
        lines[0] = f"(not shown: it starts {TAIL} or more bytes before the end, so it cannot be masked whole)"
    for line in reversed(lines):
        line = NOISE.sub("", line)
        if line.strip():
            return line.strip(), ""
    return "", "it has no line yet"


def seconds(text: str) -> float:
    value = float(text)
    if not (math.isfinite(value) and 0 <= value <= 86400):
        raise ValueError(text)
    return value


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pid", metavar="PID", help="the process id of the job")
    ap.add_argument("--output", metavar="FILE", help="the file the job writes to: its last line is shown, and a live "
                    "process with no line gives cannot decide")
    ap.add_argument("--wait", action="store_true", help="return only when the process has ended")
    ap.add_argument("--every", type=seconds, default=5.0, metavar="SECONDS", help="with --wait: ask this often, up to 86400 (default 5)")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return e.code
    if hasattr(sys.stdout, "reconfigure"):  # a character outside a Windows code page must not stop the answer
        sys.stdout.reconfigure(errors="backslashreplace")
    text = a.pid.strip()
    if not (text.isascii() and text.isdigit() and len(text) <= 20 and 0 < int(text) < 2 ** 32):
        print(f"pid {a.pid}: cannot decide (a pid is a whole number above 0)")
        return 2
    seen = False
    while True:
        try:
            answer = probe(int(text))
        except Exception as e:  # any failure to ask is "cannot decide", never an answer
            answer = f"{type(e).__name__}: {e}"
        if not (a.wait and answer == RUNNING):
            break
        seen = True
        time.sleep(a.every)
    line, why = last_line(a.output) if a.output is not None else ("", "")
    if seen and answer == GONE:
        code, verdict = 0, "ended (it was running, verified, when the wait began)"
    elif answer == RUNNING and why:
        code, verdict = 2, f"cannot decide (the process is there, but no output line: {why})"
    elif answer == RUNNING:
        code, verdict = 0, "running (verified)"
    elif answer == GONE:
        code, verdict = 1, "not found (no such process, or it has ended)"
    else:
        code, verdict = 2, f"cannot decide ({answer})"
    print(f"pid {text}: {verdict}")
    if line:
        print(f"last output line: {mask(line)[:SHOWN]}")  # masked whole, then cut
    return code


if __name__ == "__main__":
    sys.exit(main())
