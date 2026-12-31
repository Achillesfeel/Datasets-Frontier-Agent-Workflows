#!/usr/bin/env python3
"""A project held warm: indexed once, kept in memory, asked as often as you like.

  lane.py open PROJECT               index it (only what changed since last time) and hold it. Comes back when it is ready
  lane.py ask PROJECT "plain words" "more words" ...     the places nearest to each, with their lines
  lane.py find PROJECT "exact text" ...                  every line it stands on
  lane.py read PROJECT src/a.py:20-80 src/b.py ...       those lines, from memory
  lane.py status PROJECT
  lane.py close PROJECT
  lane.py setup .                    once for each computer: installs meaning search for its graphics card, and the small model it needs

The index is one SQLite file under ~/.frontier/lanes. Words are always searched. Meaning is searched too when onnxruntime, tokenizers and
numpy are installed and there is a model folder (model.onnx and tokenizer.json) in ~/.cache/prefetch, or --model names one. It runs on
the graphics card when there is one, lets go of it after 30 quiet seconds, and leaves it alone while a game or anything else keeps it busy. A changed file is read again at the next question. It never writes in PROJECT.
"""
import argparse
import hashlib
import json
import os
import re
import secrets
import sqlite3
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

LINES, BIGGEST = 40, 1_000_000
SKIP = re.compile(r"(^|/)(\.git|node_modules|__pycache__|\.venv|venv|dist|build)/|\.min\.|package-lock|(^|/)(\.env[^/]*|id_[a-z0-9]+|[^/]*\.(pem|key|pfx|p12))$", re.I)


def home(root):
    return Path.home() / ".frontier" / "lanes" / hashlib.sha256(str(Path(root).resolve()).encode()).hexdigest()[:12]


def listing(root):
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "-co", "--exclude-standard"], capture_output=True)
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
        file, best = next(folder.rglob("model.onnx")), None
        have = ort.get_available_providers()
        tries = [("cpu", ["CPUExecutionProvider"])] + ([("cuda", ["CUDAExecutionProvider", "CPUExecutionProvider"])] if "CUDAExecutionProvider" in have else [])
        tries += [(f"dml:{i}", [("DmlExecutionProvider", {"device_id": i}), "CPUExecutionProvider"]) for i in range(2) if "DmlExecutionProvider" in have]
        if busy():
            tries = tries[:1]
        for device, providers in tries:
            try:
                self.run = ort.InferenceSession(str(file), providers=providers)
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
        self.open, self.used = lambda: ort.InferenceSession(str(file), providers=dict(tries)[self.device]), time.time()

    def rest(self):
        """Give the graphics card back. The next question takes a second to load it again."""
        if self.device != "cpu" and self.run and time.time() - self.used > 30:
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
    def __init__(self, root, model):
        self.root, self.dir, self.model, self.why = Path(root).resolve(), home(root), None, "words only"
        self.dir.mkdir(parents=True, exist_ok=True)
        folder = Path(model) if model else next((p for p in sorted((Path.home() / ".cache" / "prefetch").glob("*")) if (p / "tokenizer.json").is_file() and any(p.rglob("model.onnx"))), None)
        if folder:
            try:
                self.model = Model(folder)
                self.why = f"words and meaning, {self.model.name} on {self.model.device}"
            except Exception as e:
                self.why = f"words only ({type(e).__name__}: {e})"[:150]
        self.disk, self.db = sqlite3.connect(self.dir / "index.db"), sqlite3.connect(":memory:")
        self.disk.backup(self.db)               # off the drive once, then every question is answered from RAM
        self.db.executescript("create table if not exists files(path text primary key, stamp text);"
                              "create table if not exists chunks(id integer primary key, path text, first int, text text, model text, vec blob);"
                              "create index if not exists by_path on chunks(path); create virtual table if not exists words using fts5(text, tokenize='porter unicode61');")
        self.checked = 0
        self.refresh()

    def refresh(self):
        now = {}
        for n in listing(self.root):
            try:
                s = (self.root / n).stat()
                if s.st_size <= BIGGEST:
                    now[n] = f"{s.st_mtime_ns}:{s.st_size}"
            except OSError:
                pass
        old = dict(self.db.execute("select path, stamp from files"))
        for n in [n for n in old if now.get(n) != old[n]]:
            self.db.execute("delete from words where rowid in (select id from chunks where path=?)", (n,))
            self.db.execute("delete from chunks where path=?", (n,))
            self.db.execute("delete from files where path=?", (n,))
        new = [n for n in now if now[n] != old.get(n)]

        def load(n):
            try:
                return (self.root / n).read_bytes()
            except OSError:
                return b""
        with ThreadPoolExecutor(16) as pool:            # a solid-state drive is quickest with many readers at once
            loaded = pool.map(load, new)
        for n, data in zip(new, loaded):
            rows = [] if b"\0" in data[:4000] else data.decode("utf-8", "replace").split("\n")
            for i in range(0, len(rows), LINES):
                text = "\n".join(rows[i:i + LINES])
                if text.strip():
                    at = self.db.execute("insert into chunks(path, first, text) values(?,?,?)", (n, i + 1, text)).lastrowid
                    self.db.execute("insert into words(rowid, text) values(?,?)", (at, n.replace("/", " ").replace("_", " ") + "\n" + text.replace("_", " ")))
            self.db.execute("insert into files values(?,?)", (n, now[n]))
        self.db.commit()
        changed, todo = now != old, []
        if self.model:
            todo = self.db.execute("select id, path, text from chunks where model is not ?", (self.model.name,)).fetchall()
            once = {}                                   # the same text is worked out once
            for i, p, t in todo:
                once.setdefault(t, []).append((i, p, t))
            again, todo = [x[1:] for x in once.values() if len(x) > 1], [x[0] for x in once.values()]
            for s in range(0, len(todo), 512):
                part = todo[s:s + 512]
                self.db.executemany("update chunks set model=?, vec=? where id=?", [(self.model.name, v.tobytes(), r[0]) for r, v in zip(part, self.model.embed([f"{p}\n{t}" for _, p, t in part]))])
                self.db.commit()
            for same in again:
                i = once[same[0][2]][0][0]
                self.db.executemany("update chunks set model=?, vec=(select vec from chunks where id=?) where id=?", [(self.model.name, i, x[0]) for x in same])
            rows = self.db.execute("select id, vec from chunks where model=?", (self.model.name,)).fetchall()
            self.ids = [r[0] for r in rows]
            self.vecs = self.model.np.frombuffer(b"".join(r[1] for r in rows), self.model.np.float32).reshape(len(rows), -1) if rows else None
        if changed or todo:
            self.db.backup(self.disk)
        self.ram = (self.db.execute("pragma page_count").fetchone()[0] * self.db.execute("pragma page_size").fetchone()[0] + (self.vecs.nbytes if self.model and self.vecs is not None else 0)) / 1e6
        self.files, self.count, self.checked = len(now), self.db.execute("select count(*) from chunks").fetchone()[0], time.time()

    def ask(self, words, n):
        if time.time() - self.checked > 5:
            self.refresh()
        score, terms = {}, " OR ".join(f'"{w}"' for w in dict.fromkeys(re.findall(r"\w{3,}", words.replace("_", " "))))
        if terms:
            for rank, (i,) in enumerate(self.db.execute("select rowid from words where words match ? order by rank limit 60", (terms,))):
                score[i] = score.get(i, 0) + 1 / (30 + rank)
        if self.model and self.vecs is not None:
            near = self.vecs @ self.model.embed([words])[0]
            for rank, k in enumerate(self.model.np.argsort(-near)[:60]):
                score[self.ids[k]] = score.get(self.ids[k], 0) + 1 / (30 + rank)
        best = sorted(score, key=lambda i: -score[i])[:n]
        return [self.db.execute("select path, first, text from chunks where id=?", (i,)).fetchone() for i in best]


    def find(self, text):
        """Every line that holds this text."""
        if time.time() - self.checked > 5:
            self.refresh()
        low = text.lower()
        return [(p, f + i, t[:300]) for p, f, x in self.db.execute("select path, first, text from chunks where instr(lower(text), ?) order by path, first", (low,)) for i, t in enumerate(x.split("\n")) if low in t.lower()]

    def read(self, where):
        if time.time() - self.checked > 5:
            self.refresh()
        m = re.match(r"(.+?)(?::(\d+)(?:-(\d+))?)?$", where)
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
    held, key = Held(a.project, a.model), secrets.token_hex(16)

    class Door(BaseHTTPRequestHandler):
        def do_POST(self):
            b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if b.get("key") != key:
                return self.send_error(403)
            out = held.ask(b["words"], b.get("n", 8)) if "words" in b else held.find(b["find"]) if "find" in b else held.read(b["read"]) if "read" in b else dict(root=str(held.root), files=held.files, chunks=held.count, ram_mb=round(held.ram, 1), search=held.why, up=round(time.time() - began))
            data = json.dumps(out).encode()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(data)
            self.server.stop = "stop" in b

        def log_message(self, *_):
            pass
    began, server = time.time(), HTTPServer(("127.0.0.1", 0), Door)
    server.stop, live = False, held.dir / "live.json"
    live.write_text(json.dumps(dict(port=server.server_port, key=key, pid=os.getpid())))
    live.chmod(0o600)
    server.timeout = 10
    while not server.stop:
        server.handle_request()
        if held.model:
            held.model.rest()
    live.unlink(missing_ok=True)


def post(root, timeout=60, **body):
    """What the lane says, or None when it is not up."""
    try:
        n = json.loads((home(root) / "live.json").read_text())
        q = urllib.request.Request(f"http://127.0.0.1:{n['port']}/", json.dumps({**body, "key": n["key"]}).encode())
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(q, timeout=timeout) as r:
            return json.loads(r.read())
    except (OSError, ValueError, KeyError):
        return None


def card():
    """The graphics cards here, by name."""
    ask = ["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_VideoController).Name"] if os.name == "nt" else ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"]
    try:
        return [x.strip() for x in subprocess.run(ask, capture_output=True, text=True, timeout=30).stdout.splitlines() if x.strip()]
    except (OSError, subprocess.TimeoutExpired):
        return []


def setup():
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
    ap.add_argument("do", choices=("open", "ask", "find", "read", "status", "close", "setup", "hold"))
    ap.add_argument("project")
    ap.add_argument("words", nargs="*")
    ap.add_argument("--n", type=int, default=6, help="places to show (default 6)")
    ap.add_argument("--model", metavar="DIR")
    a = ap.parse_args()
    if a.do == "hold":
        return hold(a)
    if a.do == "setup":
        return setup()
    if a.do == "close":
        print("closed" if post(a.project, stop=True) is not None else "it was not open")
    elif a.do == "ask":
        for w in a.words:
            found = post(a.project, words=w, n=a.n)
            if found is None:
                sys.exit("lane: not open. Run: lane.py open PROJECT")
            print(f"# {w}\n" if len(a.words) > 1 else "", end="")
            for path, first, text in found:
                print(f"== {path}:{first}\n" + "\n".join(f"{first + i}  {t}" for i, t in enumerate(text.split("\n"))) + "\n")
    elif a.do in ("find", "read"):
        for w in a.words:
            found = post(a.project, **{a.do: w})
            if found is None:
                sys.exit("lane: not open. Run: lane.py open PROJECT")
            print(f"== {w}\n" + ("\n".join(f"{p}:{n}  {t}" if a.do == "find" else f"{n}  {t}" for p, n, t in found) or "nowhere") + "\n")
    else:
        if a.do == "open" and not post(a.project):
            d = home(a.project)
            d.mkdir(parents=True, exist_ok=True)
            with open(d / "log.txt", "w") as log:
                how = {"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
                p = subprocess.Popen([sys.executable, "-B", __file__, "hold", a.project, *(["--model", a.model] if a.model else [])], stdin=subprocess.DEVNULL, stdout=log, stderr=log, **how)
            while not post(a.project) and p.poll() is None:
                time.sleep(0.2)
        s = post(a.project)
        print(json.dumps(s, indent=1) if s else f"not open. {home(a.project) / 'log.txt'}")
        return 0 if s else 1


if __name__ == "__main__":
    sys.exit(main())
