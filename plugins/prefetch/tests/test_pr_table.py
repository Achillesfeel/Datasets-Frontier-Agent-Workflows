"""Tests for pr_table.py. Offline: no test reaches GitHub.

Most tests run a stand-in for prefetch.py that answers from a JSON file in the real reader's row form. The last group
runs the real prefetch.py with a stand-in gh, so a change in the reader's output shape fails here.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import packet
import prefetch
import pr_table

SEARCH = "search/issues?q=is%3Apr+is%3Aopen+user%3Amadeup&per_page=100"
SHA = {1: "1a" * 20, 2: "2b" * 20}
# With --paginate the real reader joins list pages into one list and gives an object as a list of pages.
STAND_IN = """import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "answers.json"), encoding="utf-8") as fh:
    answers = json.load(fh)
with open(os.path.join(here, "calls.txt"), "a", encoding="utf-8") as fh:
    fh.write(json.dumps(sys.argv[1:]) + "\\n")
rows = []
for p in (a for a in sys.argv[1:] if "/" in a):
    data = answers.get(p)
    rows.append({"path": p, "ok": p in answers, "exit": int(p not in answers),
                 "data": data if data is None or isinstance(data, list) else [data], "error": "HTTP 404"})
print(json.dumps(rows))
sys.exit(0 if all(r["ok"] for r in rows) else 1)
"""
# Prints one JSON document per page, as gh api --paginate does.
FAKE_GH = """#!%s
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "gh-calls.txt"), "a", encoding="utf-8") as fh:
    fh.write(json.dumps(sys.argv[1:]) + "\\n")
with open(os.path.join(here, "answers.json"), encoding="utf-8") as fh:
    answers = json.load(fh)
path = sys.argv[-1]
if path not in answers:
    sys.exit("gh: Not Found (HTTP 404)")
print(json.dumps(answers[path]))
""" % sys.executable


def pull(sha, title="A change", state="clean", draft=False):
    return {"state": "open", "draft": draft, "mergeable_state": state, "title": title, "head": {"sha": sha}}


def runs(*conclusions):
    """A check-runs reply: one run for each conclusion; None is a run that has not finished."""
    return {"total_count": len(conclusions),
            "check_runs": [{"status": "completed" if c else "in_progress", "conclusion": c} for c in conclusions]}


def statuses(state="pending", count=0):
    return {"state": state, "total_count": count}


def answers():
    """Two repos with one open pull request each: a ready green one, and a draft in conflict with a red check."""
    items = [{"number": n, "repository_url": "https://api.github.com/repos/madeup/" + r}
             for r, n in (("beta", 2), ("alpha", 1))]
    out = {SEARCH: {"total_count": 2, "incomplete_results": False, "items": items}}
    for repo, n, state, draft, result, title in (("alpha", 1, "clean", False, "success", "Add a reader"),
                                                 ("beta", 2, "dirty", True, "failure", "Fix the walk")):
        base = "repos/madeup/" + repo
        out[f"{base}/pulls?state=open&per_page=100"] = [{"number": n}]
        out[f"{base}/pulls/{n}"] = pull(SHA[n], title, state, draft)
        out[f"{base}/commits/{SHA[n]}/check-runs?per_page=100"] = runs(result)
        out[f"{base}/commits/{SHA[n]}/status"] = statuses()
    return out


def run(*argv):
    """(exit code, everything printed)"""
    with redirect_stdout(StringIO()) as out, redirect_stderr(out):
        try:
            code = pr_table.main(list(argv))
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.reader = self.file("prefetch.py", STAND_IN)
        self.answers(answers())

    def file(self, name, text):
        path = self.dir / name
        path.write_text(text, encoding="utf-8", newline="\n")
        return str(path)

    def answers(self, data):
        self.file("answers.json", json.dumps(data))

    def calls(self, name="calls.txt"):
        path = self.dir / name
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []

    def table(self, *more):
        return run("madeup", "--reader", self.reader, *more)


class Listing(Base):
    def test_each_open_pull_request_is_a_row_and_red_is_not_an_exit_code(self):
        code, out = self.table()
        self.assertEqual(code, 0, out)
        rows = [line.split() for line in out.splitlines() if "#" in line]
        self.assertEqual(rows, [["alpha#1", "ready", "clean", "green", SHA[1], "Add", "a", "reader"],
                                ["beta#2", "draft", "dirty", "red", SHA[2], "Fix", "the", "walk"]])
        self.assertIn("pr_table: 2 open pull requests", out)

    def test_one_reader_call_reads_many_endpoints(self):
        self.assertEqual(self.table()[0], 0)
        calls = self.calls()
        self.assertEqual(len(calls), 3, "the search, then the pull requests, then their checks")
        self.assertEqual([len([a for a in c if "/" in a]) for c in calls], [1, 2, 4])
        for call in calls:
            self.assertEqual(call[:5], ["--paginate", "--max-bytes", "0", "--deadline", "110"])

    def test_the_reader_is_started_as_a_list_with_no_window(self):
        done = subprocess.CompletedProcess([], 0, stdout=b'[{"path": "a/b", "ok": true, "data": 1}]', stderr=b"")
        with patch.object(pr_table.subprocess, "run", return_value=done) as child:
            self.assertEqual(pr_table.Reader(self.reader, deadline=7).get(["a/b"]), {"a/b": 1})
        command, options = child.call_args.args[0], child.call_args.kwargs
        self.assertIsInstance(command, list)
        self.assertEqual(command[-1], "a/b")
        self.assertNotIn("shell", options)
        self.assertEqual(options["creationflags"], getattr(subprocess, "CREATE_NO_WINDOW", 0))
        self.assertGreater(options["timeout"], 7, "the reader's own deadline comes first")

    def test_named_repos_are_read_from_their_own_pull_lists(self):
        data = answers()
        del data[SEARCH]
        self.answers(data)
        for argv in (["madeup", "--repo", "alpha"], ["madeup/alpha"], ["madeup/alpha", "MADEUP/Alpha"]):
            data["repos/MADEUP/Alpha/pulls?state=open&per_page=100"] = [{"number": 1}]
            self.answers(data)
            code, out = run(*argv, "--reader", self.reader)
            self.assertEqual(code, 0, out)
            self.assertIn("alpha#1", out)
            self.assertIn("1 open pull request\n", out)
            self.assertNotIn("beta", out)

    def test_repos_of_two_owners_show_the_owner(self):
        data = answers()
        for path in list(data):
            data[path.replace("madeup/beta", "other/alpha")] = data[path]
        self.answers(data)
        code, out = run("madeup/alpha", "other/alpha", "--reader", self.reader)
        self.assertEqual(code, 0, out)
        self.assertIn("madeup/alpha#1", out)
        self.assertIn("other/alpha#2", out)

    def test_a_merge_state_github_has_not_worked_out_is_read_again(self):
        states = ["unknown", "clean"]

        def rows(reader, endpoints):
            return [{"path": e, "ok": True, "data": [pull(SHA[1], state=states.pop(0))]} for e in endpoints]

        with patch.object(pr_table.Reader, "batch", rows), patch.object(pr_table.time, "sleep") as sleep:
            got = pr_table.pulls(pr_table.Reader(self.reader), [("madeup/alpha", 1)])
        self.assertEqual(got["madeup/alpha", 1]["mergeable_state"], "clean")
        sleep.assert_called_once_with(pr_table.WAIT)

    def test_a_pull_request_closed_since_the_list_was_read_is_not_a_row(self):
        data = answers()
        data["repos/madeup/beta/pulls/2"]["state"] = "closed"
        self.answers(data)
        code, out = self.table()
        self.assertEqual(code, 0, out)
        self.assertNotIn("beta", out)
        self.assertIn("1 open pull request\n", out)

    def test_the_checks_are_one_word(self):
        for want, check_runs, status in (("none", runs(), statuses()),
                                         ("green", runs("success", "skipped", "neutral"), statuses()),
                                         ("green", runs(), statuses("success", 1)),
                                         ("red", runs("success", "failure"), statuses()),
                                         ("red", runs("cancelled"), statuses()),
                                         ("red", runs(None), statuses("error", 1)),
                                         ("pending", runs("success", None), statuses()),
                                         ("pending", runs("success"), statuses("pending", 1))):
            self.assertEqual(pr_table.checks_word([check_runs], [status]), want, (check_runs, status))
        two = [dict(runs("success"), total_count=2), dict(runs("failure"), total_count=2)]
        self.assertEqual(pr_table.checks_word(two, [statuses()]), "red", "every page counts")

    def test_out_holds_the_same_rows_tab_separated(self):
        data = answers()
        data["repos/madeup/alpha/pulls/1"]["title"] = "Add\ta\nreader"
        self.answers(data)
        target = self.dir / "list.tsv"
        code, out = self.table("--out", str(target))
        self.assertEqual(code, 0, out)
        self.assertEqual(target.read_bytes().decode("utf-8").split("\n"),
                         ["repo\tnumber\tdraft\tmerge_state\thead\tchecks\ttitle",
                          f"madeup/alpha\t1\tready\tclean\t{SHA[1]}\tgreen\tAdd a reader",
                          f"madeup/beta\t2\tdraft\tdirty\t{SHA[2]}\tred\tFix the walk", ""])

    def test_out_never_writes_over_a_file_or_to_a_secret_looking_name(self):
        kept = self.file("list.tsv", "kept\n")
        code, out = self.table("--out", kept)
        self.assertEqual(code, 2, out)
        self.assertEqual(Path(kept).read_text(encoding="utf-8"), "kept\n")
        self.assertEqual(self.table("--out", str(self.dir / ".env"))[0], 2)
        self.assertFalse((self.dir / ".env").exists())
        self.assertEqual(self.calls(), [], "refused before anything is read")

    def test_the_deadline_is_passed_on_and_a_long_list_is_split(self):
        self.assertEqual(self.table("--deadline", "7.5")[0], 0)
        self.assertEqual(self.calls()[0][3:5], ["--deadline", "7.5"])
        before = len(self.calls())
        with patch.object(pr_table, "BATCH", 3):
            self.assertEqual(self.table()[0], 0)
        self.assertEqual([len([a for a in c if "/" in a]) for c in self.calls()[before:]], [1, 2, 3, 1])


class CannotDecide(Base):
    def cannot(self, code_out, words):
        code, out = code_out
        self.assertEqual(code, 2, out)
        self.assertIn("cannot decide", out)
        self.assertIn(words, out)

    def test_a_row_it_needs_came_back_as_an_error(self):
        data = answers()
        del data[f"repos/madeup/beta/commits/{SHA[2]}/status"]
        self.answers(data)
        self.cannot(self.table(), "HTTP 404")

    def test_the_reader_failed(self):
        self.reader = self.file("broken.py", "import sys\nprint('no gh here', file=sys.stderr)\nsys.exit(2)\n")
        self.cannot(self.table(), "no gh here")

    def test_a_missing_reader_is_not_replaced(self):
        with patch.object(pr_table.subprocess, "run") as child:
            self.cannot(run("madeup", "--reader", str(self.dir / "missing.py")), "no reader")
        child.assert_not_called()

    def test_a_reply_of_another_shape(self):
        self.answers(dict(answers(), **{"repos/madeup/alpha/pulls/1": {"message": "moved"}}))
        self.cannot(self.table(), "not shaped as expected")

    def test_a_search_that_did_not_give_every_pull_request(self):
        for change in ({"total_count": 3}, {"incomplete_results": True}):
            data = answers()
            data[SEARCH].update(change)
            self.answers(data)
            self.cannot(self.table(), "not every pull request")

    def test_fewer_check_runs_than_github_counts(self):
        data = answers()
        data[f"repos/madeup/alpha/commits/{SHA[1]}/check-runs?per_page=100"]["total_count"] = 5
        self.answers(data)
        self.cannot(self.table(), "check runs")

    def test_a_name_that_is_not_a_github_name_is_never_put_in_an_endpoint(self):
        for argv in (["made up"], ["madeup", "--repo", "../x"], ["madeup", "--repo", ".."], ["a+b"], ["madeup/"],
                     ["madeup/alpha/x"], ["madeup/.."]):
            self.cannot(run(*argv, "--reader", self.reader), "not a GitHub name")
        self.assertEqual(self.calls(), [])

    def test_repo_needs_one_owner_to_belong_to(self):
        for argv in (["a", "b", "--repo", "x"], ["a/b", "--repo", "x"]):
            self.assertEqual(run(*argv, "--reader", self.reader)[0], 2)
        self.assertEqual(self.calls(), [])

    def test_a_reply_that_cannot_be_printed_is_not_a_crash(self):
        for state, want in ((None, 2), (5, 2), ("cl\x1b[31m\tx", 0)):
            data, target = answers(), self.dir / "rows.tsv"
            data["repos/madeup/alpha/pulls/1"]["mergeable_state"] = state
            self.answers(data)
            code, out = self.table("--out", str(target))
            self.assertEqual(code, want, out)
            self.assertNotIn("\x1b", out)
            self.assertEqual(target.exists(), want == 0, "no file is left when no table is printed")
        self.assertEqual({len(row.split("\t")) for row in target.read_text(encoding="utf-8").splitlines()}, {7})

    def test_a_reader_reply_nested_too_deeply(self):
        self.reader = self.file("deep.py", "print('[' * 200000)\n")
        self.cannot(self.table(), "the reader failed")

    def test_an_output_that_cannot_be_written_is_refused_before_anything_is_read(self):
        a_file, secret = self.file("notes.txt", "kept\n"), self.dir / ".ssh"
        secret.mkdir()
        for argv in (["--out", str(self.dir / "missing" / "rows.tsv")], ["--out", ""], ["--cache", ""],
                     ["--cache", a_file], ["--cache", str(secret)]):
            self.cannot(self.table(*argv), argv[0])
        try:
            (self.dir / "link").symlink_to(secret, target_is_directory=True)
        except OSError:  # Windows without the right to make links
            pass
        else:
            for argv in (["--out", str(self.dir / "link" / "rows.tsv")], ["--cache", str(self.dir / "link")]):
                self.cannot(self.table(*argv), argv[0])
        self.assertEqual(self.calls(), [])
        self.assertEqual(list(secret.iterdir()), [])


class Cache(Base):
    def test_a_saved_reply_is_not_read_again_and_the_table_says_so(self):
        cache = str(self.dir / "cache")
        first = self.table("--cache", cache)
        self.assertEqual(first[0], 0, first[1])
        self.assertNotIn("from the cache", first[1])
        before = len(self.calls())
        code, out = self.table("--cache", cache)
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.calls()), before)
        self.assertEqual([r for r in out.splitlines() if "#" in r], [r for r in first[1].splitlines() if "#" in r])
        self.assertIn("7 replies came from the cache, the oldest read at 20", out)

    def test_a_failure_is_asked_again_and_the_good_replies_are_kept(self):
        cache, data = str(self.dir / "cache"), answers()
        lost = f"repos/madeup/beta/commits/{SHA[2]}/status"
        self.answers({k: v for k, v in data.items() if k != lost})
        self.assertEqual(self.table("--cache", cache)[0], 2)
        self.answers(data)
        self.assertEqual(self.table("--cache", cache)[0], 0)
        self.assertEqual([a for a in self.calls()[-1] if "/" in a], [lost])

    def test_an_unknown_merge_state_in_the_cache_is_read_again(self):
        cache, data = str(self.dir / "cache"), answers()
        data["repos/madeup/alpha/pulls/1"]["mergeable_state"] = "unknown"
        self.answers(data)
        with patch.object(pr_table, "WAIT", 0):
            self.assertIn("unknown", self.table("--cache", cache)[1])
            self.answers(answers())
            for _ in range(2):  # the second run finds the worked-out state in the cache
                self.assertNotIn("unknown", self.table("--cache", cache)[1])

    def test_a_damaged_file_is_read_again(self):
        cache = self.dir / "cache"
        self.table("--cache", str(cache))
        saved = sorted(cache.iterdir())
        self.assertEqual(len(saved), 7)
        saved[0].write_text("{", encoding="utf-8")
        saved[1].write_text("[]", encoding="utf-8")
        code, out = self.table("--cache", str(cache))
        self.assertEqual(code, 0, out)
        self.assertIn("5 replies came from the cache", out)

    def test_a_saved_file_with_a_bad_time_or_deep_nesting_is_read_again(self):
        cache = self.dir / "cache"
        self.table("--cache", str(cache))
        saved = sorted(cache.iterdir())
        saved[0].write_text(json.dumps(dict(json.loads(saved[0].read_text(encoding="utf-8")), read_at=5)),
                            encoding="utf-8")
        saved[1].write_text("[" * 200000, encoding="utf-8")
        code, out = self.table("--cache", str(cache))
        self.assertEqual(code, 0, out)
        self.assertIn("5 replies came from the cache", out)

    def test_a_link_in_the_cache_is_replaced_and_its_target_kept(self):
        cache, kept = self.dir / "cache", self.file("notes.txt", "kept\n")
        self.table("--cache", str(cache))
        first = sorted(cache.iterdir())[0]
        first.unlink()
        try:
            first.symlink_to(kept)
        except OSError:
            self.skipTest("this system does not allow links")
        code, out = self.table("--cache", str(cache))
        self.assertEqual(code, 0, out)
        self.assertEqual(Path(kept).read_text(encoding="utf-8"), "kept\n")
        self.assertFalse(first.is_symlink())
        self.assertEqual(len(list(cache.iterdir())), 7, "no temporary file is left")

    def test_a_saved_reply_that_was_read_again_does_not_count_as_saved(self):
        cache, data = str(self.dir / "cache"), answers()
        data["repos/madeup/alpha/pulls/1"]["mergeable_state"] = "unknown"
        self.answers(data)
        with patch.object(pr_table, "WAIT", 0):
            self.table("--cache", cache)
            self.answers(answers())
            self.assertIn("6 replies came from the cache", self.table("--cache", cache)[1])


@unittest.skipIf(os.name == "nt", "the stand-in gh has no extension, so Windows cannot run it")
class RealReader(Base):
    """pr_table.py beside the real prefetch.py, as installed, with a stand-in gh first on PATH."""
    def setUp(self):
        super().setUp()
        self.scripts = self.dir / "scripts"
        self.scripts.mkdir()
        for module in (pr_table, prefetch, packet):
            shutil.copy(module.__file__, self.scripts)
        os.chmod(self.file("gh", FAKE_GH), 0o755)

    def cli(self, *argv):
        env = dict(os.environ, PATH=str(self.dir))
        return subprocess.run([sys.executable, "-I", "-B", str(self.scripts / "pr_table.py"), *argv], env=env,
                              cwd=self.dir, capture_output=True, text=True, encoding="utf-8", timeout=60)

    def test_the_table_is_read_through_todays_prefetch(self):
        for argv in (["madeup"], ["madeup/alpha", "madeup/beta"]):
            r = self.cli(*argv)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual([line.split()[:4] for line in r.stdout.splitlines()[:2]],
                             [["alpha#1", "ready", "clean", "green"], ["beta#2", "draft", "dirty", "red"]])
        for call in self.calls("gh-calls.txt"):
            self.assertEqual(call[:4], ["api", "--method", "GET", "--paginate"])

    def test_an_owner_named_like_a_gh_placeholder_is_read(self):
        """gh fills :owner, :repo and :branch, so prefetch.py refuses them: the search must not hold a raw colon."""
        path = "search/issues?q=is%3Apr+is%3Aopen+user%3Arepo&per_page=100"
        self.answers({path: {"total_count": 0, "incomplete_results": False, "items": []}})
        r = self.cli("repo")
        self.assertEqual((r.returncode, r.stdout), (0, "pr_table: 0 open pull requests\n"), r.stderr)

    def test_a_failed_read_and_a_missing_gh_are_exit_2(self):
        r = self.cli("madeup/missing")
        self.assertEqual((r.returncode, r.stdout), (2, ""))
        self.assertIn("HTTP 404", r.stderr)
        (self.dir / "gh").unlink()
        r = self.cli("madeup")
        self.assertEqual(r.returncode, 2)
        self.assertIn("GitHub CLI (gh) is unavailable", r.stderr)

    def test_a_closed_pipe_ends_quietly(self):
        env = dict(os.environ, PATH=str(self.dir))
        read, write = os.pipe()
        os.close(read)
        with os.fdopen(write, "wb") as out:
            r = subprocess.run([sys.executable, "-I", "-B", str(self.scripts / "pr_table.py"), "madeup"], env=env,
                               cwd=self.dir, stdout=out, stderr=subprocess.PIPE, timeout=60)
        self.assertEqual((r.returncode, r.stderr), (141, b""))

    def test_help_runs(self):
        r = self.cli("--help")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("--cache", r.stdout)


if __name__ == "__main__":
    unittest.main()
