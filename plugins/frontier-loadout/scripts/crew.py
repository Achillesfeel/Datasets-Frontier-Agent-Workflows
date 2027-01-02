"""The bare agents, and their eyes on a project. trace, loop, send and doers all stand on this. It is not run by itself.

Crew   loaded bare agents with no tools. One answers, is wiped and takes the next job
Lane   the project a bare agent may look at, held warm by lane.py
"""
import asyncio
import fnmatch
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path

from db import runs_db_path

TIERS = ("haiku", "sonnet", "opus", "fable")
PACKET = 60_000                   # characters each reader gets with --read. More when that keeps it to one wave
SILENT = 180                      # seconds without a word before a bare agent counts as stuck. However long it works, a working one is never quiet for more than a few
KEEP_ENV = {"PATH", "HOME", "USERPROFILE", "SYSTEMROOT", "SYSTEMDRIVE", "APPDATA", "LOCALAPPDATA", "PROGRAMFILES", "PROGRAMDATA", "TEMP", "TMP", "COMSPEC", "PATHEXT", "LANG", "LC_ALL",
            "USER", "USERNAME", "LOGNAME", "SHELL", "TERM", "XDG_CONFIG_HOME", "SSL_CERT_FILE", "NODE_EXTRA_CA_CERTS", "HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY", "CLAUDE_CONFIG_DIR",
            "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN_FILE_DESCRIPTOR", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX"}      # and ANTHROPIC_*
LIMIT = re.compile(r"(?i)usage limit|rate.?limit|too many requests|hit your .{0,20}limit|\b429\b")
SKIP = re.compile(r"(^|/)(\.git|node_modules|__pycache__|\.venv|venv|dist|build)/|\.min\.|package-lock|(^|/)(\.env[^/]*|id_[a-z0-9]+|[^/]*\.(pem|key|pfx|p12))$")
PLACE = re.compile(r"([\w./\\-]+\.\w+):(\d+)")
RECEIPT_ERRORS = (OSError, ValueError, sqlite3.Error)

LANE = """You can go anywhere in the project. To look, answer with only these lines, up to 6 at a time, and wait:
LOOK words for what you are after        the places nearest to it
FIND exact text                          every place it stands
OPEN path/of/file:FIRST-LAST             the real lines, up to 200
You have {turns} rounds of looking. Follow what you find to where it leads. When you know, stop looking and answer.
"""


VERDICT = """{good}, {bad} or CANNOT TELL, alone on its own line, and only one of them
COULD NOT CHECK: none, or what you could not check and your answer rests on. Always give this line too. With anything but none, {good} does not count"""
ONCE_MORE = "\n\nNo clear verdict came back last time. Give these two lines now, and then why:\n" + VERDICT


def verdict(text, good, bad):
    """(good, bad or "", what was written besides). A verdict is a line that starts with one of the words, in capitals, as a word of its own.
    None, two different ones and CANNOT TELL are all "". So is a good one, unless COULD NOT CHECK says none."""
    text, words = (text or "").replace("\r\n", "\n"), rf"({good}|{bad}|CAN(?:NOT|['\u2019]T) TELL)"
    line = re.compile(rf"(?m)^[^\w\n]*{words}(?=[^\S\n]*(?:$|[^\w\s]))(?:[^\S\n]*[,/|][^\S\n]*{words}\b)?[^\w\n]*")
    said = {w for m in line.finditer(text) for w in m.groups() if w}
    unchecked = [x.strip("*_` .") for x in re.findall(r"(?im)^[^\w\n]*could not check\b[^\w\n]*(.*)$", text)]
    rest = re.sub(r"(?im)^[^\w\n]*could not check\b[^\w\n]*none[*_` .]*$", "", line.sub("", text)).strip()
    if said == {bad} or said == {good} and unchecked and all(x.lower() == "none" for x in unchecked):
        return said.pop(), rest
    return "", rest


class Stop(Exception):
    def __init__(self, text, code=4):
        super().__init__(text)
        self.code = code


def quiet(gently=False):
    if os.name == "nt":
        return {"creationflags": subprocess.CREATE_NO_WINDOW | (subprocess.BELOW_NORMAL_PRIORITY_CLASS if gently else 0)}
    return {"preexec_fn": lambda: os.nice(15)} if gently else {}


def off(p):
    """Takes a program off, and what it started. On Windows claude can be a launcher, and the real one would live on."""
    if p.returncode is None:
        subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, **quiet()) if os.name == "nt" else p.kill()


class Crew:
    """Loaded bare agents. One answers, is wiped and takes the next job, so nobody waits for a start twice."""

    def __init__(self, a, out):
        self.a, self.idle, self.all, self.spent, self.stats = a, {t + k: [] for t in TIERS for k in ("", " once")}, [], 0.0, {}
        self.exe = shutil.which("claude") or sys.exit("loop: Claude Code (claude) is not on PATH")
        self.env = {k: v for k, v in os.environ.items() if k.upper() in KEEP_ENV or k.upper().startswith("ANTHROPIC_")} | {"DISABLE_AUTOUPDATER": "1", "BARE_AGENTS_WORKER": "1"}
        self.empty = Path(tempfile.mkdtemp(prefix="empty-", dir=out))
        self.room, self.jobs, self.limit, self.stuck = asyncio.Semaphore(a.at_once), set(), [], []

    async def start(self, kind):
        """kind is a model, or "haiku once" for one that answers once and goes: without the cache it costs half."""
        tier, once = kind.split()[0], " " in kind
        effort = [] if tier in ("opus", "fable") else ["--effort", "low"]
        p = await asyncio.create_subprocess_exec(
            self.exe, "-p", "--system-prompt", "Do exactly what is asked. No preamble.", "--tools", "", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}', "--setting-sources", "",
            "--no-session-persistence", "--model", tier, *effort, "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--include-partial-messages", stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL, env=self.env | ({"DISABLE_PROMPT_CACHING": "1"} if once else {}), cwd=self.empty, limit=1 << 26, **quiet())
        self.all.append(p)
        return p

    async def warm(self, tier, n):
        for _ in range(n):
            self.idle[tier].append(await self.start(tier))

    def track(self, work):
        task = asyncio.create_task(work)
        self.jobs.add(task)
        task.add_done_callback(self.jobs.discard)
        return task

    @staticmethod
    async def turn(p, text, silent):
        """It has as long as it needs. Every word it writes shows that it is still at work."""
        p.stdin.write((json.dumps({"type": "user", "message": {"role": "user", "content": text}}) + "\n").encode())
        await asyncio.wait_for(p.stdin.drain(), silent)
        while line := await asyncio.wait_for(p.stdout.readline(), silent):
            if b'"result"' in line and line.startswith(b"{") and (row := json.loads(line)).get("type") == "result":
                return row
        raise OSError("the bare agent ended")

    async def ask(self, tier, text, look=None):
        """The answer goes on at once. The bare agent is wiped behind it."""
        got = asyncio.get_running_loop().create_future()
        t = self.track(self.work(tier, text, look, got))
        try:
            await asyncio.wait({t, got}, return_when=asyncio.FIRST_COMPLETED)
        except asyncio.CancelledError:
            t.cancel()
            raise
        return got.result() if got.done() else t.result()

    async def work(self, tier, text, look, got):
        """A bare agent's final answer. look(reply, rounds left) gives what it asked to see, or None when the reply is final."""
        async with self.room:
            if self.limit:
                raise Stop(self.limit[0], 11)
            if self.spent >= self.a.cap_usd:
                raise Stop(f"the cap of US${self.a.cap_usd:.2f} is reached", 1)
            kind = tier if look else f"{tier} once"
            while self.idle[kind] and self.idle[kind][-1].returncode is not None:
                self.idle[kind].pop()                 # it ended while it waited
            p = self.idle[kind].pop() if self.idle[kind] else await self.start(kind)
            s, paid, said = self.stats.setdefault(tier, dict(workers=0, turns=0, usd=0.0, tokens_in=0, tokens_out=0)), 0.0, None
            s["workers"] += 1
            try:
                for left in range(self.a.turns if look else 0, -1, -1):
                    row = await self.turn(p, text, min(self.a.timeout, SILENT))
                    use, total = row.get("usage") or {}, float(row.get("total_cost_usd") or 0)
                    self.spent += max(0, total - paid)
                    s["usd"] += max(0, total - paid)
                    paid = max(paid, total)           # the total runs on through one conversation
                    s["turns"] += 1
                    s["tokens_in"] += sum(use.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
                    s["tokens_out"] += use.get("output_tokens") or 0
                    if row.get("is_error"):
                        why = str(row.get("result") or row.get("errors"))
                        if LIMIT.search(why):
                            self.limit.append(why[:200])         # nobody else sets out
                        raise Stop(why[:200], 11) if LIMIT.search(why) else OSError(why[:200])
                    said = str(row.get("result") or "")
                    text = await look(said, left) if look and left else None
                    if text is None:
                        break
                got.set_result(said)
                if (await asyncio.wait_for(self.turn(p, "/clear", 5), 5)).get("result"):
                    raise OSError("not wiped")
                self.idle[kind].append(p)
            except (OSError, ValueError, asyncio.TimeoutError) as e:
                if isinstance(e, asyncio.TimeoutError) and not got.done():
                    self.stuck.append(tier)           # what it cost is not known: the price comes with the answer
                await self.stop(p)                     # it still holds that job, so it goes
            except asyncio.CancelledError:
                await self.stop(p)
                raise
            return got.result() if got.done() else None

    async def stop(self, p):
        """End the worker, reap it, and release our pipe handles even if a helper inherited them. Its answer is in already, so nobody waits for it to go by itself."""
        await self.finish_stop(p)
        if p in self.all:
            self.all.remove(p)

    async def finish_stop(self, p):
        if p.returncode is None:
            if os.name == "nt":
                try:
                    await asyncio.to_thread(subprocess.run, ["taskkill", "/PID", str(p.pid), "/T", "/F"],
                                            capture_output=True, timeout=2, **quiet())
                except (OSError, subprocess.TimeoutExpired):
                    pass
            try:
                p.kill()
            except ProcessLookupError:
                pass
            try:
                await asyncio.wait_for(p.communicate(), 2)
                return
            except (OSError, asyncio.TimeoutError):
                pass
        # A helper can keep stdout open after the worker exits. asyncio's
        # Process has no public pipe-close method for this case.
        p._transport.close()
        try:
            await asyncio.wait_for(p.wait(), 2)
        except asyncio.TimeoutError:
            print(f"worker {p.pid}: could not confirm exit after closing its pipes", file=sys.stderr)

    async def close(self):
        jobs = tuple(self.jobs)
        for task in jobs:
            task.cancel()
        await asyncio.gather(*jobs, return_exceptions=True)
        workers = tuple(self.all)
        stops = await asyncio.gather(*(self.stop(p) for p in workers), return_exceptions=True)
        for worker, stopped in zip(workers, stops):
            if isinstance(stopped, Exception):
                print(f"worker {worker.pid}: cleanup failed: {stopped}", file=sys.stderr)


def remember(ask, script, seconds, usd, ended, stats):
    """One row for the run and one for each kind of bare agent in the local runs database."""
    path = runs_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=30)) as db, db:
        db.execute("create table if not exists runs(id integer primary key, at text, script text, ask text, seconds real, usd real, ended text)")
        db.execute("create table if not exists workers(run int, model text, workers int, turns int, usd real, tokens_in int, tokens_out int)")
        run = db.execute("insert into runs(at, script, ask, seconds, usd, ended) values(datetime('now'),?,?,?,?,?)", (script, ask[:500], round(seconds, 1), round(usd, 4), ended)).lastrowid
        db.executemany("insert into workers values(?,?,?,?,?,?,?)", [(run, m, *(round(x, 5) for x in s.values())) for m, s in stats.items()])


class Lane:
    """The project, held warm. Until its index is up, plain text search answers."""

    def __init__(self, root, model):
        self.root, self.model, self.state, self.files, self.looks = Path(root).resolve(), model, "text search", {}, 0
        self.refresh()
        self.post = None

    def refresh(self):
        r = subprocess.run(["git", "-C", str(self.root), "ls-files", "-z", "-co", "--exclude-standard"], capture_output=True, **quiet())
        names = r.stdout.decode("utf-8", "replace").split("\0") if r.returncode == 0 else [p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file()]
        self.git, self.every = r.returncode == 0, [n for n in names if n]              # every file, for a copy where a check has to run
        self.names = sorted(n for n in self.every if not SKIP.search(n))              # what a bare agent may see

    def baseline(self):
        """Record the files as they are before workers start proposing changes."""
        hashes = {}
        for name in set(self.every):
            path = self.root / name
            if not path.is_file():
                continue
            digest = hashlib.sha256()
            with path.open("rb") as source:
                while chunk := source.read(1 << 20):
                    digest.update(chunk)
            hashes[name] = digest.hexdigest()
        return hashes

    async def open(self):
        """It is left open, so the next run starts warm."""
        import lane
        p = await asyncio.create_subprocess_exec(sys.executable, "-B", lane.__file__, "open", str(self.root), "--wait", "600", *(["--model", self.model] if self.model else []),
                                                 stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL, **quiet())
        if await p.wait() == 0:
            self.post, self.state = lane.post, "warm lane"

    def text(self, path):
        p = self.root / path
        try:
            at = p.stat().st_mtime_ns
            if self.files.get(path, (0,))[0] != at:
                self.files[path] = at, p.read_text(encoding="utf-8", errors="replace").split("\n")
            return self.files[path][1]
        except OSError:
            return []

    def real(self, path, n=1):
        """(path, line) when there is such a place, else None."""
        path = path.strip("`\"' ").replace("\\", "/").removeprefix("./")
        fits = [path] if path in self.names else [x for x in self.names if x.endswith("/" + path)]
        return (fits[0], n) if len(fits) == 1 and 0 < n <= len(self.text(fits[0])) else None

    def grep(self, words):
        if self.git:
            r = subprocess.run(["git", "-C", str(self.root), "grep", "-nIiF", "--untracked", *[x for w in words for x in ("-e", w)]], capture_output=True, **quiet())
            rows = [x.split(":", 2) for x in r.stdout.decode("utf-8", "replace").splitlines() if x.count(":") > 1]
            return [(p, int(n), t) for p, n, t in rows if n.isdigit() and not SKIP.search(p)]
        return [(p, i, t) for p in self.names for i, t in enumerate(self.text(p), 1) if any(w.lower() in t.lower() for w in words)]

    def FIND(self, text):
        rows = self.grep([text])
        at = lambda t: max(0, t.lower().find(text.lower()) - 200)  # noqa: E731
        return "\n".join(f"{p}:{n}  {t.strip()[at(t.strip()):][:500]}" for p, n, t in rows[:30]) + (f"\n{len(rows)} in all" if len(rows) > 30 else "") if rows else "nowhere"

    def LOOK(self, words):
        if self.post and isinstance(near := self.post(self.root, words=words, n=6), list):
            return "\n\n".join(f"{p}:{n}\n" + "\n".join(f"{n + i}  {t[:600]}" for i, t in enumerate(text.split("\n")[:24])) for p, n, text in near) or "nothing near that"
        terms, best = sorted({w for w in re.findall(r"[\w-]{4,}", words.lower())}, key=len, reverse=True)[:6], {}
        for p, n, t in self.grep(terms) if terms else []:
            hit = best.setdefault((p, n // 25), [set(), n, t])
            hit[0] |= {w for w in terms if w in t.lower()}
        rows = sorted(best.items(), key=lambda x: -len(x[1][0]))[:14]
        return "\n".join(f"{k[0]}:{v[1]}  {v[2].strip()[:200]}" for k, v in rows) or "nothing near that. Try other words"

    def OPEN(self, what):
        m = re.match(r"(.+?)(?::(\d+)(?:\s*-\s*(\d+))?)?$", what)
        if not (at := self.real(m[1])):
            return "no such file"
        rows, first = self.text(at[0]), int(m[2] or 1)
        last = min(len(rows), int(m[3] or first + 80), first + 199)
        return f"{at[0]}, {len(rows)} lines\n" + "\n".join(f"{i}  {rows[i - 1][:6000]}" for i in range(first, last + 1))

    async def look(self, said, left):
        asks = re.findall(r"(?m)^\s*(LOOK|FIND|OPEN)\s+(.+?)\s*$", said)[:6]
        if not asks or re.search(r"(?m)^(===|BEST:|FINISHED:|TRUE|DRIFTED|CANNOT TELL)", said):
            return None
        self.looks += len(asks)
        out = [f"## {v} {w}\n" + await asyncio.to_thread(getattr(self, v), w.strip("`\"")) for v, w in asks]
        return "\n\n".join(out) + ("\n\nThat was the last look. Answer now, in the form asked for." if left == 1 else f"\n\n{left - 1} rounds of looking left.")

    def map(self):
        folders = {}
        for n in self.names:
            folders.setdefault(n.rpartition("/")[0] or ".", []).append(n.rpartition("/")[2])
        return "\n\n# The project\n" + "\n".join(f"{d}/  {len(f)}: {', '.join(f[:12])}{' ...' if len(f) > 12 else ''}" for d, f in folders.items())[:8000]

    def packets(self, globs, at_once):
        """Every line of every matching file, packed full, and all of it out in one wave."""
        packs, size_all = [[]], sum(len(t) + 6 for n in self.names if any(fnmatch.fnmatch(n, g) for g in globs) for t in self.text(n))
        most = min(400_000, max(PACKET, 2 * size_all // at_once))
        for n in self.names:
            if any(fnmatch.fnmatch(n, g) for g in globs):
                rows = [f"{i}  {t}" for i, t in enumerate(self.text(n), 1) if t.strip()]
                while rows:
                    size, k = 0, 0
                    while k < len(rows) and (k == 0 or size + len(rows[k]) < most):
                        size += len(rows[k]) + 1
                        k += 1
                    if packs[-1] and sum(map(len, packs[-1])) + size > most:
                        packs.append([])
                    packs[-1].append(f"=== {n}\n" + "\n".join(rows[:k]))
                    rows = rows[k:]
        return [p for p in packs if p]

    def around(self, path, n, near=5):
        rows = self.text(path)
        return "\n".join(f"{i}  {rows[i - 1][:3000]}" for i in range(max(1, n - near), min(len(rows), n + near) + 1))

    def cited(self, text):
        out = {}
        for p, n in PLACE.findall(text):
            at = self.real(p, int(n))
            if at or self.real(p):
                out.setdefault(f"{p}:{n}", self.around(*at) if at else "THERE IS NO SUCH LINE")
        return "\n\n".join(f"{k}\n{v}" for k, v in list(out.items())[:60])
