# Number 6574, as it was. Kept to read, not to run. Names and paths taken out.
#!/usr/bin/env python3
"""Read-only batch operations with one Python interpreter per shard.

    python worker.py --jobs 4 --manifest batch.json
    python worker.py --jobs 2 --manifest batch.json --shard 0/3

Each manifest has a "tasks" array. Every task needs a unique string "id", a
"path" (relative to the manifest or absolute), and an "op". Supported ops:

    sha256      Hexadecimal SHA-256 of the original bytes.
    zlib        Byte count and SHA-256 of a level-6 zlib stream.
    text        Complete UTF-8 text, preserving the original line endings.
    search      Lines containing the case-sensitive literal "query".
    json_fields Present members of a UTF-8 JSON object selected by "fields".

The single-task form takes one task object as a JSON command-line argument:
    python worker.py --single '{"id":"a","op":"sha256","path":"example.txt"}'

Results are a JSON array sorted by id, including single-task and sharded
runs. Merge shards by id to recover the same ordering. A task failure has an
"error" string and exits the worker with status 1 after other tasks finish.
Invalid arguments or a malformed manifest exit with status 2.
"""
import argparse
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import zlib


MAX_JOBS = 32
CHUNK = 1024 * 1024


def number_of_jobs(value):
    count = int(value)
    if not 1 <= count <= MAX_JOBS:
        raise argparse.ArgumentTypeError(f"jobs must be between 1 and {MAX_JOBS}")
    return count


def parse_shard(value):
    try:
        index, count = map(int, value.split("/"))
    except ValueError:
        raise argparse.ArgumentTypeError("shard must be a zero-based INDEX/COUNT") from None
    if not 0 <= index < count:
        raise argparse.ArgumentTypeError("shard index must satisfy 0 <= INDEX < COUNT")
    return index, count


def load_tasks(args):
    if args.manifest is None:
        tasks = [json.loads(args.single)]
        base = Path.cwd()
    else:
        with args.manifest.open(encoding="utf-8-sig") as source:
            manifest = json.load(source)
        if not isinstance(manifest, dict) or not isinstance(manifest.get("tasks"), list):
            raise ValueError("manifest needs a tasks array")
        tasks = manifest["tasks"]
        base = args.manifest.absolute().parent

    ids = set()
    for task in tasks:
        if not isinstance(task, dict) or not isinstance(task.get("id"), str) or not task["id"]:
            raise ValueError("each task needs a nonempty string id")
        if task["id"] in ids:
            raise ValueError(f"duplicate task id: {task['id']}")
        ids.add(task["id"])
    # Divide the original manifest order first to keep the coordinator's partition stable.
    index, count = args.shard
    return sorted(tasks[index::count], key=lambda task: task["id"]), base


def invalid_constant(value):
    raise ValueError(f"invalid JSON number: {value}")


def digest_stream(source, compress):
    digest = hashlib.sha256()
    compressor = zlib.compressobj(level=6) if compress else None
    byte_count = 0
    for chunk in iter(lambda: source.read(CHUNK), b""):
        out = compressor.compress(chunk) if compress else chunk
        digest.update(out)
        byte_count += len(out)
    if not compress:
        return digest.hexdigest()
    tail = compressor.flush()
    digest.update(tail)
    return {"bytes": byte_count + len(tail), "sha256": digest.hexdigest()}


def read_operation(task, source):
    op = task.get("op")
    if op in ("sha256", "zlib"):
        return digest_stream(source, op == "zlib")
    if op == "text":
        return source.read().decode("utf-8")
    if op == "search":
        query = task.get("query")
        if not isinstance(query, str):
            raise ValueError("search requires a string query")
        matches = []
        text = io.TextIOWrapper(source, encoding="utf-8")
        try:
            # TextIOWrapper streams CR, LF and CRLF records. splitlines also
            # honors Unicode separators and preserves the original line numbers.
            number = 0
            for record in text:
                for line in record.splitlines():
                    number += 1
                    if query in line:
                        matches.append({"line": number, "text": line})
        finally:
            text.detach()  # The caller owns the underlying binary stream.
        return matches
    if op == "json_fields":
        fields = task.get("fields")
        if not isinstance(fields, list) or not all(isinstance(name, str) for name in fields):
            raise ValueError("json_fields requires an array of string fields")
        obj = json.loads(source.read().decode("utf-8-sig"), parse_constant=invalid_constant)
        if not isinstance(obj, dict):
            raise ValueError("json_fields requires a JSON object as input")
        result = {name: obj[name] for name in fields if name in obj}
        # Reject numeric overflow such as 1e999 before it can produce invalid stdout JSON.
        json.dumps(result, allow_nan=False)
        return result
    raise ValueError("unknown operation")


def run_task(task, base):
    try:
        name = task.get("path")
        if not isinstance(name, str) or not name:
            raise ValueError("task needs a nonempty path")
        file = base / name
        if not stat.S_ISREG(file.stat().st_mode):
            raise ValueError("path must be a regular file")
        # O_NONBLOCK also protects a Unix reader if a FIFO replaces the file between checks.
        flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NONBLOCK", 0)
        with os.fdopen(os.open(file, flags), "rb") as source:
            if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                raise ValueError("path must be a regular file")
            return {"id": task["id"], "ok": True, "result": read_operation(task, source)}
    except (OSError, ValueError, RecursionError) as error:
        return {"id": task["id"], "ok": False, "error": str(error)}


def ordered_results(tasks, base, jobs):
    if jobs == 1 or len(tasks) < 2:
        for task in tasks:
            yield run_task(task, base)
        return
    # Submit only a window of tasks. Completed text results cannot accumulate
    # for the entire manifest while an earlier large file is still running.
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        remaining = iter(tasks)
        pending = deque(pool.submit(run_task, next(remaining), base) for _ in range(min(jobs, len(tasks))))
        while pending:
            yield pending.popleft().result()
            task = next(remaining, None)
            if task is not None:
                pending.append(pool.submit(run_task, task, base))


def write_results(stream, tasks, base, jobs):
    """Return success only when every requested task produced a result."""
    status = 0
    stream.write("[")
    for i, result in enumerate(ordered_results(tasks, base, jobs)):
        if i:
            stream.write(",")
        stream.write(json.dumps(result, ensure_ascii=True, allow_nan=False, separators=(",", ":")))
        if not result["ok"]:
            status = 1
            if stream is not sys.stdout:
                print(f"{result['id']}: {result['error']}", file=sys.stderr)
    stream.write("]\n")
    return status


def publish_new(destination, tasks, base, jobs):
    """Expose a complete report under a new name, even if two publishers race."""
    if os.path.lexists(destination):
        raise FileExistsError(f"Output already exists: {destination}")
    fd, temporary = tempfile.mkstemp(dir=destination.parent, prefix=".boost-report-", suffix=".tmp")
    try:
        with os.fdopen(fd, mode="w", encoding="utf-8", newline="\n") as stage:
            status = write_results(stage, tasks, base, jobs)
            if status:
                return status
            stage.flush()
            os.fsync(stage.fileno())
        # Creating the final link is atomic and fails if another writer won.
        os.link(temporary, destination)
        return 0
    finally:
        os.unlink(temporary)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--manifest", type=Path)
    inputs.add_argument("--single")
    parser.add_argument("--jobs", type=number_of_jobs, default=1)
    parser.add_argument("--output", type=Path, metavar="NEW_REPORT",
                        help="publish a new JSON report only after all tasks succeed; requires hard-link support")
    parser.add_argument("--shard", type=parse_shard, default=(0, 1), metavar="INDEX/COUNT")
    args = parser.parse_args()
    try:
        tasks, base = load_tasks(args)
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))
    if args.output is None:
        return write_results(sys.stdout, tasks, base, args.jobs)
    try:
        return publish_new(args.output, tasks, base, args.jobs)
    except OSError as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
