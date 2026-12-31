"""List every open pull request of named owners or repositories in one table, read live from GitHub.

Each row gives draft or ready, GitHub's merge state, the checks as one word, the head commit and the title. It reads
only: prefetch.py beside this script is run as a child process with GET endpoints, on the existing gh login.

Checks, on the head commit, check runs and commit statuses together: red when one failed (any finished run that is not
success, neutral or skipped), else pending when one has not finished, else none when there are none, else green.
A merge state that GitHub has not worked out yet is asked for again a few times.

Exit 0: read and listed. A red or conflicted pull request is a row, not an exit code.
Exit 2: cannot decide. An argument was refused, the reader failed, or a reply it needs is missing or incomplete.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from packet import secret_path  # noqa: E402  (the one rule for secret-looking names)

READER = Path(__file__).resolve().with_name("prefetch.py")
BATCH = 100  # endpoints to one reader call: a Windows command line has a length limit
DEADLINE = 110  # prefetch.py's own default
TRIES, WAIT = 4, 5  # reads of a merge state GitHub still calls unknown, and seconds between them
PASSED = ("success", "neutral", "skipped")
OWNER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")  # an underscore: enterprise-managed accounts end in _SHORTCODE
NAME = re.compile(r"(?!\.\.?$)[A-Za-z0-9._-]+")
HEADER = ("repo", "number", "draft", "merge_state", "head", "checks", "title")


class CannotDecide(Exception):
    pass


def plain(text):
    """text on one line: control characters, which could move the cursor or split a row, become spaces."""
    return "".join(c if c.isprintable() else " " for c in text)


class Reader:
    """The one way to GitHub: prefetch.py as a child process, with an optional folder of saved replies."""

    def __init__(self, script=READER, deadline=DEADLINE, cache=None):
        self.script, self.deadline, self.cache = str(script), deadline, cache and Path(cache)
        self.saved_at = {}  # endpoint -> when it was read, for each reply taken from the cache

    def batch(self, endpoints):
        """The reader's rows ({path, ok, data, error ...}) for these endpoints, in order."""
        command = [sys.executable, "-I", "-B", self.script, "--paginate", "--max-bytes", "0",
                   "--deadline", f"{self.deadline:g}", *endpoints]
        try:
            run = subprocess.run(command, capture_output=True, stdin=subprocess.DEVNULL, timeout=self.deadline + 30,
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise CannotDecide(f"the reader failed: {type(exc).__name__}") from exc
        try:
            rows = json.loads(run.stdout.decode("utf-8"))
            whole = run.returncode in (0, 1) and [row["path"] for row in rows] == endpoints
        except (ValueError, TypeError, KeyError, RecursionError):
            whole = False
        if not whole:
            last = run.stderr.decode("utf-8", "replace").strip().splitlines()[-1:]
            raise CannotDecide(f"the reader failed (exit {run.returncode}): {plain(' '.join(last))[:300]}")
        return rows

    def saved(self, endpoint):
        return self.cache / (hashlib.sha256(endpoint.encode()).hexdigest() + ".json")

    def save(self, endpoint, data):
        """Written beside its name and then moved, so a stopped run leaves no half file and no link is followed."""
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        handle, part = tempfile.mkstemp(dir=self.cache, suffix=".part")
        try:
            with open(handle, "w", encoding="utf-8") as out:
                json.dump({"path": endpoint, "read_at": now, "data": data}, out)
            os.replace(part, self.saved(endpoint))
        except BaseException:
            os.unlink(part)
            raise

    def get(self, endpoints, fresh=False):
        """{endpoint: data}. Cannot decide when any came back as an error. fresh skips the saved replies."""
        out, ask = {}, []
        for path in dict.fromkeys(endpoints):
            try:
                if fresh or not self.cache:
                    raise KeyError
                row = json.loads(self.saved(path).read_text(encoding="utf-8"))
                if not isinstance(row["read_at"], str):
                    raise ValueError
                out[path], self.saved_at[path] = row["data"], plain(row["read_at"])
            except (OSError, ValueError, TypeError, KeyError, RecursionError):  # not saved, or damaged: ask GitHub
                ask.append(path)
                self.saved_at.pop(path, None)
        for start in range(0, len(ask), BATCH):
            failed = None
            for row in self.batch(ask[start:start + BATCH]):
                if not row.get("ok"):
                    failed = failed or row
                    continue
                out[row["path"]] = row.get("data")
                if self.cache:  # only a success is saved, so a failure is always asked again
                    self.save(row["path"], row.get("data"))
            if failed:
                raise CannotDecide(f"{failed['path']}: {plain(str(failed.get('error')))[:300]}")
        return out


def pages(data):
    """--paginate joins list pages into one list, and gives an object reply as a list with one object for each page."""
    return data if isinstance(data, list) else [data]


def pulls(reader, keys):
    """{(owner/name, number): the pull request}. An open one whose merge state is unknown is read again."""
    path = {key: f"repos/{key[0]}/pulls/{key[1]}" for key in keys}
    out, ask = {}, list(keys)
    for attempt in range(TRIES):
        if not ask:
            break
        if attempt:
            time.sleep(WAIT)
        data = reader.get([path[k] for k in ask], fresh=attempt > 0)
        out.update({k: pages(data[path[k]])[0] for k in ask})
        ask = [k for k in ask if out[k]["state"] == "open" and out[k]["mergeable_state"] == "unknown"]
    return out


def check_endpoints(repo, sha):
    base = f"repos/{repo}/commits/{sha}"
    return [base + "/check-runs?per_page=100", base + "/status"]


def checks_word(check_runs, status):
    """green, red, pending or none, from a check-runs reply and a combined status reply for one commit."""
    replies = pages(check_runs)
    runs = [run for reply in replies for run in reply["check_runs"]]
    if len(runs) < replies[0]["total_count"]:
        raise CannotDecide(f"only {len(runs)} of {replies[0]['total_count']} check runs were read")
    first = pages(status)[0]
    # GitHub calls a commit with no status at all pending: its state counts only when there is a status.
    state = first["state"] if first["total_count"] else None
    if state in ("failure", "error") or any(r["status"] == "completed" and r["conclusion"] not in PASSED for r in runs):
        return "red"
    if state not in (None, "success") or any(r["status"] != "completed" for r in runs):
        return "pending"
    return "green" if runs or state else "none"


def open_keys(reader, owners, repos):
    """[(owner/name, number)] of the open pull requests in the named repositories and in all of the owners' ones."""
    lists = {f"repos/{repo}/pulls?state=open&per_page=100": repo for repo in repos}
    # %3A, because prefetch.py refuses a raw colon before a name that gh would fill in, such as user:repo.
    searches = [f"search/issues?q=is%3Apr+is%3Aopen+user%3A{owner}&per_page=100" for owner in owners]
    data = reader.get([*lists, *searches])
    keys = [(repo, item["number"]) for path, repo in lists.items() for item in data[path]]
    for search in searches:
        replies = pages(data[search])
        items = [item for reply in replies for item in reply["items"]]
        total = replies[0]["total_count"]
        if len(items) < total or any(reply["incomplete_results"] for reply in replies):
            raise CannotDecide(f"GitHub's search gave {len(items)} of {total}, not every pull request. "
                               "Name the repositories instead")
        keys += [("/".join(item["repository_url"].split("/")[-2:]), item["number"]) for item in items]
    one = {}
    for repo, number in keys:  # GitHub names ignore case, so one pull request named two ways is one row
        one.setdefault((repo.lower(), number), (repo, number))
    return [one[key] for key in sorted(one)]


def listing(reader, owners, repos=()):
    """The rows of the table, as tuples in HEADER's order, sorted by repository and number."""
    found = {k: p for k, p in pulls(reader, open_keys(reader, owners, repos)).items() if p["state"] == "open"}
    ends = {k: check_endpoints(k[0], p["head"]["sha"]) for k, p in found.items()}
    data = reader.get([e for pair in ends.values() for e in pair])
    return [(repo, number, "draft" if p["draft"] else "ready", plain(p["mergeable_state"]), p["head"]["sha"],
             checks_word(*(data[e] for e in ends[repo, number])),
             plain(p["title"]))
            for (repo, number), p in found.items()]


def secret(path):
    """True when the path, as written or with its links followed, looks like a secret file or is in a secret folder."""
    return any(secret_path(Path(real(path)).parts) for real in (os.path.abspath, os.path.realpath))


def prepare(out, cache):
    """Refuse an --out or --cache that cannot be used, before any request is spent. Makes the --cache folder."""
    if out is not None:
        if not out or os.path.lexists(out) or secret(out):
            raise CannotDecide(f"--out is empty, exists already or looks like a secret file, nothing written: {out}")
        if not os.path.isdir(os.path.dirname(os.path.abspath(out))):
            raise CannotDecide(f"--out is in a folder that does not exist, nothing written: {out}")
    if cache is not None:
        if not cache or secret(os.path.join(cache, "reply.json")):
            raise CannotDecide(f"--cache is empty or looks like a secret folder: {cache}")
        try:
            os.makedirs(cache, exist_ok=True)
        except OSError as exc:
            raise CannotDecide(f"--cache is not a folder that can be used: {exc}") from exc


def seconds(text):
    value = float(text)
    if not 0 < value <= 86400:
        raise ValueError
    return value


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("names", nargs="+", metavar="OWNER[/REPO]",
                        help="a repository, or a user or organisation for all of its repositories")
    parser.add_argument("--repo", action="extend", nargs="+", default=[], metavar="NAME",
                        help="only these repositories of the one OWNER named")
    parser.add_argument("--out", metavar="FILE.tsv", help="also write the rows to this new tab-separated file")
    parser.add_argument("--cache", metavar="DIR",
                        help="save each good reply in DIR and never ask for it again; use a new DIR for a live answer")
    parser.add_argument("--deadline", type=seconds, default=DEADLINE, metavar="SECONDS",
                        help=f"time limit for each run of the reader (default {DEADLINE}); "
                             "one table usually takes three or more")
    parser.add_argument("--reader", metavar="PATH", default=READER, help="another prefetch.py to run")
    args = parser.parse_args(argv)
    if args.repo and (len(args.names) != 1 or "/" in args.names[0]):
        parser.error("--repo goes with exactly one OWNER. Write the others as OWNER/REPO.")
    names = [f"{args.names[0]}/{repo}" for repo in args.repo] or args.names
    try:
        for name in names:
            owner, slash, repo = name.partition("/")
            if not OWNER.fullmatch(owner) or slash and not NAME.fullmatch(repo):
                raise CannotDecide(f"not a GitHub name: {name}")
        if not os.path.isfile(args.reader):
            raise CannotDecide(f"no reader at {args.reader}")
        prepare(args.out, args.cache)
        reader = Reader(args.reader, args.deadline, args.cache)
        rows = listing(reader, [n for n in names if "/" not in n], [n for n in names if "/" in n])
        if args.out:
            with open(args.out, "x", encoding="utf-8", newline="\n") as handle:
                handle.writelines("\t".join(map(str, row)) + "\n" for row in [HEADER, *rows])
    except (CannotDecide, OSError) as exc:
        print(f"pr_table: cannot decide: {exc}", file=sys.stderr)
        return 2
    except (KeyError, TypeError, IndexError, AttributeError) as exc:
        print(f"pr_table: cannot decide: a reply from GitHub is not shaped as expected ({exc!r})", file=sys.stderr)
        return 2
    one_owner = len({row[0].split("/")[0].lower() for row in rows}) == 1
    labels = [f"{row[0].split('/')[1] if one_owner else row[0]}#{row[1]}" for row in rows]
    wide = max(map(len, labels), default=0)
    for label, (_, _, draft, state, head, checks, title) in zip(labels, rows):
        print(f"{label:<{wide}}  {draft:<5}  {state:<9}  {checks:<7}  {head}  {title}")
    print(f"pr_table: {len(rows)} open pull request{'' if len(rows) == 1 else 's'}")
    if reader.saved_at:
        print(f"pr_table: {len(reader.saved_at)} replies came from the cache, "
              f"the oldest read at {min(reader.saved_at.values())}")
    if args.out:
        print(f"pr_table: rows -> {args.out}")
    sys.stdout.flush()  # so a closed pipe is seen here and not while Python exits
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        sys.exit(130)
    except BrokenPipeError:  # the reader closed the pipe (| head): stop quietly, as prefetch.py does (128 + 13)
        os._exit(141)
