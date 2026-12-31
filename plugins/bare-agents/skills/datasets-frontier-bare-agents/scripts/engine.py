#!/usr/bin/env python3
"""The engine: loaded workers that stay up, and waves you fire at them.

  engine.py fire "find what will break first" --root PROJECT         one wave. Comes back at once
  engine.py fire "..." --root PROJECT --loop 0                       wave after wave, until the project is covered
  engine.py show [WAVE]                                              the finished outputs, and nothing else
  engine.py watch                                                    live: waves, workers, speed, money, machine
  engine.py stop [WAVE]                                              stop one wave, or the engine

One wave:  gather -> 30 haiku -> gate -> 8 sonnet -> gate -> 3 opus -> gate -> 1 fable -> about 10 outputs
  gather  runs your --run commands, reads the files into memory once and cuts them into slices. The engine also has Prefetch
          open a lane on the project: its index stays in memory, and on the graphics card when there is one. From then
          on the slices nearest in meaning to the goal go first. Until it is up, plain words decide the order
  haiku   each holds one slice and drafts
  sonnet  each takes a few haikus' drafts, drops the wrong ones and finishes the rest
  opus    does the same to the sonnets
  fable   only picks and orders. The text is the script's copy, so nothing is rewritten at the end
  gate    a script, not a model: a place that is not really in the files is dropped. Repeats are dropped by meaning, compared
          on the graphics card when there is one
No stage waits for the whole stage before it. A worker answers, is wiped clean and takes the next job.

The engine is one background process. `fire` starts it when it is not up. It stops by itself after --idle minutes.
It spends money, never past the engine's --cap-usd. Python 3.10 or later and Claude Code, nothing else.
Exit codes: 0 done, 1 the wave gave nothing, 2 wrong arguments, 3 the engine is not up, 4 it could not start.
"""
import argparse
import asyncio
import fnmatch
import hashlib
import json
import math
import os
import re
import shlex
import shutil
import statistics
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bare  # noqa: E402

TIERS = ("haiku", "sonnet", "opus", "fable")
SHAPE = (30, 8, 3, 1)
SAME = 0.90                      # two outputs nearer in meaning than this are one
WORKER_MB = 90                   # one loaded worker, measured at 79 MB on Linux
SLICE_LINES, SLICE_BYTES = 60, 3500
FAST = "You are a fast worker. Answer at once, from one read, on first instinct. Never deliberate or double-check. No preamble."
CAREFUL = "Do exactly what is asked. No preamble."
TEXT = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".ps1", ".sh", ".cmd", ".bat", ".md", ".txt", ".html", ".css", ".json", ".yml",
        ".yaml", ".toml", ".sql", ".c", ".h", ".cpp", ".cs", ".go", ".rs", ".java", ".rb", ".php", ".csv", ".tsv", ".ini", ".cfg", ".xml"}
TESTS = re.compile(r"(^|/)(tests?|__tests__|fixtures?)/|(^|/)(test_[^/]*|conftest\.py|[^/]*[._]test\.\w+|[^/]*\.spec\.\w+)$", re.I)
SKIP = re.compile(r"(^|/)(\.git|node_modules|__pycache__|\.venv|venv|dist|build)/|\.min\.|package-lock|(^|/)\.env")
FORM = """Write each output in exactly this form, and nothing before, between or after them:
=== {where}
the output itself, finished and ready to use, in plain words, at most {lines} short lines"""
WHERE = "path/of/file:LINE (the real file and line it is about)"
ANGLES = ("the most obvious good answer", "the simplest thing that could work", "what everyone forgets", "what fails first in real use", "the fastest way",
          "the cheapest way", "what a complete beginner needs", "what an expert would insist on", "the opposite of the usual answer", "the smallest first step")
DRAFT = """{goal}

You are one of {n} fast workers. {part} Give up to {k} outputs that could help. Give none when there is nothing here for the job.
{form}{known}"""
REFINE = """{goal}

Below are drafts from other workers{code}. Keep each one that could be right and useful. Drop one only when the lines shown prove it
wrong, the file says it is meant, or another draft says the same. Join drafts that belong together, and make each one clear and finished.
Give up to {k}, best first.
{form}{known}"""
PICK = """{goal}

Below are finished outputs, each with a number{code}. Put them in order, the most useful first, and give up to {k}. Leave one out only when
the lines shown prove it wrong or it repeats another. Answer with the numbers only, on one line, separated by spaces.
Answer 0 when there is nothing here for the job.{known}"""


def home(a):
    return Path(a.home).expanduser().resolve() if a.home else Path.home() / ".frontier" / "engine"


def put(path, value):
    path = Path(path)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False), encoding="utf-8", newline="\n")
    for i in range(40):
        try:
            return os.replace(tmp, path)
        except PermissionError:                 # Windows: somebody is reading it this instant
            time.sleep(0.02)
    tmp.unlink(missing_ok=True)
    raise PermissionError(f"{path} is held open by another program")


def get(path, default=None):
    for _ in range(3):
        try:
            return json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            time.sleep(0.02)
    return default


# ---- the machine ----------------------------------------------------------------------------------------------------

class Machine:
    """CPU, memory, disk and graphics card, read cheaply. What this system does not tell is left out."""

    def __init__(self):
        self.old, self.gpu, self.gpu_at, self.smi = None, None, 0, shutil.which("nvidia-smi")

    def raw(self):
        if os.name == "nt":
            import ctypes
            t = [ctypes.c_ulonglong() for _ in range(3)]
            ctypes.windll.kernel32.GetSystemTimes(*map(ctypes.byref, t))
            idle, kernel, user = (x.value for x in t)
            return idle, kernel + user, None, None
        try:
            f = [int(x) for x in Path("/proc/stat").read_text().split("\n", 1)[0].split()[1:]]
            disk = [x.split() for x in Path("/proc/diskstats").read_text().splitlines()]
            disk = [d for d in disk if re.fullmatch(r"(sd|vd|xvd)[a-z]+|nvme\d+n\d+", d[2])]
            return f[3] + f[4], sum(f[:8]), sum(int(d[5]) for d in disk) * 512, sum(int(d[9]) for d in disk) * 512
        except (OSError, ValueError, IndexError):
            return None

    @staticmethod
    def free_mb():
        if os.name == "nt":
            import ctypes

            class Status(ctypes.Structure):
                _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(x, ctypes.c_ulonglong) for x in "abcdefg"]
            s = Status()
            s.n = ctypes.sizeof(s)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
            return s.b >> 20
        try:
            return int(re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())[1]) >> 10
        except (OSError, TypeError):
            return None

    async def read(self):
        now, new, out = time.time(), self.raw(), {"free_mb": self.free_mb()}
        if new and self.old:
            then, old = self.old
            if new[1] > old[1]:
                out["cpu"] = round(100 * (1 - (new[0] - old[0]) / (new[1] - old[1])))
            if new[2] is not None:
                out["disk_read_mb_s"], out["disk_write_mb_s"] = (round((new[i] - old[i]) / 1e6 / (now - then), 1) for i in (2, 3))
        self.old = now, new
        if self.smi and now - self.gpu_at > 3:
            self.gpu_at = now
            p = await asyncio.create_subprocess_exec(self.smi, "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader,nounits",
                                                     stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL, **quiet())
            m = re.match(rb"\s*(\d+), *(\d+)", (await p.communicate())[0])
            self.gpu = {"load": int(m[1]), "used_mb": int(m[2])} if m else None
        if self.gpu:
            out["gpu"] = self.gpu
        return out


def quiet(gently=False):
    """No window on Windows. gently: behind everything else, so that an index being built does not slow a wave."""
    if os.name == "nt":
        return {"creationflags": subprocess.CREATE_NO_WINDOW | (subprocess.BELOW_NORMAL_PRIORITY_CLASS if gently else 0)}
    return {"preexec_fn": lambda: os.nice(15)} if gently else {}


# ---- the workers ----------------------------------------------------------------------------------------------------

class Limit(Exception):
    """A usage limit. Nothing more is sent."""


class Worker:
    """One loaded `claude` with no tools, no settings and no memory. ask() sends one prompt; then it is wiped for the next."""

    def __init__(self, engine, tier):
        self.e, self.tier, self.p = engine, tier, None

    async def load(self):
        cmd = [self.e.claude, "-p", "--system-prompt", CAREFUL if self.e.careful else FAST, "--tools", "", "--strict-mcp-config", "--mcp-config",
               '{"mcpServers":{}}', "--setting-sources", "", "--no-session-persistence", "--model", self.e.models[self.tier],
               *([] if self.e.careful else ["--effort", "low", "--settings", '{"alwaysThinkingEnabled":false}']),
               "--input-format", "stream-json", "--output-format", "stream-json", "--verbose"]
        self.p = await asyncio.create_subprocess_exec(*cmd, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
                                                      env=self.e.env, cwd=self.e.empty, limit=1 << 25, **quiet())

    def alive(self):
        return self.p is not None and self.p.returncode is None

    def kill(self):
        if self.alive():
            if os.name == "nt":                 # claude can be a .cmd, with the real program under it
                bare._taskkill(self.p.pid)
            else:
                self.p.kill()

    async def turn(self, text):
        self.p.stdin.write((json.dumps({"type": "user", "message": {"role": "user", "content": text}}) + "\n").encode())
        await self.p.stdin.drain()
        while line := await self.p.stdout.readline():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if row.get("type") == "result":
                return row
        raise OSError("the worker ended")

    async def ask(self, text, timeout):
        if not self.alive():
            await self.load()
        start = time.time()
        row = await asyncio.wait_for(self.turn(text), timeout)
        row["seconds"] = time.time() - start
        return row

    async def wipe(self):
        """Forget everything. A worker that cannot is thrown away, never reused."""
        try:
            row = await asyncio.wait_for(self.turn("/clear"), 5)
            if row.get("is_error") or row.get("result"):
                raise OSError("not cleared")
        except (OSError, asyncio.TimeoutError):
            self.kill()
            await self.load()


class Pool:
    def __init__(self, engine, tier, size):
        self.e, self.tier, self.size, self.busy = engine, tier, size, 0
        self.idle, self.times, self.made, self.waiting = asyncio.LifoQueue(), [], 0, 0

    async def fill(self):
        async def one():
            w = Worker(self.e, self.tier)
            self.e.workers.append(w)
            async with self.e.loading:
                await w.load()
                await asyncio.sleep(0.15)
            self.made += 1
            self.idle.put_nowait(w)
        await asyncio.gather(*(one() for _ in range(self.size)))

    async def ask(self, wave, text, timeout):
        """The answer's text, or None when this one worker gave nothing."""
        self.waiting += 1
        asked = time.time()
        try:
            w = await self.idle.get()
        finally:
            self.waiting -= 1
            wave.queued = max(wave.queued, time.time() - asked)
        self.busy += 1
        clean = False
        try:
            if self.e.limit:
                raise Limit(self.e.limit)
            row = await w.ask(text, timeout)
            use = row.get("usage") or {}
            cost = float(row.get("total_cost_usd") or 0)
            tokens = sum(use.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
            self.e.count(wave, self.tier, cost, tokens, use.get("output_tokens") or 0, row["seconds"])
            self.times = (self.times + [row["seconds"]])[-60:]
            clean = True
            if row.get("is_error"):
                said = str(row.get("result") or row.get("errors") or "")
                if bare.LIMIT_PATTERN.search(said):
                    self.e.limit = said[:200]
                    raise Limit(self.e.limit)
                wave.faults.append(f"{self.tier}: {said[:200]}")
                return None
            return str(row.get("result") or "")
        except (OSError, asyncio.TimeoutError) as exc:
            wave.faults.append(f"{self.tier}: {type(exc).__name__} {exc}".strip())
            return None
        finally:
            self.busy -= 1
            asyncio.get_running_loop().create_task(self.back(w, clean))

    async def back(self, w, clean):
        if clean:
            await w.wipe()
        else:                                   # stopped half way: it still holds that job, so it goes
            w.kill()
            await w.load()
        self.idle.put_nowait(w)


# ---- the material ---------------------------------------------------------------------------------------------------

def tests_last(goal, path):
    """A test file waits until the rest was read, unless tests are what was asked about."""
    return bool(TESTS.search(path)) and not re.search(r"\btests?\b", goal, re.I)


class Material:
    """Files held in memory, read again only when they change on disk."""

    def __init__(self):
        self.files = {}

    def lines(self, root, rel):
        p = Path(root) / rel
        try:
            s = p.stat()
            old = self.files.get(p)
            if not old or old[0] != (s.st_mtime_ns, s.st_size):
                self.files[p] = old = ((s.st_mtime_ns, s.st_size), p.read_text(encoding="utf-8", errors="replace").split("\n"))
            return old[1]
        except OSError:
            return []

    def names(self, root, globs):
        r = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "-co", "--exclude-standard"], capture_output=True, text=True, encoding="utf-8", errors="replace", **quiet())
        found = [n for n in r.stdout.split("\0") if n] if r.returncode == 0 else [p.relative_to(root).as_posix() for p in Path(root).rglob("*") if p.is_file()]
        if globs:
            return [n for n in found if any(fnmatch.fnmatch(n, g) or n == g or n.startswith(g.rstrip("/") + "/") for g in globs)]
        return [n for n in found if Path(n).suffix.lower() in TEXT and not SKIP.search(n)]

    def slices(self, root, globs, goal, deep=SLICE_LINES):
        """[(label, numbered text)], the likeliest first. All of it is there: the order is only a guess at what matters."""
        words = {w for w in re.findall(r"[a-z]{4,}", goal.lower())} - {"this", "that", "with", "what", "find", "from", "have", "will", "would", "where", "when"}
        out = []
        for n in self.names(root, globs):
            rows = self.lines(root, n)
            start = 0
            while start < len(rows):
                size = end = 0
                while start + end < len(rows) and end < deep and (size < SLICE_BYTES or not end):
                    size += len(rows[start + end]) + 7
                    end += 1
                text = "\n".join(f"{start + i + 1}  {rows[start + i][:1500]}" for i in range(end))
                if text.strip(" 0123456789\n"):
                    low = (n + "\n" + text).lower()
                    out.append((sum(min(3, low.count(w)) for w in words), n, start, f"FILE {n}\n{text}"))
                start += end
        out.sort(key=lambda x: (tests_last(goal, x[1]), -x[0]))
        return [(f"{n}:{s + 1}", t) for _, n, s, t in out]


class Card:
    """Compares outputs by meaning, on the graphics card when there is one. It finds the repeats that are worded differently.
    Without the search model or its packages it lets everything through, and says so."""

    def __init__(self, engine):
        self.e, self.state, self.model, self.busy, self.seconds, self.texts = engine, "loading", None, asyncio.Lock(), 0.0, 0

    def load(self):
        import frontier
        sys.path.append(str(frontier.find_prefetch()[0]))
        import meaning_packet as mp
        given, pool = (self.e.index_model, "mean" if "MiniLM" in self.e.index_model else "cls") if self.e.index_model else mp.default_models()[0]
        if not given:
            raise RuntimeError("no search model is installed")
        times = {}
        for device in mp.devices():             # the quickest one that really runs, timed on a batch like a real one
            try:
                m = mp.Embedder(given, device, pool=pool)
                if m.fell_back:
                    continue
                m.embed(["warm up"] * 8)
                began = time.perf_counter()
                m.embed([f"line {i}: " + "a wrong total when the list is empty " * 3 for i in range(32)])
                times[time.perf_counter() - began] = m
            except Exception:
                continue
        if not times:
            raise RuntimeError("the search model did not run")
        self.model = times[min(times)]
        return self.model.device

    async def up(self):
        try:
            self.state = "on " + await asyncio.to_thread(self.load)
        except Exception as exc:
            self.state = f"off: {exc}"[:160]

    async def new(self, wave, tier, items):
        """The items that say something this stage of the wave has not said yet."""
        if not self.model or not items or self.model.device == "cpu" and tier == "haiku" and wave.job["shape"][0] > 60:   # the processor is busy
            return items
        async with self.busy:
            began = time.perf_counter()
            try:
                rows = await asyncio.to_thread(self.model.embed, [x["where"].rpartition("/")[2].rpartition(":")[0] + " " + x["text"] for x in items])
            except Exception as exc:
                self.model, self.state = None, f"off: {exc}"[:160]
                return items
            self.seconds += time.perf_counter() - began
            self.texts += len(items)
        held, out = wave.vectors.setdefault(tier, []), []
        for x, v in zip(items, rows):
            if any(float(v @ old) > SAME for old in held):
                wave.tiers[tier]["dropped"] += 1
                wave.tiers[tier]["kept"] -= 1
            else:
                held.append(v)
                out.append(x)
        return out


class Lane:
    """A project held open by Prefetch: its index in memory and, when there is one, on the graphics card."""

    def __init__(self, engine, root):
        self.e, self.root, self.state, self.mine, self.note = engine, root, "opening", False, None
        self.dir = engine.home / "lanes" / hashlib.sha256(root.encode()).hexdigest()[:12]

    async def tool(self, *args):
        p = await asyncio.create_subprocess_exec(sys.executable, "-B", str(self.scripts / "lane.py"), *map(str, args), stdout=asyncio.subprocess.PIPE,
                                                 stderr=asyncio.subprocess.DEVNULL, **quiet(gently=True))
        try:
            return json.loads((await p.communicate())[0])
        except ValueError:
            return {}

    async def open(self):
        try:
            import frontier
            self.scripts = (await asyncio.to_thread(frontier.find_prefetch))[0]
            self.dir.parent.mkdir(exist_ok=True)
            if (self.dir / "LANE.json").is_file():
                old = await self.tool("status", self.dir)
                if old.get("state") in ("open", "opening"):
                    await self.tool("close", self.dir)
                shutil.rmtree(self.dir / "count-open", ignore_errors=True)
            said = await self.tool("open", self.root, self.dir, "--note", "held for the engine", *(["--model", self.e.index_model] if self.e.index_model else []))
            self.mine = said.get("state") == "open"
            self.state = "held" if said.get("held") else f"not held: {said.get('why_not_held') or said.get('error') or 'no reason given'}"[:200]
        except Exception as exc:
            self.state = f"not held: {exc}"[:200]

    def post(self, path, body):
        n = json.loads((self.dir / "index" / "LIVE.json").read_text(encoding="utf-8"))
        ask = urllib.request.Request(f"http://127.0.0.1:{int(n['port'])}{path}", json.dumps(body).encode(), {"X-Token": n["token"], "Content-Type": "application/json"})
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(ask, timeout=8) as r:
            return json.loads(r.read())

    async def nearest(self, goal):
        """[(path, line)], nearest in meaning first. Empty when the lane cannot say."""
        try:
            got = await asyncio.to_thread(self.post, "/chunks", {"report": goal, "max_bytes": 400000})
            return [(c[0], int(c[1])) for c in got["chunks"]]
        except (OSError, ValueError, KeyError, TypeError, IndexError):
            return []


# ---- one wave -------------------------------------------------------------------------------------------------------

class Wave:
    def __init__(self, engine, wid, job, known=()):
        self.e, self.id, self.job, self.known = engine, wid, job, list(known)
        self.dir = engine.home / "waves" / wid
        self.dir.mkdir(parents=True, exist_ok=True)
        self.start, self.cost, self.faults, self.state = time.time(), 0.0, [], "gather"
        self.tiers = {t: dict(sent=0, back=0, kept=0, dropped=0, cost=0.0, tokens_in=0, tokens_out=0, first=None, last=None) for t in TIERS}
        self.root, self.names, self.seen, self.drafted = job.get("root"), None, set(), asyncio.Event()
        self.outputs, self.covered, self.order, self.missed, self.jobs, self.queued, self.packed, self.vectors, self.passed = [], "", "", [], [], 0.0, 0.0, {}, {t: [] for t in TIERS}

    def row(self):
        return dict(id=self.id, goal=self.job["goal"], state=self.state, seconds=round((getattr(self, "end", None) or time.time()) - self.start, 1), cost=round(self.cost, 4),
                    tiers=self.tiers, outputs=len(self.outputs), covered=self.covered, order=self.order, longest_queue=round(self.queued, 2), gather_seconds=round(self.packed, 3), faults=self.faults[-5:])

    def form(self, lines):
        return FORM.format(where=WHERE if self.root else "a short title", lines=lines)

    def told(self):
        return "\n\nAlready found in earlier waves. Do not give these again:\n" + "\n".join(self.known[-80:]) if self.known else ""

    def gate(self, tier, text):
        """The outputs in one answer that can stand: well formed, about a real place, and not a repeat."""
        good = []
        for part in re.split(r"(?m)^={3,}[ \t]*", text or "")[1:]:
            where, _, body = part.partition("\n")
            where, body = where.strip().strip("`"), body.strip().strip("=").strip()
            keep = bool(where and body)
            if keep and self.root:
                m = re.match(r"(.+?):(\d+)", where)
                where = keep = m and self.place(m[1].replace("\\", "/"), int(m[2]))
            key = tier + re.sub(r"\W+", "", body.lower())[:90]
            if keep and key not in self.seen:
                self.seen.add(key)
                good.append({"where": where, "text": body})
            else:
                self.tiers[tier]["dropped"] += 1
        self.tiers[tier]["kept"] += len(good)
        self.passed[tier] += good
        return good

    def place(self, path, n):
        if path not in self.names:
            fits = [x for x in self.names if x.endswith("/" + path.removeprefix("./"))]
            if len(fits) != 1:
                return None
            path = fits[0]
        return f"{path}:{n}" if 0 < n <= len(self.e.material.lines(self.root, path)) else None

    def show(self, items, numbers=False, near=8):
        """Outputs with the real lines around each place, after the top of each file, where it says what is meant to happen."""
        out = []
        if self.root:
            for path in dict.fromkeys(x["where"].rpartition(":")[0] for x in items):
                top = "\n".join(self.e.material.lines(self.root, path)[:60])[:2500]
                out.append(f"THE TOP OF {path}\n{top}")
        for i, x in enumerate(items, 1):
            out.append((f"[{i}] " if numbers else "=== ") + x["where"] + "\n" + x["text"])
            if self.root:
                path, _, n = x["where"].rpartition(":")
                rows, n = self.e.material.lines(self.root, path), int(n)
                out.append("the real lines there now:\n" + "\n".join(f"{j}  {rows[j - 1][:300]}" for j in range(max(1, n - near), min(len(rows), n + near) + 1)))
        return "\n\n".join(out)

    async def ask(self, tier, text):
        t = self.tiers[tier]
        t["sent"] += 1
        t["first"] = t["first"] or round(time.time() - self.start, 2)
        try:
            return await self.e.pools[tier].ask(self, text, self.job["timeout"])
        finally:
            t["back"] += 1
            t["last"] = round(time.time() - self.start, 2)

    async def finish(self, tasks, began, total):
        """Wait for a stage's workers. Once four in five are in, the last few get a little longer and are then left behind."""
        left, late = {t for t in tasks if not t.done()}, None
        while left:
            done, left = await asyncio.wait(left, timeout=None if late is None else max(0.01, late - time.time()), return_when=asyncio.FIRST_COMPLETED)
            if not done:
                self.faults.append(f"{len(left)} slow worker(s) left behind")
                for t in left:
                    t.cancel()
                await asyncio.gather(*left, return_exceptions=True)
                return
            if late is None and total > 3 and len(left) <= total // 5:
                late = time.time() + max(1.0, 0.25 * (time.time() - began))

    async def refine(self, tier, came, out, senders, workers, keep):
        """Hand each few arrivals to one worker of this tier as soon as they are here. None on a queue means that is all."""
        tasks, held, n, began = [], [], 0, time.time()
        group = max(1, math.ceil(senders / workers))
        prompt = REFINE.format(goal=self.goal, k=keep, form=self.form(self.job["lines"]), known=self.told(), code=", with the real code around each place" if self.root else "")

        async def one(items):
            out.put_nowait(await self.e.card.new(self, tier, self.gate(tier, await self.ask(tier, prompt + "\n\n# Drafts\n\n" + self.show(items)))))
        try:
            while (items := await came.get()) is not None:
                n += 1
                held += items
                if n >= group and held:
                    tasks.append(asyncio.ensure_future(one(held)))
                    held, n = [], 0
            if held:
                tasks.append(asyncio.ensure_future(one(held)))
            await self.finish(tasks, began, len(tasks))
            for t in tasks:
                if not t.cancelled() and t.exception():
                    raise t.exception()
        finally:
            for t in tasks:
                t.cancel()
            out.put_nowait(None)
    async def gather(self):
        began = time.time()
        try:
            return await self.collect()
        finally:
            self.packed = time.time() - began

    async def collect(self):
        slices = []
        for i, cmd in enumerate(self.job.get("run") or []):
            slices += await self.e.staged(cmd, self.job.get("root"))
        if self.root:
            self.names = set(await asyncio.to_thread(self.e.material.names, self.root, None)) | set(await asyncio.to_thread(self.e.material.names, self.root, self.job.get("files")))
            found = await asyncio.to_thread(self.e.material.slices, self.root, self.job.get("files"), self.job["goal"], self.job.get("slice") or SLICE_LINES)
            self.order = "plain words"
            if self.root not in self.e.lanes:
                self.e.lanes[self.root] = lane = Lane(self.e, self.root)
                lane.task = asyncio.ensure_future(lane.open())
            elif self.e.lanes[self.root].state == "held" and (near := await self.e.lanes[self.root].nearest(self.job["goal"])):
                rank = {}
                starts = {}
                for i, (label, _) in enumerate(found):
                    path, _, line = label.rpartition(":")
                    starts.setdefault(path, []).append((int(line), i))
                for path, line in near:
                    at = [i for first, i in sorted(starts.get(path, [])) if first <= line]
                    if at:
                        rank.setdefault(at[-1], len(rank))
                found = [x for _, x in sorted(enumerate(found), key=lambda p: (tests_last(self.job["goal"], p[1][0].rpartition(":")[0]), rank.get(p[0], len(rank)), p[0]))]
                self.order = "meaning, from the held lane"
            slices += found
        return slices

    async def go(self, slices=None, skip=0):
        try:
            job, shape = self.job, dict(zip(TIERS, self.job["shape"]))
            self.goal = "# The job\n\n" + job["goal"]
            all_slices = slices if slices is not None else await self.gather()
            mine = all_slices[skip:skip + shape["haiku"]]
            if (self.root or job.get("run")) and not mine:
                raise ValueError("nothing to read: no text file or command output matched")
            self.covered = f"{min(skip + len(mine), len(all_slices))} of {len(all_slices)} slices" if all_slices else ""
            self.state = "running"
            if mine:
                parts = [("You hold one slice of the material. Judge only what you can see in it.", f"\n\n# Your slice\n\n{t}") for _, t in mine]
            else:
                parts = [(f"Your angle, so that the {shape['haiku']} answers differ: {ANGLES[i % len(ANGLES)]}{'' if i < len(ANGLES) else f', take {i // len(ANGLES) + 1}: go somewhere unexpected'}.", "")
                         for i in range(shape["haiku"])]

            first = asyncio.Queue()

            async def draft(i, part, tail):
                said = None
                try:
                    said = await self.ask("haiku", DRAFT.format(goal=self.goal, n=len(parts), part=part, k=1 if (job.get("slice") or 99) <= 25 else 2, form=self.form(job["lines"]), known=self.told()) + tail)
                    first.put_nowait(await self.e.card.new(self, "haiku", self.gate("haiku", said)))
                finally:
                    if said is None and mine:
                        self.missed.append(mine[i])
            drafts = [asyncio.ensure_future(draft(i, *p)) for i, p in enumerate(parts)]
            self.jobs += drafts

            async def drafting():
                await self.finish(drafts, time.time(), len(drafts))
                self.drafted.set()
                first.put_nowait(None)
                for t in drafts:
                    if not t.cancelled() and t.exception():
                        raise t.exception()
            want, came, senders = job["want"], first, len(parts)
            stages = [asyncio.ensure_future(drafting())]
            for tier in ("sonnet", "opus"):
                if shape[tier]:
                    out = asyncio.Queue()
                    keep = max(2, math.ceil(want * (1.8 if tier == "sonnet" else 1.4) / shape[tier]))
                    stages.append(asyncio.ensure_future(self.refine(tier, came, out, senders, shape[tier], keep)))
                    came, senders = out, shape[tier]
            self.jobs += stages
            final = []
            while (items := await came.get()) is not None:
                final += items
            await asyncio.gather(*stages)
            if final and shape["fable"]:
                said = await self.ask("fable", PICK.format(goal=self.goal, k=want, known=self.told(), code=", with the real code there" if self.root else "")
                                      + "\n\n# Outputs\n\n" + self.show(final, numbers=True))
                if said is None:
                    self.faults.append("no final pick: these are in the order they came")
                else:
                    order = dict.fromkeys(int(x) for x in re.findall(r"\d+", said.strip().splitlines()[-1] if said.strip() else ""))
                    final = [final[i - 1] for i in order if 0 < i <= len(final)]
                    self.tiers["fable"]["kept"] = len(final[:want])
            self.outputs = final[:want]
            self.state = "done" if self.outputs else "nothing good enough"
        except Limit as exc:
            self.state = f"stopped by a usage limit: {exc}"
        except asyncio.CancelledError:
            self.state = "stopped"
        except Exception as exc:                # one broken wave must not take the engine down
            self.state = f"failed: {type(exc).__name__}: {exc}"
        for t in self.jobs:                     # nothing goes on spending for a wave that is over
            t.cancel()
        self.end = time.time()
        self.drafted.set()
        put(self.dir / "outputs.json", self.outputs)
        put(self.dir / "stages.json", self.passed)      # what each stage let through, to see where a good one was lost
        put(self.dir / "RESULT.md", f"# {self.job['goal']}\n\n" + "\n\n".join(f"**{i}. {x['where']}**\n\n{x['text']}" for i, x in enumerate(self.outputs, 1)) + "\n")
        put(self.dir / "wave.json", self.row())         # last: whoever waits looks for this one
        return self


# ---- the engine -----------------------------------------------------------------------------------------------------

class Engine:
    def __init__(self, a):
        self.home, self.cap, self.idle, self.careful, self.lanes, self.index_model = home(a), a.cap_usd, a.idle * 60, a.careful, {}, a.index_model
        self.claude = shutil.which("claude")
        self.models = dict(zip(TIERS, TIERS))
        self.env = {**bare.worker_env(a.pass_env), "DISABLE_AUTOUPDATER": "1"}
        self.empty = str(self.home / "empty")
        self.material, self.machine, self.workers = Material(), Machine(), []
        self.loading = asyncio.Semaphore(max(2, (os.cpu_count() or 4)))
        free = Machine.free_mb()
        size = [max(1, s * a.lanes) for s in SHAPE]
        most = int(free * 0.75 / WORKER_MB) if free else sum(size)
        if a.wide:                              # as many haikus as asked, or as memory holds
            size[0] = max(1, min(a.wide, most - sum(size[1:])))
        if sum(size) > most:                    # fewer workers, same shape: waves queue for them and are only slower
            size = [max(1, s * most // sum(size)) for s in size]
        self.pools = {t: Pool(self, t, n) for t, n in zip(TIERS, size)}
        self.waves, self.tasks, self.spent, self.limit, self.last = {}, {}, 0.0, None, time.time()
        self.card = Card(self)
        self.tokens, self.number, self.up = [0, 0, 0], 0, time.time()

    def count(self, wave, tier, cost, came, went, seconds):
        self.spent += cost
        wave.cost += cost
        t = wave.tiers[tier]
        t["cost"] = round(t["cost"] + cost, 5)
        t["tokens_in"] += came
        t["tokens_out"] += went
        self.tokens = [self.tokens[0] + came, self.tokens[1] + went, self.tokens[2] + 1]
        with open(self.home / "receipts.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(dict(at=round(time.time(), 2), wave=wave.id, model=tier, cost_usd=cost, input_tokens=came, output_tokens=went, seconds=round(seconds, 2))) + "\n")

    def reserve(self):
        """What the running waves may still spend, guessed high from the dearest wave so far."""
        dear = max([w.cost for w in self.waves.values() if w.state == "done"] or [0.4])
        return sum(max(0, dear * 1.5 - w.cost) for w in self.waves.values() if w.state in ("gather", "running")) + dear * 1.5

    async def staged(self, cmd, root):
        """Run one command through Prefetch's stage.py, which refuses the ones that delete or publish. Its output as slices."""
        import frontier
        scripts = await asyncio.to_thread(frontier.find_prefetch)
        base = self.home / "staged" / f"{time.time_ns()}"
        base.parent.mkdir(exist_ok=True)
        put(base.with_suffix(".json"), [{"name": cmd[:60], "argv": shlex.split(cmd, posix=os.name != "nt")}])
        p = await asyncio.create_subprocess_exec(sys.executable, "-I", "-B", str(scripts[0] / "stage.py"), "run", "--commands", str(base.with_suffix(".json")),
                                                 "--out", str(base.with_suffix(".md")), "--cwd", root or str(Path.cwd()), stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT, **quiet())
        said = (await p.communicate())[0].decode("utf-8", "replace")
        if not base.with_suffix(".md").is_file():
            raise ValueError(f"--run {cmd!r}: {said.strip()[-300:]}")
        rows, out, held = base.with_suffix(".md").read_text(encoding="utf-8").split("\n"), [], []
        for r in rows + [None]:
            if r is None or sum(map(len, held)) > SLICE_BYTES:
                out.append((cmd, "\n".join(held)))
                held = []
            held.append(r or "")
        return out

    async def lane(self, wid, job):
        """One wave, or wave after wave. The next one starts the moment enough workers are free, so they overlap."""
        rounds, known, skip, slices, running, names, again = job["loop"], [], 0, None, [], None, set()
        k = 0
        while (rounds == 0 or k < rounds) and not self.limit:
            if self.spent + self.reserve() > self.cap:
                self.note(wid, job, f"held: the cap of US${self.cap:.2f} is close. Spent US${self.spent:.2f}")
                break
            k += 1
            wave = Wave(self, wid if rounds == 1 else f"{wid}.{k}", job, known)
            self.waves[wave.id] = wave
            if slices is None:
                try:
                    slices = await wave.gather()
                except Exception as exc:
                    self.note(wave.id, job, f"failed: {exc}")
                    break
                names, order = wave.names, wave.order
            wave.names, wave.order = names, order
            task = asyncio.ensure_future(wave.go(slices, skip))
            running.append(task)
            try:
                await asyncio.sleep(0)
                while not wave.drafted.is_set() and (self.pools["haiku"].idle.qsize() < job["shape"][0] or self.pools["haiku"].waiting or not wave.tiers["haiku"]["sent"]):
                    await asyncio.sleep(0.02)
            except asyncio.CancelledError:
                for x in running:
                    x.cancel()
                break
            skip += job["shape"][0]
            for x in running:
                if x.done():
                    known += [o["where"] + " " + o["text"].split("\n")[0][:110] for o in x.result().outputs if o["where"] + " " + o["text"].split("\n")[0][:110] not in known]
            if wave.state.startswith("failed"):
                break
            for x in wave.missed:                   # a slow worker's slice goes to a later wave, once
                if x[0] not in again:
                    again.add(x[0])
                    slices.append(x)
            if slices and skip >= len(slices):
                break                           # every slice has been read once
        await asyncio.gather(*running, return_exceptions=True)
        self.last = time.time()

    def note(self, wid, job, state):
        wave = Wave(self, wid, job)
        wave.state, wave.end = state, time.time()
        self.waves[wid] = wave
        put(wave.dir / "RESULT.md", f"# {job['goal']}\n\n{state}\n")
        put(wave.dir / "wave.json", wave.row())

    async def status(self):
        return dict(at=time.time(), pid=os.getpid(), up=round(time.time() - self.up), cap_usd=self.cap, spent_usd=round(self.spent, 4), limit=self.limit,
                    tokens_in=self.tokens[0], tokens_out=self.tokens[1], answers=self.tokens[2], machine=await self.machine.read(), lanes={k: x.state for k, x in self.lanes.items()},
                    card=dict(state=self.card.state, texts=self.card.texts, seconds=round(self.card.seconds, 2)),
                    pools={t: dict(size=p.size, ready=p.idle.qsize(), busy=p.busy, waiting=p.waiting, middle_seconds=round(statistics.median(p.times), 2) if p.times else None)
                           for t, p in self.pools.items()}, waves=[w.row() for w in list(self.waves.values())[-12:]])

    async def run(self):
        for d in ("in", "waves", "empty"):
            (self.home / d).mkdir(parents=True, exist_ok=True)
        old = [int(m[1]) for p in (self.home / "waves").iterdir() if (m := re.match(r"w(\d+)", p.name))]
        self.number = max(old, default=0)
        filling = [asyncio.ensure_future(self.card.up())] + [asyncio.ensure_future(p.fill()) for p in reversed(self.pools.values())]
        tick = 0
        try:
            while True:
                for f in sorted((self.home / "in").glob("*.json")):
                    job = get(f)
                    f.unlink(missing_ok=True)
                    if not job:
                        continue
                    self.last = time.time()
                    if job.get("stop") == "all":
                        return
                    if job.get("stop"):
                        for wid, t in self.tasks.items():
                            if wid == job["stop"].split(".")[0]:
                                t.cancel()
                        continue
                    self.number += 1
                    wid = f"w{self.number}"
                    self.tasks[wid] = asyncio.ensure_future(self.lane(wid, job))
                    put(self.home / "in" / (f.stem + ".id"), wid)
                if tick % 10 == 0:
                    put(self.home / "status.json", await self.status())
                if any(not t.done() for t in self.tasks.values()):
                    self.last = time.time()
                elif time.time() - self.last > self.idle:
                    return
                tick += 1
                await asyncio.sleep(0.05)
        finally:
            for t in [*filling, *self.tasks.values()]:
                t.cancel()
            for w in self.workers:
                w.kill()
            await asyncio.gather(*(x.tool("close", x.dir) for x in self.lanes.values() if x.mine), return_exceptions=True)
            put(self.home / "status.json", {**await self.status(), "pid": None})


# ---- the commands ---------------------------------------------------------------------------------------------------

def live(base):
    s = get(base / "status.json") if (base / "status.json").is_file() else None
    return s if s and s.get("pid") and time.time() - s["at"] < 45 else None      # a full engine can be seconds late


def start(a):
    base = home(a)
    if s := live(base):
        return s
    if not shutil.which("claude"):
        sys.exit("engine: Claude Code (claude) is not on PATH")
    base.mkdir(parents=True, exist_ok=True)
    if os.name != "nt":
        base.chmod(0o700)                       # it holds your material and your outputs
    for f in (base / "in").glob("*"):
        f.unlink()
    how = {"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    cmd = [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "serve", "--home", str(base), "--cap-usd", str(a.cap_usd), "--lanes", str(a.lanes), "--idle", str(a.idle)]
    if a.index_model:
        cmd += ["--index-model", str(Path(a.index_model).expanduser().resolve())]
    if a.wide:
        cmd += ["--wide", str(a.wide)]
    if a.careful:
        cmd.append("--careful")
    for n in a.pass_env or []:
        cmd += ["--pass-env", n]
    with open(base / "engine.log", "ab") as log:
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=log, **how)
    for _ in range(150):
        time.sleep(0.1)
        if s := live(base):
            return s
        if p.poll() is not None:
            break
    print(f"engine: it did not start. The end of {base / 'engine.log'}:\n" + (base / "engine.log").read_text(encoding="utf-8", errors="replace")[-800:], file=sys.stderr)
    sys.exit(4)


def send(base, job, wait=True):
    name = f"{time.time_ns()}"
    put(base / "in" / f"{name}.json", job)
    for _ in range(100 if wait else 0):
        f = base / "in" / f"{name}.id"
        if f.is_file():
            wid = f.read_text()
            f.unlink(missing_ok=True)
            return wid
        time.sleep(0.05)
    return None


def fire(a):
    goal = Path(a.goal[1:]).read_text(encoding="utf-8-sig") if a.goal.startswith("@") else a.goal
    shape = [int(x) for x in a.shape.split(",")]
    if len(shape) != 4 or min(shape) < 0 or not 0 < shape[0] <= 5000 or max(shape[1:]) > 100:
        sys.exit("engine: --shape is four numbers, haiku,sonnet,opus,fable, such as 30,8,3,1")
    if a.root and not Path(a.root).is_dir():
        sys.exit(f"engine: no such folder: {a.root}")
    if a.files and not a.root:
        sys.exit("engine: --files needs --root")
    if a.loop == 0 and not a.root:
        sys.exit("engine: --loop 0 runs until the project is covered, so it needs --root. Give a number of waves")
    start(a)
    base = home(a)
    wid = send(base, dict(goal=goal.strip(), root=str(Path(a.root).resolve()) if a.root else None, files=a.files, run=a.run, shape=shape, want=a.want,
                          loop=a.loop, lines=a.lines, timeout=a.timeout, slice=a.slice))
    if not wid:
        sys.exit("engine: it did not take the wave. See engine.py watch --once")
    if not a.wait:
        print(f"{wid} is running. engine.py show {wid}")
        return 0
    first = wid if a.loop == 1 else f"{wid}.1"
    while True:
        s = live(base)
        mine = [w for w in (s or {}).get("waves", []) if w["id"].split(".")[0] == wid]
        if not s or mine and all(w["state"] not in ("gather", "running") for w in mine) and (base / "waves" / first / "wave.json").is_file():
            time.sleep(0.6)
            s = live(base)
            if not s or all(w["state"] not in ("gather", "running") for w in s["waves"] if w["id"].split(".")[0] == wid):
                return show(a, wid)
        time.sleep(0.1)


def show(a, wid=None):
    base = home(a) / "waves"
    every = sorted((p for p in base.glob("w*") if (p / "wave.json").is_file()), key=lambda p: [int(x) for x in re.findall(r"\d+", p.name)]) if base.is_dir() else []
    wid = wid or a.wave or (every[-1].name.split(".")[0] if every else None)
    mine = [p for p in every if p.name == wid or p.name.startswith(f"{wid}.")]
    if not mine:
        print(f"engine: {wid or 'nothing'} is not finished. See engine.py watch --once", file=sys.stderr)
        return 1
    n = cost = 0
    took = []
    for p in mine:
        w = get(p / "wave.json")
        cost += w["cost"]
        took.append(w["seconds"])
        for x in get(p / "outputs.json", []):
            n += 1
            print(f"{n}. {x['where']}\n{x['text']}\n")
        if w["state"] != "done":
            print(f"({w['id']}: {w['state']})\n")
    print(f"{wid}: {n} output(s), {len(mine)} wave(s), {statistics.median(took):.1f} s a wave, US${cost:.3f}" + (f", {w['covered']}" if w.get("covered") else ""))
    return 0 if n else 1


def watch(a):
    while True:
        s = live(home(a))
        if not s:
            print("the engine is not up")
            return 3
        if a.json:
            print(json.dumps(s))
            return 0
        m, out = s["machine"], []
        out.append(f"up {s['up'] // 60}m{s['up'] % 60:02d}s   US${s['spent_usd']:.3f} of {s['cap_usd']:.2f}   {s['answers']} answers   {s['tokens_in']:,} tokens in, {s['tokens_out']:,} out")
        bits = [f"cpu {m['cpu']}%" if "cpu" in m else "", f"memory free {m['free_mb'] / 1024:.1f} GB" if m.get("free_mb") else "",
                f"disk {m['disk_read_mb_s']} MB/s read, {m['disk_write_mb_s']} written" if "disk_read_mb_s" in m else "",
                f"graphics card {m['gpu']['load']}%, {m['gpu']['used_mb']} MB" if m.get("gpu") else ""]
        out.append("   ".join(b for b in bits if b))
        if s["limit"]:
            out.append(f"STOPPED BY A USAGE LIMIT: {s['limit']}")
        c = s["card"]
        out.append(f"meaning gate {c['state']}" + (f", {c['texts']} outputs compared in {c['seconds']} s" if c["texts"] else ""))
        out += [f"lane {k}: {x}" for k, x in s["lanes"].items()]
        out.append("\nworkers   ready  busy  queue   middle answer")
        for t, p in s["pools"].items():
            out.append(f"{t:<8} {p['ready']:>4}/{p['size']:<3}{p['busy']:>4} {p['waiting']:>6}   {str(p['middle_seconds']) + ' s' if p['middle_seconds'] else '-'}")
        out.append("\nwave      time     cost    haiku  sonnet  opus  fable  out  pack    queue")
        for w in s["waves"]:
            t = w["tiers"]
            out.append(f"{w['id']:<8}{w['seconds']:>6.1f} s  {w['cost']:.3f}  " + "  ".join(f"{t[x]['back']:>2}/{t[x]['sent']:<3}" for x in TIERS) + f"  {w['outputs']:>2}  {w['gather_seconds']:.2f} s  {w['longest_queue']:.2f} s  {w['state'][:30]}  {w['goal'][:50]}")
        text = "\n".join(out)
        if a.once:
            print(text)
            return 0
        print("\033[H\033[2J" + text, flush=True)
        time.sleep(0.5)


def stop(a):
    base = home(a)
    if not live(base):
        print("the engine is not up")
        return 3
    send(base, {"stop": a.wave or "all"}, wait=False)
    print(f"stopping {a.wave or 'the engine'}")
    return 0


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog="engine.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    subs = ap.add_subparsers(dest="verb", required=True)
    v = {n: subs.add_parser(n, help=h) for n, h in (("fire", "send one wave, or a loop of them"), ("show", "the finished outputs"), ("watch", "what is happening now"),
                                                    ("stop", "stop a wave or the engine"), ("up", "load the workers before you need them"), ("serve", argparse.SUPPRESS))}
    for p in v.values():
        p.add_argument("--home", metavar="DIR", help="the engine's folder (default ~/.frontier/engine)")
    for n in ("fire", "up", "serve"):
        v[n].add_argument("--cap-usd", type=float, default=5.0, help="the most the engine may spend while it is up. Set when it starts (default 5)")
        v[n].add_argument("--lanes", type=int, default=1, help="how many waves' worth of workers to keep loaded (default 1)")
        v[n].add_argument("--idle", type=float, default=30, help="minutes with nothing to do before it stops (default 30)")
        v[n].add_argument("--index-model", metavar="DIR", help="the search model for the held lane (default: Prefetch's own)")
        v[n].add_argument("--wide", type=int, metavar="N", help="keep this many haikus loaded, or as many as memory holds, at 90 MB each")
        v[n].add_argument("--careful", action="store_true", help="let the workers think as long as they like. Slower, about 3 times")
        v[n].add_argument("--pass-env", action="append", metavar="NAME", help="also pass this variable to the workers")
    f = v["fire"]
    f.add_argument("goal", help="what you want, in plain words, or @FILE")
    f.add_argument("--root", help="the project the wave is about. Leave it out for ideas and writing")
    f.add_argument("--files", nargs="+", metavar="PATTERN", help="only these files or folders, such as src/ '*.py'")
    f.add_argument("--run", action="append", metavar="COMMAND", help="run this read-only command first and hand its output to the workers. Can be repeated")
    f.add_argument("--want", type=int, default=10, help="outputs at the end (default 10)")
    f.add_argument("--lines", type=int, default=4, help="the longest one output may be, in lines (default 4)")
    f.add_argument("--shape", default=",".join(map(str, SHAPE)), help="haiku,sonnet,opus,fable (default 30,8,3,1). 0 leaves a model out")
    f.add_argument("--slice", type=int, metavar="LINES", help=f"lines of a file one haiku sees (default {SLICE_LINES}). Go wide and tiny: --shape 1000,30,4,1 --slice 15")
    f.add_argument("--loop", type=int, default=1, help="how many waves. 0 goes on until every slice of the project was read")
    f.add_argument("--timeout", type=float, default=60, help="seconds one worker may take (default 60)")
    f.add_argument("--wait", action="store_true", help="wait and print the outputs")
    v["show"].add_argument("wave", nargs="?")
    v["stop"].add_argument("wave", nargs="?")
    v["watch"].add_argument("--once", action="store_true")
    v["watch"].add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.verb == "serve":
        async def serve():
            await Engine(a).run()
        asyncio.run(serve())
        return 0
    if a.verb == "up":
        s = start(a)
        print(f"up, with {sum(p['size'] for p in s['pools'].values())} workers loading")
        return 0
    return {"fire": fire, "show": show, "watch": watch, "stop": stop}[a.verb](a)


if __name__ == "__main__":
    sys.exit(main())
