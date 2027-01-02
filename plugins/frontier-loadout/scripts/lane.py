#!/usr/bin/env python3
"""A project held warm: indexed once, kept in memory, asked as often as you like.

  lane.py open PROJECT               index it (only what changed since last time) and hold it. Answers by words within seconds, and by meaning once that is worked out behind it
  lane.py ask PROJECT "plain words" "more words" ...     the places nearest to each, with their lines
  lane.py find PROJECT "exact text" ...                  every line it stands on
  lane.py read PROJECT src/a.py:20-80 src/b.py ...       those lines, from memory
  lane.py coverage PROJECT src/a.py src/b.py ...        whether each named file is searchable in the open lane
  lane.py status PROJECT             how far it is, while a big project is still loading
  lane.py close PROJECT
  lane.py setup .                    once for each computer: installs meaning search for its graphics card, and the small model it needs

The index is one SQLite file under ~/.frontier/lanes. Words are always searched. Meaning is searched too when onnxruntime, tokenizers and
numpy are installed and there is a model folder (model.onnx and tokenizer.json) in ~/.cache/prefetch, or --model names one. It runs on
the graphics card when there is one, lets go of it after 30 quiet seconds, and leaves it alone while a game or anything else keeps it busy. After 45 quiet minutes it closes. A changed file is read again at the next question. It never writes in PROJECT.
"""
import argparse
import hashlib
import json
import math
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

LINES, BIGGEST = 40, 1_000_000
FITS = 26_000                   # characters one tool call shows. More than that and the chat sees almost nothing of it
BESIDE = re.compile(r"(^|/)(tests?|__tests__|spec|evals|docs?|examples?|benchmarks?)/|(^|/)test_|[._](test|spec)\.|\.(md|rst|txt|ya?ml|toml|ini|cfg|json|lock|svg|csv)$", re.I)
HIDE = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}        # started from a run with no console, each program would open a window of its own
SKIP = re.compile(r"(^|/)(\.git|node_modules|__pycache__|\.venv|venv|dist|build)/|\.min\.|package-lock|(^|/)(\.env[^/]*|id_[a-z0-9]+|[^/]*\.(pem|key|pfx|p12))$", re.I)

PLAIN = set("""all and any app are ask bad big bit but can cant did does dont for fix get got had has her him his how its isnt job let lot man mate may new not now off old one our out put run say broken email mail message please send see set she the too try two use was way who why yes yet you about after again already also always ask asked another anything back because been before being best better both call change check code come could current does doing done down each else even every everything file files
fine first from function getting give going good have having here into issue just keep kind know last like line little look looking made make many maybe might more most much name need never next nothing only other over
part place please point problem project really right same seems should show some something start still stop stuff such sure take tell test than that their them then there these they thing things think this those though
through time told tried trying turn under until used using very want wants were what when where which while whole will with work working works would write wrong your
afternoon computer hour hours minute minutes month months morning people today tomorrow tonight week weekend weeks yesterday""".split())


def spoken(w):
    """A word as it stands in a line, whatever its ending. cap is not in escape."""
    w = next((w[:-len(e)] for e in ("ing", "ed", "es", "s", "e") if w.endswith(e) and len(w) - len(e) > 2), w)
    end = "[dt]" if re.search(r"(?:n|il)d$", w) else re.escape(w[-1])
    return re.compile(rf"(?<![a-z0-9]){re.escape(w[:-1])}{end}(?:{re.escape(w[-1])}?(?:e|es|s|ed|ing|er|ers))?(?![a-z0-9])")


def home(root):
    return Path.home() / ".frontier" / "lanes" / hashlib.sha256(str(Path(root).resolve()).encode()).hexdigest()[:12]


def listing(root):
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "-co", "--exclude-standard"], capture_output=True, **HIDE)
    names = r.stdout.decode("utf-8", "replace").split("\0") if r.returncode == 0 else [p.relative_to(root).as_posix() for p in Path(root).rglob("*") if p.is_file()]
    return [n for n in names if n and not SKIP.search(n)]


class Model:
    """Turns text into vectors, on the quickest device here."""

    def __init__(self, folder):
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer
        self.np, self.name = np, folder.name
        self.tok = Tokenizer.from_file(str(folder / "tokenizer.json"))
        if hasattr(self.tok, "no_padding"):
            self.tok.no_padding()
        else:                                   # tokenizers 1.0
            self.tok.padding = None
            self.tok = self.tok.compile()
        self.ort, self.file = ort, str(next(folder.rglob("model.onnx")))
        self.pick()

    def pick(self):
        ort, file, best, have = self.ort, self.file, None, self.ort.get_available_providers()
        tries = [("cpu", ["CPUExecutionProvider"])] + ([("cuda", ["CUDAExecutionProvider", "CPUExecutionProvider"])] if "CUDAExecutionProvider" in have else [])
        tries += [(f"dml:{i}", [("DmlExecutionProvider", {"device_id": i}), "CPUExecutionProvider"]) for i in range(2) if "DmlExecutionProvider" in have]
        self.passed = time.time() if len(tries) > 1 and busy() else 0          # the card was at work on something else, so it was left alone
        if self.passed:
            tries = tries[:1]
        for device, providers in tries:
            try:
                self.run = ort.InferenceSession(file, providers=providers)
                if device != "cpu" and self.run.get_providers()[0] == "CPUExecutionProvider":
                    continue
                self.embed(["warm up " * 60] * 16)
                t = time.time()
                self.embed(["a line of code " * 60] * 16)
                if not best or time.time() - t < best[0]:
                    best = time.time() - t, device, self.run
            except Exception:
                continue
        _, self.device, self.run = best
        self.open, self.used = lambda: ort.InferenceSession(file, providers=dict(tries)[self.device]), time.time()

    def again(self):
        """One busy moment does not leave a whole project to the processor: a minute on, the card is looked at again."""
        if self.passed and time.time() - self.passed > 60:
            self.passed = time.time()
            if not busy():
                self.pick()

    def rest(self):
        """Give the graphics card, or the memory, back. The next question loads it again."""
        if self.run and time.time() - self.used > 30:
            self.run = None

    def embed(self, texts):
        self.run, self.used = self.run or self.open(), time.time()
        np, ids = self.np, [e.ids[:256] for e in self.tok.encode_batch([t[:4000] for t in texts])]
        out, order = None, sorted(range(len(ids)), key=lambda i: len(ids[i]))
        for s in range(0, len(order), 32):
            part = order[s:s + 32]
            wide = max(len(ids[i]) for i in part)
            a, m = np.zeros((len(part), wide), np.int64), np.zeros((len(part), wide), np.int64)
            for r, i in enumerate(part):
                a[r, :len(ids[i])], m[r, :len(ids[i])] = ids[i], 1
            feed = {"input_ids": a, "attention_mask": m, "token_type_ids": np.zeros_like(a)}
            h = self.run.run(None, {k.name: feed[k.name] for k in self.run.get_inputs()})[0]
            v = h[:, 0] if "bge" in self.name else (h * m[:, :, None]).sum(1) / m.sum(1)[:, None]
            v = v / np.linalg.norm(v, axis=1, keepdims=True)
            out = np.zeros((len(ids), v.shape[1]), np.float32) if out is None else out
            out[part] = v
        return out


class Held:
    def __init__(self, root, model, step=lambda x: None, ready=lambda x: None):
        import sqlite3
        self.step, self.ready, self.vecs, self.busy, self.late = step, ready, [], True, False
        step("reading the files")
        self.root, self.dir, self.models, self.why = Path(root).resolve(), home(root), [], "words only"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.disk, self.db = sqlite3.connect(self.dir / "lane.db", check_same_thread=False), sqlite3.connect(":memory:", check_same_thread=False)
        self.disk.backup(self.db)               # off the drive once, then every question is answered from RAM
        self.db.executescript("create table if not exists files(path text primary key, stamp text);"
                              "create table if not exists chunks(id integer primary key, path text, first int, text text, same text);"
                              "create table if not exists vecs(same text, model text, vec blob, primary key(same, model)) without rowid;"
                              "create index if not exists by_path on chunks(path); create virtual table if not exists words using fts5(text, tokenize='porter unicode61');")
        self.checked, self.model = 0, model
        self.refresh()
        self.busy = False

    def load(self, model):
        self.step("getting the search model ready")
        places = [Path(model)] if model else [p for p in sorted((Path.home() / ".cache" / "prefetch").glob("*")) if (p / "tokenizer.json").is_file() and any(p.rglob("model.onnx"))]
        for folder in places[:2]:               # two models find more than either alone
            try:
                self.models.append(Model(folder))
            except Exception as e:
                self.why = f"words only ({type(e).__name__}: {e})"[:150]
        self.named()

    def named(self):
        if self.models:
            self.why = "words and meaning, " + " and ".join(m.name for m in self.models) + f" on {self.models[0].device}"

    def refresh(self):
        from concurrent.futures import ThreadPoolExecutor
        began, now, oversized = time.time(), {}, {}
        for n in listing(self.root):
            try:
                s = (self.root / n).stat()
                if s.st_size <= BIGGEST:
                    now[n] = f"{s.st_mtime_ns}:{s.st_size}"
                else:
                    oversized[n] = s.st_size
            except OSError:
                pass
        took = time.time() - began
        self.gap = 0 if took < 0.5 else min(5, 5 * took)        # looked over before every question, unless it is huge: then every few seconds
        old = dict(self.db.execute("select path, stamp from files"))
        for n in [n for n in old if now.get(n) != old[n]]:
            self.drop(n)
        new = [n for n in now if now[n] != old.get(n)]

        def load(n):
            try:
                with (self.root / n).open("rb") as f:
                    data = f.read(BIGGEST + 1)
                    if len(data) > BIGGEST:
                        # A file can grow after the inventory stat.
                        return None, max(len(data), os.fstat(f.fileno()).st_size)
                    return data, None
            except OSError:
                return None, None
        with ThreadPoolExecutor(16) as pool:            # a solid-state drive is quickest with many readers at once
            for n, (data, size) in zip(new, pool.map(load, new)):
                if data is None:
                    if size is not None:
                        oversized[n] = size
                    del now[n]  # A failed read has no stamp, so the next scan can try it again.
                else:
                    self.add(n, data, now[n])
        self.db.commit()
        self.oversized = oversized
        self.files, self.count, self.ram = len(now), self.db.execute("select count(*) from chunks").fetchone()[0], 0
        if self.busy:
            self.db.backup(self.disk)
            self.ready(self)                            # it answers by words from here, while the model is loaded and the meaning worked out behind it
            self.load(self.model)
        saved, wrote = time.time(), False
        for m in self.models:                           # a text is worked out once, wherever it stands and however often it moves
            todo = self.db.execute("select same, min(path), text from chunks where same not in (select same from vecs where model=?) group by same", (m.name,)).fetchall()
            for s in range(0, len(todo), 512):
                part, wrote = todo[s:s + 512], True
                if self.busy:                           # only while words are answering. Later it would hold up a question
                    m.again()
                self.step(f"{len(now)} files in memory, meaning {s:,} of {len(todo):,} pieces")
                self.db.executemany("insert or replace into vecs values(?,?,?)", [(r[0], m.name, v.tobytes()) for r, v in zip(part, m.embed([f"{p}\n{t}" for _, p, t in part]))])
                self.db.commit()
                if time.time() - saved > 30:            # stopped half way, it goes on from here next time
                    self.db.backup(self.disk)
                    saved = time.time()
        self.named()
        if wrote or now != old and not self.busy:       # the first load was saved above. Saving it twice kept the first questions waiting
            self.db.backup(self.disk)
        if self.models and (wrote or now != old or not self.vecs):
            np, self.ids = self.models[0].np, [r[0] for r in self.db.execute("select id from chunks order by id")]
            self.vecs = [np.frombuffer(b"".join(r[0] for r in self.db.execute("select v.vec from chunks c join vecs v on v.same = c.same and v.model = ? order by c.id", (m.name,))), np.float32).reshape(len(self.ids), -1)
                         if self.ids else None for m in self.models]
        self.ram = (self.db.execute("pragma page_count").fetchone()[0] * self.db.execute("pragma page_size").fetchone()[0] + sum(v.nbytes for v in self.vecs if v is not None)) / 1e6
        self.files, self.count, self.checked = len(now), self.db.execute("select count(*) from chunks").fetchone()[0], time.time()

    def drop(self, n):
        self.db.execute("delete from words where rowid in (select id from chunks where path=?)", (n,))
        self.db.execute("delete from chunks where path=?", (n,))
        self.db.execute("delete from files where path=?", (n,))

    def add(self, n, data, stamp):
        rows = [] if b"\0" in data[:4000] else data.decode("utf-8", "replace").split("\n")
        for i in range(0, len(rows), LINES):
            text = "\n".join(rows[i:i + LINES])
            if text.strip():
                at = self.db.execute("insert into chunks(path, first, text, same) values(?,?,?,?)", (n, i + 1, text, hashlib.sha256(text.encode()).hexdigest()[:24])).lastrowid
                self.db.execute("insert into words(rowid, text) values(?,?)", (at, n.replace("/", " ").replace("_", " ") + "\n" + text.replace("_", " ")))
        self.db.execute("insert or replace into files values(?,?)", (n, stamp))

    def ask(self, words, n):
        if not self.busy and time.time() - self.checked > self.gap:
            self.refresh()
        row = lambda i: self.db.execute("select path, first, text, same from chunks where id=?", (i,)).fetchone()  # noqa: E731
        score, terms = {}, " OR ".join(f'"{w}"' for w in dict.fromkeys(re.findall(r"\w{3,}", words.replace("_", " "))))
        orders = [[i for i, in self.db.execute("select rowid from words where words match ? order by rank limit 400", (terms,))]] if terms else []
        for m, v in [] if self.busy else zip(self.models, self.vecs):
            if v is not None:
                orders.append([self.ids[k] for k in m.np.argsort(-(v @ m.embed([words])[0]))[:400]])
        code = not re.search(r"(?i)\b(tests?|docs?|readme|changelog|guide|config|notes?|reports?)\b", words)
        for order in orders:            # the code itself is ranked first. What stands beside it comes after, unless it was asked for
            if code:
                order = sorted(order, key=lambda i: bool(BESIDE.search(row(i)[0])))
            for rank, i in enumerate(order[:60]):
                score[i] = score.get(i, 0) + 1 / (30 + rank)
        row = {i: row(i) for i in score}
        out, seen = [], set()
        for i in sorted(score, key=lambda i: -score[i]):
            if row[i][3] not in seen:                   # the same lines in another file are shown once
                seen.add(row[i][3])
                out.append(row[i][:3])
        return out[:n]

    def ours(self, w, part):
        """Is this a name the project gives to something, or one of its files? GitHub and example.com are in many a project, and are neither."""
        if "." in w:
            return self.db.execute("select 1 from files where lower(path) = ? or substr(lower(path), ?) = ?", (w.lower(), -len(w) - 1, "/" + w.lower())).fetchone()
        given = re.compile(rf"\b(?:def|class|function|const|let|var|type|interface|enum|struct|fn|func)\s+{w}\b|\b{w}(?:\(|\s*=(?!=)|:\s*(?:async\b|function\b|\())")
        return any(given.search(t) and not BESIDE.search(p) for p, t in self.db.execute("select c.path, c.text from words join chunks c on c.id = words.rowid where words match ? limit 200", (f'"{part}"',)))

    def near(self, said, n=3, least=0.0):
        """The places a message is about, each with how strong the match is. Often none. By words only, so it never waits for the graphics card.
        The strength is how much of what the message says stands within five lines, where a rare word says more than a common one, and one the project
        does not know counts against it. A name from the code is enough by itself. 1.0 is all of it, and nothing under least comes back.
        A hook asks this and cannot wait, so a huge project is answered from memory first and looked over again afterwards."""
        self.late = not self.busy and time.time() - self.checked > self.gap
        if self.late and not self.gap:
            self.refresh()
            self.late = False
        rare, names = {}, set()
        for w in list(dict.fromkeys(re.findall(r"[A-Za-z_][\w-]*\.[a-z]{1,4}\b|[A-Za-z_]\w{2,}", said)))[:60]:
            part = " ".join(re.split(r"[\W_]+", w.lower())).strip()
            if part and not {w.lower(), w.lower().removesuffix("s")} & PLAIN:
                more = f' OR "{part[:-1]}t"' if re.search(r"(?:n|il)d$", part) else ""              # spend and spent, build and built
                hits = self.db.execute("select count(*) from words where words match ?", (f'"{part}"{more}',)).fetchone()[0]
                rare[part] = math.log((self.count + 1) / (min(hits, self.count) + 1)), hits, more
                if hits and (re.search(r"\w_\w", w) or re.search(r"[a-z][A-Z]|\.", w) and self.ours(w, part)):
                    names.add(part)
        known = {w for w in rare if rare[w][1]}
        if not names and (len(known) < 2 or len(rare) < 3 and not re.match(r"(?i)\W*(?:where|which)\b", said)):
            return []
        rows = self.db.execute("select c.path, c.first, c.text from words join chunks c on c.id = words.rowid where words match ? order by rank limit 60",
                               (" OR ".join(f'"{w}"{rare[w][2]}' for w in known),)).fetchall()
        whole, looks, found = sum(r[0] for r in rare.values()) or 1, {w: spoken(w) for w in known}, []
        asked = re.search(r"(?i)\b(tests?|docs?|readme|changelog|plans?|notes?|pages?)\b", said)
        both = lambda t: f"{re.sub(r'(?<=[a-z])(?=[A-Z])|[_/.-]', ' ', t)} | {t}".lower()           # lateFee is found by late fee, and by its own name  # noqa: E731
        for p, f, t in rows:
            if not asked and re.search(r"(?i)(^|/)docs?/", p):         # a plan or a note may repeat a message word for word, and still not be what it is about
                continue
            path, lines = {w for w in known if looks[w].search(both(p))}, t.split("\n")
            on = [{w for w in known if looks[w].search(x)} for x in map(both, lines)]
            here = lambda i: path.union(*on[max(0, i - 2):i + 3])  # noqa: E731
            at = max(range(len(lines)), key=lambda i: (sum(rare[w][0] for w in here(i)), sum(rare[w][0] for w in on[i])))
            got = here(at)
            share = 1.0 if got & names else 0 if len(got) < 2 else sum(rare[w][0] for w in got) / whole * (1 if len(got) > 2 else 0.8) * (1 if asked or not BESIDE.search(p) else 0.8)
            defined = any(re.search(rf"(?i)\b(def|class|function)\s+{w.replace(' ', '_')}\b", t) for w in got & names)
            top = max(0, at - 6)
            found.append((p, f + top, "\n".join(lines[top:top + 14]), round(share, 2), defined, sum(rare[w][0] for w in got)))
        out = [r[:4] for r in sorted(found, key=lambda r: (not asked and bool(BESIDE.search(r[0])), -r[3], not r[4], -r[5])) if r[3] >= least][:n]
        if self.late:                   # a file changed since the last look is shown as it is now, straight off the drive
            fresh = [(p, self.read(f"{p}:{f}-{f + 13}"), how) for p, f, _, how in out]
            out = [(p, rows[0][1], "\n".join(r[2] for r in rows), how) for p, rows, how in fresh if rows and rows[0][1]]
        return out

    def find(self, text):
        """Every line that holds this text."""
        if not self.busy:
            self.refresh()
        low = text.lower()
        return [(p, f + i, t[:300]) for p, f, x in self.db.execute("select path, first, text from chunks where instr(lower(text), ?) order by path, first", (low,)) for i, t in enumerate(x.split("\n")) if low in t.lower()]

    def coverage(self, paths):
        if not self.busy:
            # The requested coverage is a readback of the current inventory.
            self.refresh()
        rows = []
        for path in paths:
            name = Path(path).as_posix()
            if name in self.oversized:
                rows.append({"path": path, "state": "excluded-by-size", "bytes": self.oversized[name], "limit_bytes": BIGGEST})
                continue
            listed, searchable = self.db.execute(
                "select exists(select 1 from files where path=?), exists(select 1 from chunks where path=?)",
                (name, name),
            ).fetchone()
            state = "indexed" if searchable else "no-searchable-text" if listed else "not-listed"
            rows.append({"path": path, "state": state})
        return rows

    def read(self, where):
        m = re.match(r"(.+?)(?::(\d+)(?:-(\d+))?)?$", where)
        s, have = (self.root / m[1]).stat() if (self.root / m[1]).is_file() else None, self.db.execute("select stamp from files where path=?", (m[1],)).fetchone()
        if have and not s:
            return [(m[1], 0, "this file is gone")]
        new = not have and not SKIP.search(m[1]) and self.root in (self.root / m[1]).resolve().parents
        if s and (new or have and have[0] != f"{s.st_mtime_ns}:{s.st_size}"):       # only this file is looked at, not the project
            return [(m[1], i, t) for i, t in enumerate((self.root / m[1]).read_text(encoding="utf-8", errors="replace").split("\n"), 1) if int(m[2] or 1) <= i <= int(m[3] or m[2] or 10**9)]
        first, last = int(m[2] or 1), int(m[3] or m[2] or 10**9)
        return [(m[1], f + i, t) for f, x in self.db.execute("select first, text from chunks where path=? order by first", (m[1],)) for i, t in enumerate(x.split("\n")) if first <= f + i <= last]


def busy():
    """Is something else, such as a game, keeping an NVIDIA card at work?"""
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10, **({"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}))
        return max([int(x) for x in r.stdout.split() if x.isdigit()] or [0]) >= 40
    except (OSError, subprocess.TimeoutExpired):
        return False


def hold(a):
    """The door opens at once and the loading goes on behind it, so nobody starts a second one."""
    import secrets
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer
    key, began, held, broke = secrets.token_hex(16), time.time(), [], []

    def load():
        try:
            Held(a.project, a.model, step, held.append)
            said[0] = ""
        except Exception as e:
            broke.append(f"{type(e).__name__}: {e}")
    said, last = ["starting"], [time.time()]
    step = lambda x: said.__setitem__(0, x)  # noqa: E731

    class Door(BaseHTTPRequestHandler):
        def do_POST(self):
            b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if b.get("key") != key:
                return self.send_error(403)
            last[0] = time.time()
            h = held[0] if held else None
            if h is None:
                out = dict(broken=broke[0]) if broke else dict(loading=said[0], seconds=round(time.time() - began))
            else:
                out = h.ask(b["words"], b.get("n", 8)) if "words" in b else (dict(near=h.near(b["near"], least=b["least"])) if "least" in b else [r[:3] for r in h.near(b["near"], least=0.6)]) if "near" in b else h.find(b["find"]) if "find" in b else h.read(b["read"]) if "read" in b else h.coverage(b["coverage"]) if "coverage" in b else dict(
                    root=str(h.root), files=h.files, chunks=h.count, skipped_large=len(h.oversized), ram_mb=round(h.ram, 1),
                    search=f"words now. {said[0]}" if h.busy and said[0] else h.why, up=round(time.time() - began))
            data = json.dumps(out).encode()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(data)
            self.server.stop = "stop" in b or bool(broke)

        def log_message(self, *_):
            pass

    try:
        if post(a.project, deadline=time.monotonic() + 60):
            return                         # another holder already has the project
    except TimeoutError:
        return                             # a busy holder is not a stale registration

    server, live = HTTPServer(("127.0.0.1", 0), Door), home(a.project) / "live.json"
    server.stop = False
    live.write_text(json.dumps(dict(port=server.server_port, key=key, pid=os.getpid())))
    live.chmod(0o600)
    threading.Thread(target=load, daemon=True).start()
    server.timeout = 10
    while not server.stop and time.time() - last[0] < 2700:         # 45 quiet minutes and it goes home
        server.handle_request()
        if held and held[0].late:                   # the answer has gone, so now there is time to look over the project
            held[0].late = False
            try:
                held[0].refresh()
            except Exception as e:
                print(f"{type(e).__name__}: {e}", flush=True)
        for m in held[0].models if held and not held[0].busy else []:
            m.rest()
        if not live.is_file() or key not in live.read_text():       # another holder took over, so this one goes home
            return
    live.unlink(missing_ok=True)


def post(root, timeout=60, *, deadline=None, **body):
    """What the lane says, or None when it is not up. An open deadline can expire."""
    def remaining():
        left = deadline - time.monotonic()
        if left <= 0:
            raise TimeoutError
        return min(left, timeout)

    try:
        n = json.loads((home(root) / "live.json").read_text())
        data = json.dumps({**body, "key": n["key"]}).encode()
        with socket.create_connection(("127.0.0.1", n["port"]), timeout=timeout if deadline is None else remaining()) as s:
            if deadline is not None:
                s.settimeout(remaining())
            s.sendall(b"POST / HTTP/1.0\r\nContent-Length: %d\r\n\r\n" % len(data) + data)
            if deadline is None:
                reply = s.makefile("rb").read()
            else:
                chunks = []
                while True:
                    s.settimeout(remaining())
                    chunk = s.recv(4096)
                    if not chunk:
                        break
                    chunks.append(chunk)
                reply = b"".join(chunks)
        head, _, out = reply.partition(b"\r\n\r\n")
        return json.loads(out) if b" 200 " in head.split(b"\r\n")[0] else None
    except TimeoutError:
        if deadline is not None:
            raise
        return None
    except (OSError, ValueError, KeyError):
        return None


def open_lane(a):
    started = time.monotonic()
    wait = max(0, a.wait)
    end = started + wait

    def waiting(why):
        return {"loading": why, "seconds": round(time.monotonic() - started)}

    pending = "starting"
    try:
        state = post(a.project, deadline=end)
    except TimeoutError:
        if wait:
            return waiting("waiting for holder response")
        # A registration can be stale. Let the child check it without holding up the caller.
        state, pending = None, "checking holder"

    process = None
    if state is None:
        d = home(a.project)
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "log.txt", "w" if wait else "a") as log:
            how = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
            process = subprocess.Popen([sys.executable, "-B", os.path.abspath(__file__), "hold", str(Path(a.project).resolve()), *(["--model", a.model] if a.model else [])], stdin=subprocess.DEVNULL, stdout=log, stderr=log, cwd=d, **how)         # not from the project: Windows would not let that folder go

    while state is None or "loading" in state or a.whole and "words now" in state.get("search", ""):
        code = process.poll() if state is None and process is not None else None
        if code:
            return None
        left = end - time.monotonic()
        if left <= 0:
            break
        if code is None:
            time.sleep(min(left, 0.05 if state is None else 0.2))
        if time.monotonic() >= end:
            break
        try:
            state = post(a.project, deadline=end)
        except TimeoutError:
            return state if state is not None else waiting("waiting for holder response")
        if code == 0:  # A duplicate holder exits successfully after finding the other one.
            if state is None:
                return None
            process = None
    return state if state is not None else waiting(pending)


def card():
    """The graphics cards here, by name."""
    ask = ["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_VideoController).Name"] if os.name == "nt" else ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"]
    try:
        return [x.strip() for x in subprocess.run(ask, capture_output=True, text=True, timeout=30, **HIDE).stdout.splitlines() if x.strip()]
    except (OSError, subprocess.TimeoutExpired):
        return []


def setup():
    import urllib.request
    cards = card()
    kit = "onnxruntime-directml" if os.name == "nt" else "onnxruntime-gpu[cuda,cudnn]" if cards else "onnxruntime"
    print(f"graphics card: {', '.join(cards) or 'none found, so the processor does it'}\ninstalling {kit}, tokenizers, numpy", flush=True)
    if subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", kit, "tokenizers", "numpy"]).returncode:
        return 1
    to = Path.home() / ".cache" / "prefetch" / "bge-small-en-v1.5"
    to.mkdir(parents=True, exist_ok=True)
    for name, where in (("tokenizer.json", "tokenizer.json"), ("model.onnx", "onnx/model.onnx")):
        if not (to / name).is_file():
            print(f"fetching {name}", flush=True)
            urllib.request.urlretrieve(f"https://huggingface.co/BAAI/bge-small-en-v1.5/resolve/main/{where}", to / f"{name}.part")
            (to / f"{name}.part").rename(to / name)
    print(f"ready: {Model(to).device}. Close and open a lane to use it")
    return 0


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices=("open", "ask", "find", "read", "coverage", "status", "close", "setup", "hold"))
    ap.add_argument("project")
    ap.add_argument("words", nargs="*")
    ap.add_argument("--n", type=int, default=6, help="places to show (default 6)")
    ap.add_argument("--model", metavar="DIR")
    ap.add_argument("--whole", action="store_true", help="open: wait for the meaning too, not only the words")
    ap.add_argument("--wait", type=float, default=90, help="open: most seconds to wait for a big project (default 90). It goes on loading by itself after that")
    a = ap.parse_args()
    if a.do == "hold":
        return hold(a)
    if a.do == "setup":
        return setup()
    if not Path(a.project).is_dir():
        sys.exit(f"lane: no such folder: {a.project}")
    if a.do == "close":
        print("closed" if post(a.project, stop=True) is not None else "it was not open")
    elif a.do == "coverage":
        if not a.words:
            ap.error("coverage needs one or more project-relative paths")
        found = post(a.project, coverage=a.words)
        if not isinstance(found, list):
            if isinstance(found, dict):
                why = found.get("loading") or found.get("broken") or "reopen the lane with this version"
                sys.exit(f"lane: coverage unavailable ({why})")
            sys.exit("lane: not open. Run: lane.py open PROJECT")
        print(json.dumps(found, indent=2, ensure_ascii=False))
    elif a.do == "ask":
        for w in a.words:
            found = post(a.project, words=w, n=a.n)
            if isinstance(found, dict):
                sys.exit(f"lane: still loading ({found.get('loading') or found.get('broken')}). Ask again in a moment")
            if found is None:
                sys.exit("lane: not open. Run: lane.py open PROJECT")
            print(f"# {w}\n" if len(a.words) > 1 else "", end="")
            left = FITS // len(a.words)
            for path, first, text in found:
                piece = f"== {path}:{first}\n" + "\n".join(f"{first + i}  {t[:400]}" for i, t in enumerate(text.split("\n"))) + "\n"
                print(piece if len(piece) <= left else f"== {path}:{first}  (more here: lane.py read)")
                left -= len(piece) if len(piece) <= left else 0
    elif a.do in ("find", "read"):
        for w in a.words:
            found = post(a.project, **{a.do: w})
            if isinstance(found, dict):
                sys.exit(f"lane: still loading ({found.get('loading') or found.get('broken')}). Ask again in a moment")
            if found is None:
                sys.exit("lane: not open. Run: lane.py open PROJECT")
            exact = a.do == "read" and re.search(r":\d+(?:-\d+)?$", w)
            text = "\n".join(
                f"{p}:{n}  {t}" if a.do == "find" else f"{n}  {t if exact else t[:1000]}"
                for p, n, t in found
            ) or "nowhere"
            room = FITS // len(a.words)
            if len(text) > room:
                guidance = ("Ask for fewer lines or files, or save PATH:FIRST-LAST with pack.py --out and a larger --max"
                            if exact else "Ask for fewer at a time")
                text = text[:room].rpartition("\n")[0] + f"\n(cut here: {len(found)} lines in all. {guidance})"
            print(f"== {w}\n{text}\n")
    else:
        s = open_lane(a) if a.do == "open" else post(a.project)
        print(json.dumps(s, indent=1) if s else f"not open. {home(a.project) / 'log.txt'}")
        return 0 if s and "files" in s else 3 if s and "loading" in s else 1


if __name__ == "__main__":
    sys.exit(main())
