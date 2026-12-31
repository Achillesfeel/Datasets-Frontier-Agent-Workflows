"""Tests for apply_reviewed.py: hash-pinned, dry run by default, every check before any write, a receipt. Offline."""
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock
import sys

import apply_reviewed

# Test repositories: fixed author and date, and the user's global and system git config switched off.
GIT = shutil.which("git")
ENV = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
ENV.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0",
           GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@example.invalid", GIT_AUTHOR_DATE="2026-12-01T10:00:00Z",
           GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@example.invalid",
           GIT_COMMITTER_DATE="2026-12-01T10:00:00Z")


def git(repo, *args, check=True):
    r = subprocess.run(["git", "-C", repo, *args], env=ENV, capture_output=True, text=True,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if check and r.returncode:
        raise RuntimeError("git %s failed: %s" % (" ".join(args), r.stderr.strip()))
    return r.stdout.strip()


def make_repo(path, files=None, bare=False, config=""):
    """A new repository at path (a work tree with .git/, or bare), on branch main; files are committed."""
    g = path if bare else os.path.join(path, ".git")
    for d in ("objects/info", "objects/pack", "refs/heads", "refs/tags"):
        os.makedirs(os.path.join(g, *d.split("/")), exist_ok=True)
    with open(os.path.join(g, "HEAD"), "w", newline="\n") as fh:
        fh.write("ref: refs/heads/main\n")
    with open(os.path.join(g, "config"), "w", newline="\n") as fh:
        fh.write("[core]\n\trepositoryformatversion = 0\n\tfilemode = false\n\tbare = %s\n%s"
                 % ("true" if bare else "false", config))
    if files:
        commit(path, files)
    return path


def write(root, files):
    for rel, data in files.items():
        p = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as fh:
            fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def commit(repo, files, message="change"):
    """Write files into the work tree, commit them all, and return the new commit id."""
    write(repo, files)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--no-verify", "-m", message)
    return git(repo, "rev-parse", "HEAD")


def link(target, at):
    """A folder link: a junction on Windows (no special rights needed), a symlink elsewhere."""
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(target, at)
    else:
        os.symlink(target, at)


WIN = os.name == "nt"


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode("utf-8")).hexdigest()


def put(root, rel, data):
    p = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as fh:
        fh.write(data.encode("utf-8"))
    return p


def read(root, rel):
    with open(os.path.join(root, *rel.split("/")), "rb") as fh:
        return fh.read().decode("utf-8")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = self.tmp.name
        self.links = []

    def tearDown(self):
        for p in self.links:
            os.rmdir(p) if WIN else os.remove(p)  # the link, never its target
        self.tmp.cleanup()

    def write_plan(self, plan, name="PLAN.json"):
        p = os.path.join(self.base, name)
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(plan, fh)
        return p

    def run_apply(self, *argv):
        if "--write" in argv and "--by" not in argv:  # a write must name who did it
            argv += ("--by", "Worker-A", "--model", "test-model")
        with redirect_stdout(io.StringIO()) as out:
            code = apply_reviewed.main(list(argv))
        return code, out.getvalue()

    def receipt(self):
        with open(os.path.join(self.base, "out", "receipt.json"), encoding="utf-8") as fh:
            return json.load(fh)


class Run(Base):
    """A plan on plain folders: hashes, containment, never-open names, the backup and the receipt."""

    def setUp(self):
        super().setUp()
        put(self.base, "cand/a.txt", "new a\n")
        put(self.base, "cand/sub/b.txt", "new b\n")
        for t in ("live", "live2"):
            put(self.base, t + "/a.txt", "old a\n")
        self.files = [{"path": "a.txt", "candidate": sha("new a\n"), "live": sha("old a\n")},
                      {"path": "sub/b.txt", "candidate": sha("new b\n"), "live": "absent"}]
        self.plan = self.write_plan(self.make_plan())

    def make_plan(self, files=None, targets=("live", "live2")):
        return {"name": "test plan", "candidate": "cand", "targets": list(targets), "files": files or self.files,
                "receipt": "out/receipt.json"}

    def untouched(self):
        for t in ("live", "live2"):
            self.assertEqual(read(self.base, t + "/a.txt"), "old a\n")
            self.assertFalse(os.path.exists(os.path.join(self.base, t, "sub", "b.txt")))
        self.assertFalse(os.path.exists(os.path.join(self.base, "out")), "a receipt or backup was written")

    def stopped(self, plan_path, *expect):
        code, out = self.run_apply("apply", plan_path, "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("STOPPED, nothing written", out)
        for e in expect:
            self.assertIn(e, out)
        self.untouched()
        return out

    def test_dry_run_is_the_default_and_writes_nothing(self):
        code, out = self.run_apply("apply", self.plan)
        self.assertEqual(code, 0, out)
        self.assertIn("dry run clean: 2 files, 2 targets, 4 to write", out)
        self.untouched()

    def test_write_copies_every_file_verifies_it_and_writes_a_receipt(self):
        code, out = self.run_apply("apply", self.plan, "--write")
        self.assertEqual(code, 0, out)
        self.assertIn("wrote 4; verified 4 of 4", out)
        for t in ("live", "live2"):
            self.assertEqual(read(self.base, t + "/a.txt"), "new a\n")
            self.assertEqual(read(self.base, t + "/sub/b.txt"), "new b\n")
        rec = self.receipt()
        self.assertEqual(rec["name"], "test plan")
        self.assertEqual(rec["failed_after"], [])
        self.assertEqual([r["after"] for r in rec["rows"]], [sha("new a\n"), sha("new b\n")] * 2)
        self.assertEqual({r["state"] for r in rec["rows"]}, {"to write"})
        self.assertFalse([n for _, _, fs in os.walk(self.base) for n in fs if n.endswith(".apply-tmp")])

    def test_the_receipt_names_the_operator_and_the_model(self):
        code, out = self.run_apply("apply", self.plan, "--write", "--by", "Worker-B", "--model", "model-x")
        self.assertEqual(code, 0, out)
        rec = self.receipt()
        self.assertEqual((rec["operator"], rec["model"]), ("Worker-B", "model-x"))

    def test_a_write_without_operator_and_model_is_refused_and_writes_nothing(self):
        with mock.patch.dict(os.environ, {"APPLY_OPERATOR": "", "APPLY_MODEL": ""}):
            code, out = self.run_apply("apply", self.plan, "--write", "--by", "")
        self.assertEqual(code, 2, out)
        self.assertIn("--by and --model", out)
        self.untouched()
        with mock.patch.dict(os.environ, {"APPLY_OPERATOR": "Worker-C", "APPLY_MODEL": "model-y"}):
            code, out = self.run_apply("apply", self.plan, "--write", "--by", "")
        self.assertEqual(code, 0, out)
        self.assertEqual((self.receipt()["operator"], self.receipt()["model"]), ("Worker-C", "model-y"))

    def test_a_backup_that_does_not_match_the_live_file_stops_before_any_write(self):
        def bad_copy(a, b):
            with open(b, "wb") as fh:
                fh.write(b"not the live file")
        with mock.patch.object(apply_reviewed.shutil, "copy2", bad_copy):
            code, out = self.run_apply("apply", self.plan, "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("backup failed", out)
        for t in ("live", "live2"):
            self.assertEqual(read(self.base, t + "/a.txt"), "old a\n")
            self.assertFalse(os.path.exists(os.path.join(self.base, t, "sub", "b.txt")), "a new file was written")
        self.assertFalse(os.path.exists(os.path.join(self.base, "out", "receipt.json")), "a receipt was written")

    def test_backup_holds_each_overwritten_live_file(self):
        self.run_apply("apply", self.plan, "--write")
        rows = {(r["target"], r["path"]): r for r in self.receipt()["rows"]}
        for i, t in enumerate(("live", "live2")):
            r = rows[(t, "a.txt")]
            with open(r["backup"], "rb") as fh:
                self.assertEqual(fh.read(), b"old a\n")
            self.assertTrue(r["backup"].endswith(os.path.join("receipt.json.backup", str(i), "a.txt")))
            self.assertIsNone(rows[(t, "sub/b.txt")]["backup"], "a new file has nothing to back up")

    def test_a_rerun_is_idempotent_and_keeps_the_first_receipt(self):
        self.run_apply("apply", self.plan, "--write")
        first = self.receipt()
        code, out = self.run_apply("apply", self.plan, "--write")
        self.assertEqual(code, 0, out)
        self.assertIn("already the candidate", out)
        self.assertIn("nothing to write", out)
        self.assertEqual(self.receipt(), first)

    def test_live_drift_in_any_target_stops_before_any_write(self):
        put(self.base, "live2/a.txt", "someone edited this\n")
        code, out = self.run_apply("apply", self.plan, "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("live a.txt in live2", out)
        self.assertEqual(read(self.base, "live/a.txt"), "old a\n", "the first target was written")
        self.assertEqual(read(self.base, "live2/a.txt"), "someone edited this\n")
        self.assertFalse(os.path.exists(os.path.join(self.base, "live", "sub", "b.txt")))
        self.assertFalse(os.path.exists(os.path.join(self.base, "out")))

    def test_a_tampered_candidate_stops(self):
        put(self.base, "cand/a.txt", "changed after review\n")
        self.stopped(self.plan, "candidate a.txt is")

    def test_a_missing_candidate_stops_with_a_message(self):
        os.remove(os.path.join(self.base, "cand", "sub", "b.txt"))
        self.stopped(self.plan, "candidate sub/b.txt is missing")

    def test_a_path_that_leaves_the_folder_is_refused(self):
        put(self.base, "cand/x.txt", "x\n")
        bad = ["../escape.txt", "sub/../../escape.txt", "/escape.txt", "\\escape.txt", "C:escape.txt",
               "C:/escape.txt", "a.txt:stream", "sub//b.txt", "./a.txt", "a.txt.", "NUL", "con.txt", "a\x01.txt", ""]
        for rel in bad:
            with self.subTest(rel=rel):
                p = self.write_plan(self.make_plan(files=[{"path": rel, "candidate": sha("x\n"), "live": "absent"}]),
                                    "bad.json")
                self.stopped(p, "path")
        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(self.base), "escape.txt")))
        self.assertFalse(os.path.exists(os.path.join(self.base, "escape.txt")))

    def test_a_link_inside_the_target_that_leads_out_is_refused(self):
        outside = os.path.join(self.base, "outside")
        os.makedirs(outside)
        at = os.path.join(self.base, "live", "sub")
        link(outside, at)
        self.links.append(at)
        p = self.write_plan(self.make_plan(targets=("live",)), "link.json")
        code, out = self.run_apply("apply", p, "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("leads outside", out)
        self.assertEqual(os.listdir(outside), [])

    def test_a_never_open_path_is_refused_and_not_opened(self):
        put(self.base, "cand/.env", "X=1\n")
        p = self.write_plan(self.make_plan(files=[{"path": ".env", "candidate": sha("X=1\n"), "live": "absent"}]),
                            "never.json")
        with mock.patch("apply_reviewed.sha256_file", side_effect=AssertionError("opened")) as opened:
            code, out = self.run_apply("apply", p)
        self.assertEqual(code, 1, out)
        self.assertIn("never-open", out)
        self.assertFalse([c for c in opened.call_args_list if ".env" in str(c)])

    def test_the_same_path_twice_is_refused(self):
        files = self.files + [{"path": "A.TXT", "candidate": sha("new a\n"), "live": sha("old a\n")}]
        self.stopped(self.write_plan(self.make_plan(files=files), "dup.json"), "listed twice")

    def test_an_existing_backup_folder_is_never_overwritten(self):
        # The receipt was removed but its backup stayed: writing again would lose that run's undo.
        put(self.base, "out/receipt.json.backup/0/a.txt", "the backup of an earlier run")
        code, out = self.run_apply("apply", self.plan, "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("receipt.json.backup exists", out)
        self.assertEqual(read(self.base, "out/receipt.json.backup/0/a.txt"), "the backup of an earlier run")
        self.assertEqual(read(self.base, "live/a.txt"), "old a\n")
        self.assertFalse(os.path.exists(os.path.join(self.base, "out", "receipt.json")))

    def test_an_existing_receipt_is_never_overwritten(self):
        put(self.base, "out/receipt.json", "{}")
        code, out = self.run_apply("apply", self.plan, "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("receipt", out)
        self.assertEqual(read(self.base, "live/a.txt"), "old a\n")

    def test_a_bad_plan_is_refused(self):
        for plan in ({}, {"candidate": "cand", "targets": [], "files": self.files, "receipt": "r.json"},
                     self.make_plan(files=[{"path": "a.txt", "candidate": "nothex", "live": "absent"}]),
                     dict(self.make_plan(), receipt="")):
            with self.subTest(plan=plan):
                code, out = self.run_apply("apply", self.write_plan(plan, "bad.json"), "--write")
                self.assertEqual(code, 1, out)
                self.assertIn("STOPPED", out)
        self.untouched()

    def test_a_failed_check_after_writing_exits_3_and_the_receipt_says_which(self):
        real = apply_reviewed.replace_file

        def corrupt(src, dst, *hashes):
            real(src, dst, *hashes)
            with open(dst, "ab") as fh:
                fh.write(b"!")

        with mock.patch("apply_reviewed.replace_file", corrupt):
            code, out = self.run_apply("apply", self.plan, "--write")
        self.assertEqual(code, 3, out)
        self.assertIn("AFTER-CHECK FAILED", out)
        self.assertEqual(len(self.receipt()["failed_after"]), 4)


@unittest.skipIf(GIT is None, "git is not installed")
class Git(Base):
    """A target with a head is held unless the repository is as reviewed."""

    def setUp(self):
        super().setUp()
        self.repo = make_repo(os.path.join(self.base, "repo"), {"a.txt": "live\n"})
        self.head = git(self.repo, "rev-parse", "HEAD")
        put(self.base, "cand/a.txt", "candidate\n")

    def plan(self, head=None, live=None, cand=None):
        return self.write_plan({"name": "git plan", "candidate": "cand",
                                "targets": [{"path": "repo", "head": head or self.head}],
                                "files": [{"path": "a.txt", "candidate": cand or sha("candidate\n"),
                                           "live": live or sha(read(self.repo, "a.txt"))}],
                                "receipt": "out/receipt.json"})

    def held(self, plan, *expect):
        code, out = self.run_apply("apply", plan, "--write")
        self.assertEqual(code, 1, out)
        for e in expect:
            self.assertIn(e, out)
        self.assertNotEqual(read(self.repo, "a.txt"), "candidate\n")
        return out

    def test_happy_path(self):
        code, out = self.run_apply("apply", self.plan(), "--write")
        self.assertEqual(code, 0, out)
        self.assertEqual(read(self.repo, "a.txt"), "candidate\n")
        self.assertEqual(self.receipt()["targets"][0]["head"], self.head)
        self.assertIn("rollback: git -C", out)

    def test_wrong_head_held(self):
        self.held(self.plan(head="0" * 40), "head")

    def test_changed_candidate_held(self):
        self.held(self.plan(cand="f" * 64), "candidate a.txt is")

    def test_uncommitted_live_file_held(self):
        put(self.repo, "a.txt", "edited\n")
        self.held(self.plan(), "uncommitted")

    def test_staged_changes_held(self):
        put(self.repo, "b.txt", "b\n")
        git(self.repo, "add", "b.txt")
        self.held(self.plan(), "staged")

    def test_a_failed_staged_read_is_held_never_clean(self):
        real = apply_reviewed.git
        with mock.patch.object(apply_reviewed, "git", lambda repo, *a: (128, "") if "--cached" in a else real(repo, *a)):
            self.held(self.plan(), "staged changes: unknown")

    def test_untracked_live_file_held(self):
        put(self.repo, "c.txt", "c\n")
        put(self.base, "cand/c.txt", "c2\n")
        p = self.write_plan({"candidate": "cand", "targets": [{"path": "repo", "head": self.head}],
                             "files": [{"path": "c.txt", "candidate": sha("c2\n"), "live": sha("c\n")}],
                             "receipt": "out/receipt.json"})
        code, out = self.run_apply("apply", p, "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("not tracked", out)

    def test_a_rerun_after_writing_is_clean_not_uncommitted(self):
        p = self.plan()
        self.run_apply("apply", p, "--write")
        code, out = self.run_apply("apply", p, "--write")
        self.assertEqual(code, 0, out)
        self.assertIn("nothing to write", out)

    def test_git_variables_from_the_caller_are_scrubbed(self):
        other = make_repo(os.path.join(self.base, "other"), {"z.txt": "z\n"})
        with mock.patch.dict(os.environ, {"GIT_DIR": os.path.join(other, ".git"), "GIT_WORK_TREE": other}):
            code, out = self.run_apply("apply", self.plan())
        self.assertEqual(code, 0, out)


class Plan(Base):
    """A manifest table becomes a plan. A row whose candidate is missing fails."""

    def setUp(self):
        super().setUp()
        put(self.base, "cand/a.txt", "new a\n")
        put(self.base, "cand/sub/b.txt", "new b\n")
        put(self.base, "live/a.txt", "old a\n")

    def manifest(self, extra=""):
        text = ("# candidate files\n\n| file | candidate | live |\n|---|---|---|\n"
                "| `a.txt` | %s | `%s` |\n| `sub/b.txt` | %s | `absent` |\n%s"
                % (sha("new a\n"), sha("old a\n"), sha("new b\n"), extra))
        return put(self.base, "MANIFEST.md", text)

    def make(self, manifest, *more):
        out = os.path.join(self.base, "plans", "PLAN.json")
        code, text = self.run_apply("plan", manifest, "--candidate", os.path.join(self.base, "cand"),
                                    "--target", os.path.join(self.base, "live"), "--name", "from manifest",
                                    "--receipt", os.path.join(self.base, "out", "receipt.json"), "--out", out, *more)
        with open(out, encoding="utf-8") as fh:
            return code, text, json.load(fh), out

    def test_manifest_rows_become_a_plan_that_runs(self):
        code, text, plan, out = self.make(self.manifest())
        self.assertEqual(code, 0, text)
        self.assertEqual([f["path"] for f in plan["files"]], ["a.txt", "sub/b.txt"])
        self.assertEqual(plan["files"][1]["live"], "absent")
        self.assertEqual(plan["candidate"], os.path.join("..", "cand"), "folders are kept relative to the plan")
        code, text = self.run_apply("apply", out, "--write")
        self.assertEqual(code, 0, text)
        self.assertEqual(read(self.base, "live/sub/b.txt"), "new b\n")

    def test_a_row_whose_candidate_is_missing_fails_and_stays_in_the_plan(self):
        code, text, plan, out = self.make(self.manifest("| `missing.txt` | %s | %s |\n" % ("0" * 64, "1" * 64)))
        self.assertEqual(code, 1, text)
        self.assertIn("MISSING", text)
        self.assertNotIn("all as the manifest says", text)
        self.assertIn("missing.txt", [f["path"] for f in plan["files"]])
        self.assertEqual(self.run_apply("apply", out, "--write")[0], 1)

    def test_a_file_row_without_hashes_fails(self):
        code, text, _, _ = self.make(self.manifest("| `c.txt` | not yet | built |\n"))
        self.assertEqual(code, 1, text)
        self.assertIn("BAD ROW", text)

    def test_a_manifest_with_no_file_rows_fails(self):
        code, text, plan, _ = self.make(put(self.base, "EMPTY.md", "| file | candidate | live |\n|---|---|---|\n"))
        self.assertEqual(code, 1, text)
        self.assertEqual(plan["files"], [])

    def test_head_goes_onto_every_target(self):
        _, _, plan, _ = self.make(self.manifest(), "--head", "a" * 40)
        self.assertEqual(plan["targets"], [{"path": os.path.join("..", "live"), "head": "a" * 40}])


class MissingManifest(unittest.TestCase):
    """`plan` with a manifest that is not there must refuse in one line, not end in a traceback."""

    def test_apply_missing_manifest_is_a_message_not_a_traceback(self):
        with tempfile.TemporaryDirectory() as d:
            argv = ["plan", os.path.join(d, "nope.md"), "--candidate", os.path.join(d, "c"),
                    "--target", os.path.join(d, "t"), "--receipt", os.path.join(d, "r.json"),
                    "--out", os.path.join(d, "p.json")]
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                try:
                    code = apply_reviewed.main(argv)
                except OSError as e:
                    self.fail("raised %r" % e)
            self.assertNotEqual(code, 0)
            self.assertFalse(os.path.exists(os.path.join(d, "p.json")))


BOM = b"\xef\xbb\xbf"  # what Windows PowerShell 5.1 puts first in a file it saves as UTF-8


class PlanByteOrderMark(unittest.TestCase):
    """A PLAN.json saved with a byte-order mark must be read and checked, not refused."""

    def _plant(self, d, candidate=None):
        """A candidate folder, a live folder and a PLAN.json saved with a byte-order mark, in d. Returns the plan's path."""
        for folder, data in (("cand", b"new\n"), ("live", b"old\n")):
            os.makedirs(os.path.join(d, folder))
            with open(os.path.join(d, folder, "a.md"), "wb") as fh:
                fh.write(data)
        plan = {"name": "bom", "candidate": "cand", "targets": ["live"], "receipt": "receipt.json",
                "files": [{"path": "a.md", "candidate": candidate or hashlib.sha256(b"new\n").hexdigest(),
                           "live": hashlib.sha256(b"old\n").hexdigest()}]}
        path = os.path.join(d, "PLAN.json")
        with open(path, "wb") as fh:
            fh.write(BOM + json.dumps(plan).encode("utf-8"))
        return path

    def _dry_run(self, path):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = apply_reviewed.run(path, False)
            except SystemExit as e:
                code = e.code
        return code, out.getvalue()

    def test_a_valid_plan_saved_with_a_byte_order_mark_is_a_clean_dry_run(self):
        with tempfile.TemporaryDirectory() as d:
            code, out = self._dry_run(self._plant(d))
            self.assertEqual(code, 0, out)
            self.assertIn("dry run clean: 1 files, 1 targets, 1 to write", out)
            self.assertFalse(os.path.exists(os.path.join(d, "receipt.json")))  # still a dry run
            with open(os.path.join(d, "live", "a.md"), "rb") as fh:
                self.assertEqual(fh.read(), b"old\n")

    def test_a_plan_with_a_byte_order_mark_is_still_stopped_by_a_wrong_candidate_hash(self):
        with tempfile.TemporaryDirectory() as d:
            code, out = self._dry_run(self._plant(d, candidate="0" * 64))
            self.assertEqual(code, 1, out)
            self.assertNotIn("cannot read the plan", out)  # the plan was read: the stop is the hash check's
            self.assertIn("the plan says", out)
            self.assertFalse(os.path.exists(os.path.join(d, "receipt.json")))


def put_bytes(root, rel, data):
    p = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as fh:
        fh.write(data)


def plan_new_files(d, new_files):
    """A plan that adds each (path, bytes) of new_files to the live folder, in that order."""
    os.makedirs(os.path.join(d, "live"), exist_ok=True)
    rows = []
    for rel, data in new_files:
        put_bytes(os.path.join(d, "cand"), rel, data)
        rows.append({"path": rel, "candidate": hashlib.sha256(data).hexdigest(), "live": "absent"})
    plan = os.path.join(d, "plan.json")
    with open(plan, "w", encoding="utf-8") as fh:
        json.dump({"candidate": "cand", "targets": ["live"], "receipt": "receipt.json", "files": rows}, fh)
    return plan


def run_plan(plan, do_write):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = apply_reviewed.run(plan, do_write)
    return code, out.getvalue()


class FileWhereAFolderGoes(unittest.TestCase):
    """A plan that needs a folder where the live tree holds a file must stop before any write."""

    def test_a_new_file_under_a_live_file_stops_the_dry_run(self):
        with tempfile.TemporaryDirectory() as d:
            put_bytes(os.path.join(d, "live"), "notes", b"the old single file\n")
            code, out = run_plan(plan_new_files(d, [("notes/index.md", b"new\n")]), False)
            self.assertEqual(code, 1, out)
            self.assertIn("STOPPED", out)
            self.assertIn("notes/index.md in live cannot be made", out)

    def test_a_new_file_under_a_live_file_stops_before_any_write(self):
        with tempfile.TemporaryDirectory() as d:
            put_bytes(os.path.join(d, "live"), "notes", b"the old single file\n")
            code, out = run_plan(plan_new_files(d, [("a.md", b"A\n"), ("notes/sub/b.md", b"B\n")]), True)
            self.assertEqual(code, 1, out)
            self.assertEqual(os.listdir(os.path.join(d, "live")), ["notes"])
            self.assertFalse(os.path.lexists(os.path.join(d, "receipt.json")))

    def test_a_new_file_in_folders_that_exist_or_are_missing_is_still_written(self):
        with tempfile.TemporaryDirectory() as d:
            put_bytes(os.path.join(d, "live"), "docs/old.md", b"old\n")
            code, out = run_plan(plan_new_files(d, [("docs/new.md", b"N\n"), ("docs/more/deep/c.md", b"C\n")]), True)
            self.assertEqual(code, 0, out)
            with open(os.path.join(d, "live", "docs", "more", "deep", "c.md"), "rb") as fh:
                self.assertEqual(fh.read(), b"C\n")


class ManifestByteOrderMark(unittest.TestCase):
    """A manifest saved with a byte-order mark must keep a file row on its first line."""

    def test_read_manifest_keeps_the_first_row_after_a_byte_order_mark(self):
        with tempfile.TemporaryDirectory() as d:
            manifest = os.path.join(d, "MANIFEST.md")
            rows = "| `a.md` | %s | absent |\n| `b.md` | %s | absent |\n" % ("a" * 64, "b" * 64)
            with open(manifest, "wb") as fh:
                fh.write(BOM + rows.encode("utf-8"))
            files, probs = apply_reviewed.read_manifest(manifest)
            self.assertEqual(files, [{"path": "a.md", "candidate": "a" * 64, "live": "absent"},
                                     {"path": "b.md", "candidate": "b" * 64, "live": "absent"}])
            self.assertEqual(probs, [])

    def test_the_plan_holds_every_row_of_a_manifest_with_a_byte_order_mark(self):
        with tempfile.TemporaryDirectory() as d:
            cand, live = os.path.join(d, "cand"), os.path.join(d, "live")
            os.makedirs(cand)
            os.makedirs(live)
            rows = ""
            for name in ("a.md", "b.md"):
                data = ("new " + name).encode("utf-8")
                with open(os.path.join(cand, name), "wb") as fh:
                    fh.write(data)
                rows += "| `%s` | %s | absent |\n" % (name, hashlib.sha256(data).hexdigest())
            manifest, plan = os.path.join(d, "MANIFEST.md"), os.path.join(d, "plan.json")
            with open(manifest, "wb") as fh:
                fh.write(BOM + rows.encode("utf-8"))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = apply_reviewed.main(["plan", manifest, "--candidate", cand, "--target", live,
                                   "--receipt", os.path.join(d, "receipt.json"), "--out", plan])
            self.assertEqual(code, 0, out.getvalue())
            with open(plan, encoding="utf-8") as fh:
                self.assertEqual([f["path"] for f in json.load(fh)["files"]], ["a.md", "b.md"])
            self.assertIn("2 files in the plan", out.getvalue())


class DecoratedPath(unittest.TestCase):
    """`plan` must not drop a manifest row whose `path` follows other text in its cell."""

    def test_a_decorated_path_is_planned_and_a_heading_is_still_skipped(self):
        cells = [("a.md", "**`a.md`**"), ("b.md", "[`b.md`](b.md)"), ("c.md", "NEW `c.md`"), ("d.md", "`d.md`")]
        with tempfile.TemporaryDirectory() as d:
            cand, live = os.path.join(d, "cand"), os.path.join(d, "live")
            os.makedirs(cand)
            os.makedirs(live)
            man, out = os.path.join(d, "m.md"), os.path.join(d, "plan.json")
            with open(man, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("| file (`path`) | candidate | live |\n|---|---|---|\n")
                for name, cell in cells:
                    data = b"new " + name.encode()
                    with open(os.path.join(cand, name), "wb") as c:
                        c.write(data)
                    fh.write("| %s | %s | absent |\n" % (cell, hashlib.sha256(data).hexdigest()))
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                code = apply_reviewed.main(["plan", man, "--candidate", cand, "--target", live,
                                   "--receipt", os.path.join(d, "r.json"), "--out", out])
            with open(out, encoding="utf-8") as fh:
                planned = [f["path"] for f in json.load(fh)["files"]]
            self.assertEqual(planned, [name for name, _ in cells])
            self.assertEqual(code, 0, printed.getvalue())
            self.assertNotIn("BAD ROW", printed.getvalue())

    def test_a_decorated_path_without_a_candidate_hash_is_a_bad_row(self):
        with tempfile.TemporaryDirectory() as d:
            man = os.path.join(d, "m.md")
            with open(man, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("| file | candidate | live |\n|---|---|---|\n")
                fh.write("| **`a.md`** | to do | absent |\n")
                fh.write("| NEW `b.md` | to do | %s |\n" % hashlib.sha256(b"old").hexdigest())
            files, probs = apply_reviewed.read_manifest(man)
            self.assertEqual([f["path"] for f in files], ["a.md", "b.md"])  # kept, with no hash, so `run` stops on them
            self.assertEqual([f["candidate"] for f in files], ["", ""])
            self.assertEqual([p.split(" needs ")[0] for p in probs], ["BAD ROW line 3: a.md", "BAD ROW line 4: b.md"])


def call(*argv):
    """(exit code, what was printed) of one command line."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            code = apply_reviewed.main(list(argv))
        except SystemExit as e:
            code = e.code
    return code, out.getvalue()


class BadHashStaysInPlan(unittest.TestCase):
    """A manifest row with a bad hash must stay in the plan, so a later `check` stops. The plan step reported the row
    and exited 1, but saved a valid plan without it: running that plan wrote the other files and exited 0, with
    the bad row's file silently left out."""

    def check_later_run_stops(self, cand_len, live_len):
        """a.md has a sound row; b.md's hashes are cut to the lengths given."""
        with tempfile.TemporaryDirectory() as d:
            cand, live = os.path.join(d, "cand"), os.path.join(d, "live")
            for folder, text in ((cand, b"new "), (live, b"old ")):
                os.makedirs(folder)
                for name in ("a.md", "b.md"):
                    with open(os.path.join(folder, name), "wb") as fh:
                        fh.write(text + name.encode())
            manifest, plan = os.path.join(d, "manifest.md"), os.path.join(d, "plan.json")
            receipt = os.path.join(d, "receipt.json")
            with open(manifest, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("| file | candidate | live |\n|---|---|---|\n")
                fh.write("| `a.md` | %s | %s |\n" % (sha(b"new a.md"), sha(b"old a.md")))
                fh.write("| `b.md` | %s | %s |\n" % (sha(b"new b.md")[:cand_len], sha(b"old b.md")[:live_len]))

            code, said = call("plan", manifest, "--candidate", cand, "--target", live, "--receipt", receipt,
                              "--out", plan)
            self.assertEqual(code, 1, said)
            self.assertIn("BAD ROW line 4: b.md", said)

            code, said = call("apply", plan)
            self.assertEqual(code, 1, said)
            self.assertIn("b.md", said)

            code, said = call("apply", plan, "--write", "--by", "tester", "--model", "none")
            self.assertEqual(code, 1, said)
            self.assertFalse(os.path.lexists(receipt))
            with open(os.path.join(live, "a.md"), "rb") as fh:
                self.assertEqual(fh.read(), b"old a.md")

    def test_a_row_with_a_short_candidate_hash_stops_a_later_run(self):
        self.check_later_run_stops(12, 64)

    def test_a_row_with_a_short_live_hash_stops_a_later_run(self):
        self.check_later_run_stops(64, 12)


class EmptyHead(unittest.TestCase):
    """`plan --head ""` must be refused, not read as "no git holds asked for"."""

    def plan(self, d, *extra):
        """(exit code, printed text, PLAN.json) of `plan` for one new file that is clean but for `extra`."""
        cand, live = os.path.join(d, "cand"), os.path.join(d, "live")
        os.makedirs(cand)
        os.makedirs(live)
        with open(os.path.join(cand, "a.md"), "wb") as fh:
            fh.write(b"new\n")
        manifest, out = os.path.join(d, "MANIFEST.md"), os.path.join(d, "PLAN.json")
        with open(manifest, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("| file | candidate | live |\n|---|---|---|\n")
            fh.write("| `a.md` | %s | absent |\n" % hashlib.sha256(b"new\n").hexdigest())
        text = io.StringIO()
        with contextlib.redirect_stdout(text), contextlib.redirect_stderr(text):
            try:
                code = apply_reviewed.main(["plan", manifest, "--candidate", cand, "--target", live,
                                   "--receipt", os.path.join(d, "receipt.json"), "--out", out, *extra])
            except SystemExit as e:
                code = e.code
        with open(out, encoding="utf-8") as fh:
            return code, text.getvalue(), json.load(fh)

    def test_an_empty_head_is_refused_not_dropped(self):
        with tempfile.TemporaryDirectory() as d:
            code, text, _ = self.plan(d, "--head", "")
            self.assertEqual(code, 1, text)
            self.assertIn("head must be a commit id", text)
            self.assertNotIn("all as the manifest says", text)

    def test_an_omitted_head_still_means_no_git_holds(self):
        with tempfile.TemporaryDirectory() as d:
            code, text, plan = self.plan(d)
            self.assertEqual(code, 0, text)
            self.assertEqual(plan["targets"], ["live"])


def read_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def plant_plan(d, names):
    """Candidate and live files for each name, and a plan that is right for all of them. Returns the plan's path."""
    rows = []
    for folder in ("cand", "live"):
        os.makedirs(os.path.join(d, folder))
    for name in names:
        new, old = ("new " + name).encode(), ("old " + name).encode()
        for folder, data in (("cand", new), ("live", old)):
            with open(os.path.join(d, folder, name), "wb") as fh:
                fh.write(data)
        rows.append({"path": name, "candidate": sha(new), "live": sha(old)})
    plan = os.path.join(d, "plan.json")
    with open(plan, "w", encoding="utf-8") as fh:
        json.dump({"candidate": "cand", "targets": ["live"], "receipt": "receipt.json", "files": rows}, fh)
    return plan


class Unreadable(unittest.TestCase):
    """A file `apply` cannot read (locked, offline, no permission) must be a named stop, or a failed read-back with a
    receipt, not a traceback that loses the other stops or the receipt."""

    def run_locked(self, plan, is_locked):
        """(exit code, output) of a writing run in which hashing a file fails when is_locked(folder name, file name, path)."""
        real = apply_reviewed.sha256_file

        def hash_or_fail(p):
            if is_locked(os.path.basename(os.path.dirname(p)), os.path.basename(p), p):
                raise PermissionError(13, "in use by another program")
            return real(p)

        out = io.StringIO()
        with mock.patch.object(apply_reviewed, "sha256_file", side_effect=hash_or_fail), contextlib.redirect_stdout(out):
            try:
                code = apply_reviewed.run(plan, True)
            except PermissionError as e:
                self.fail("a file that cannot be read_bytes ended the tool in a traceback: %s" % e)
        return code, out.getvalue()

    def test_unreadable_files_are_stops_and_the_other_stops_are_kept(self):
        with tempfile.TemporaryDirectory() as d:
            plan = plant_plan(d, ["a.md", "b.md", "c.md"])
            with open(os.path.join(d, "live", "c.md"), "wb") as fh:
                fh.write(b"changed since the review")
            code, out = self.run_locked(plan, lambda folder, name, p: (folder, name) in (("cand", "a.md"), ("live", "b.md")))
            self.assertEqual(code, 1)
            self.assertIn("STOPPED, nothing written", out)
            for stop in ("candidate a.md is ", "live b.md in live is ", "live c.md in live is "):
                self.assertIn(stop, out)
            self.assertEqual(read_bytes(os.path.join(d, "live", "a.md")), b"old a.md")
            self.assertEqual(read_bytes(os.path.join(d, "live", "b.md")), b"old b.md")
            self.assertFalse(os.path.lexists(os.path.join(d, "receipt.json")))

    def test_an_unreadable_read_back_exits_3_and_the_receipt_names_the_file(self):
        with tempfile.TemporaryDirectory() as d:
            plan = plant_plan(d, ["a.md"])
            # The live file can be read_bytes until the candidate has been moved over it, then not.
            code, out = self.run_locked(plan, lambda folder, name, p: folder == "live" and read_bytes(p) == b"new a.md")
            self.assertEqual(code, 3)
            self.assertIn("AFTER-CHECK FAILED", out)
            with open(os.path.join(d, "receipt.json"), encoding="utf-8") as fh:
                receipt = json.load(fh)
            self.assertEqual([os.path.basename(p) for p in receipt["failed_after"]], ["a.md"])
            self.assertNotEqual(receipt["rows"][0]["after"], sha(b"new a.md"))


NEW = b"new\n"


def run_with_receipt(d, receipt, do_write):
    """(exit code or the error raised, printed text) of a plan in d that adds one new file."""
    os.makedirs(os.path.join(d, "cand"))
    os.makedirs(os.path.join(d, "live"))
    with open(os.path.join(d, "cand", "new.md"), "wb") as fh:
        fh.write(NEW)
    with open(os.path.join(d, "blocker"), "wb") as fh:
        fh.write(b"a file, not a folder\n")
    plan = os.path.join(d, "plan.json")
    with open(plan, "w", encoding="utf-8") as fh:
        json.dump({"candidate": "cand", "targets": ["live"], "receipt": receipt,
                   "files": [{"path": "new.md", "candidate": hashlib.sha256(NEW).hexdigest(), "live": "absent"}]}, fh)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            code = apply_reviewed.run(plan, do_write, ("me", "a-model"))
        except OSError as e:
            code = "raised %s" % type(e).__name__
    return code, out.getvalue()


class ReceiptBelowAFile(unittest.TestCase):
    """`apply --write` with only new files and a receipt path below a regular file wrote the live files, made no
    receipt and died with exit 1, which means "stopped, nothing written". It must stop first."""

    def test_a_receipt_under_a_file_stops_before_any_write(self):
        for receipt in ("blocker/receipt.json", "blocker/sub/receipt.json"):
            with self.subTest(receipt=receipt), tempfile.TemporaryDirectory() as d:
                code, out = run_with_receipt(d, receipt, True)
                self.assertEqual(code, 1)
                self.assertIn("STOPPED, nothing written", out)
                self.assertFalse(os.path.lexists(os.path.join(d, "live", "new.md")))

    def test_the_dry_run_stops_on_a_receipt_under_a_file(self):
        with tempfile.TemporaryDirectory() as d:
            code, out = run_with_receipt(d, "blocker/receipt.json", False)
            self.assertEqual(code, 1)
            self.assertIn("is not a folder", out)

    def test_a_receipt_in_a_folder_not_made_yet_is_still_written(self):
        with tempfile.TemporaryDirectory() as d:
            code, _ = run_with_receipt(d, "results/today/receipt.json", True)
            self.assertEqual(code, 0)
            self.assertTrue(os.path.isfile(os.path.join(d, "live", "new.md")))
            self.assertTrue(os.path.isfile(os.path.join(d, "results", "today", "receipt.json")))


def upper_sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def make_folders(d):
    """cand/a.md holds b"cand" and live/a.md holds b"live"."""
    for folder in ("cand", "live"):
        os.makedirs(os.path.join(d, folder))
        with open(os.path.join(d, folder, "a.md"), "wb") as fh:
            fh.write(folder.encode())


def make_plan_file(d, candidate, live):
    plan = os.path.join(d, "PLAN.json")
    with open(plan, "w", encoding="utf-8") as fh:
        json.dump({"candidate": "cand", "targets": ["live"], "receipt": "receipt.json",
                   "files": [{"path": "a.md", "candidate": candidate, "live": live}]}, fh)
    return plan


class UpperCaseHash(unittest.TestCase):
    """`apply` must read an upper-case SHA-256 (as PowerShell's Get-FileHash prints it) as the same hash."""

    def test_upper_case_hashes_in_a_plan_are_the_same_hashes(self):
        with tempfile.TemporaryDirectory() as d:
            make_folders(d)
            plan = make_plan_file(d, upper_sha(b"cand"), upper_sha(b"live"))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = apply_reviewed.run(plan, False)
            self.assertEqual(code, 0, out.getvalue())
            self.assertIn("dry run clean", out.getvalue())

    def test_upper_case_hashes_in_a_manifest_become_a_plan_that_runs(self):
        with tempfile.TemporaryDirectory() as d:
            make_folders(d)
            manifest = os.path.join(d, "MANIFEST.md")
            with open(manifest, "w", encoding="utf-8") as fh:
                fh.write("| file | candidate | live |\n|---|---|---|\n| `a.md` | %s | %s |\n"
                         % (upper_sha(b"cand"), upper_sha(b"live")))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = apply_reviewed.main(["plan", manifest, "--candidate", os.path.join(d, "cand"),
                                   "--target", os.path.join(d, "live"), "--receipt", os.path.join(d, "receipt.json"),
                                   "--out", os.path.join(d, "PLAN.json")])
            self.assertEqual(code, 0, out.getvalue())
            self.assertNotIn("BAD ROW", out.getvalue())
            self.assertIn("all as the manifest says", out.getvalue())

    def test_a_wrong_upper_case_hash_is_stopped_as_a_wrong_hash(self):
        with tempfile.TemporaryDirectory() as d:
            make_folders(d)
            plan = make_plan_file(d, upper_sha(b"other"), upper_sha(b"live"))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = apply_reviewed.run(plan, True)
            self.assertEqual(code, 1, out.getvalue())
            self.assertIn("the plan says", out.getvalue())
            with open(os.path.join(d, "live", "a.md"), "rb") as fh:
                self.assertEqual(fh.read(), b"live")


class PlanFromDisk(Base):
    """`plan` without a manifest pins what is on disk now, for each target."""

    def setUp(self):
        super().setUp()
        put(self.base, "cand/a.txt", "new a\n")
        put(self.base, "cand/sub/b.txt", "new b\n")
        put(self.base, "live/a.txt", "old a\n")
        os.makedirs(os.path.join(self.base, "live2"))
        self.out = os.path.join(self.base, "PLAN.json")

    def make(self, *more, targets=("live", "live2")):
        argv = ["plan", "--candidate", os.path.join(self.base, "cand"), "--out", self.out]
        for t in targets:
            argv += ["--target", os.path.join(self.base, t)]
        return self.run_apply(*argv, *more)

    def test_each_target_keeps_its_own_live_hash_and_the_plan_applies(self):
        code, out = self.make()
        self.assertEqual(code, 0, out)
        with open(self.out, encoding="utf-8") as fh:
            plan = json.load(fh)
        self.assertEqual(plan["files"], [
            {"path": "a.txt", "candidate": sha("new a\n"), "live": [sha("old a\n"), "absent"]},
            {"path": "sub/b.txt", "candidate": sha("new b\n"), "live": "absent"}])
        self.assertEqual(plan["receipt"], "PLAN-receipt.json")
        code, out = self.run_apply("apply", self.out, "--write")
        self.assertEqual(code, 0, out)
        for t in ("live", "live2"):
            self.assertEqual(read(self.base, t + "/a.txt"), "new a\n")

    def test_a_live_file_that_appears_after_the_plan_stops(self):
        self.make()
        put(self.base, "live2/a.txt", "appeared since\n")
        code, out = self.run_apply("check", self.out)
        self.assertEqual(code, 1, out)
        self.assertIn("live a.txt in live2 is", out)
        self.assertEqual(self.run_apply("apply", self.out, "--write")[0], 1)
        self.assertEqual(read(self.base, "live/a.txt"), "old a\n")

    def test_file_picks_and_a_target_given_twice_is_planned_once(self):
        code, out = self.make("--file", "a.txt", targets=("live", "live"))
        self.assertEqual(code, 0, out)
        self.assertIn("1 files, 1 targets, 1 to write", out)

    def test_what_cannot_be_pinned_is_exit_2_and_no_plan(self):
        for name in ("missing.txt", "../a.txt", "/a.txt"):
            with self.subTest(name=name):
                code, out = self.make("--file", name)
                self.assertEqual(code, 2, out)
                self.assertFalse(os.path.lexists(self.out))
        put(self.base, "cand/.git/config", "x")
        self.assertEqual(self.make()[0], 2)

    def test_a_link_in_the_candidate_folder_is_refused_not_dropped(self):
        at = os.path.join(self.base, "cand", "linked")
        link(os.path.join(self.base, "live"), at)
        self.links.append(at)
        code, out = self.make()
        self.assertEqual(code, 2, out)
        self.assertIn("linked is a link", out)

    def test_out_is_never_written_over_a_file_that_is_not_a_plan(self):
        self.out = os.path.join(self.base, "live", "a.txt")
        code, out = self.make()
        self.assertEqual(code, 2, out)
        self.assertEqual(read(self.base, "live/a.txt"), "old a\n")

    def test_check_writes_nothing(self):
        self.make()
        code, out = self.run_apply("check", self.out)
        self.assertEqual(code, 0, out)
        self.assertIn("dry run clean", out)
        self.assertEqual(read(self.base, "live/a.txt"), "old a\n")
        self.assertEqual(sorted(os.listdir(self.base)), ["PLAN.json", "cand", "live", "live2"])

    def test_a_file_with_a_hard_link_is_noted(self):
        try:
            os.link(os.path.join(self.base, "live", "a.txt"), os.path.join(self.base, "twin.txt"))
        except OSError:
            self.skipTest("no hard links here")
        self.assertIn("another hard link", self.make()[1])


class LateBase(Base):
    """One changed file, and a way to change something between the checks and the write."""

    def setUp(self):
        super().setUp()
        put(self.base, "cand/a.txt", "new a\n")
        put(self.base, "live/a.txt", "old a\n")
        self.rows = [{"path": "a.txt", "candidate": sha("new a\n"), "live": sha("old a\n")}]

    def plan(self, **more):
        return self.write_plan(dict({"candidate": "cand", "targets": ["live"], "files": self.rows,
                                     "receipt": "out/receipt.json"}, **more))

    def write_with(self, change, plan=None):
        """Apply, with `change` run after every backup is made and before the first live write."""
        real = apply_reviewed.replace_file

        def late(*a):
            change()
            real(*a)
        with mock.patch.object(apply_reviewed, "replace_file", late):
            return self.run_apply("apply", plan or self.plan(), "--write")


class BetweenCheckAndWrite(LateBase):
    """What changes after the checks is caught before it can replace a live file."""

    def test_a_candidate_changed_late_never_reaches_the_live_file(self):
        code, out = self.write_with(lambda: put(self.base, "cand/a.txt", "sneaked in\n"))
        self.assertEqual(code, 3, out)
        self.assertEqual(read(self.base, "live/a.txt"), "old a\n")
        self.assertIn("candidate changed after the checks", self.receipt()["error"])
        self.assertIn("wrote 0; verified 0 of 1", out)

    def test_a_live_file_changed_late_is_kept(self):
        code, out = self.write_with(lambda: put(self.base, "live/a.txt", "someone's edit\n"))
        self.assertEqual(code, 3, out)
        self.assertEqual(read(self.base, "live/a.txt"), "someone's edit\n")

    def test_a_receipt_that_cannot_be_written_is_printed_and_exits_3(self):
        code, out = self.write_with(lambda: put(self.base, "out/receipt.json", "someone else's"))
        self.assertEqual(code, 3, out)
        self.assertIn("RECEIPT NOT WRITTEN", out)
        self.assertIn(sha("old a\n"), out)
        self.assertEqual(read(self.base, "out/receipt.json"), "someone else's")

    def test_a_left_over_temporary_file_stops_and_is_kept(self):
        put(self.base, "live/a.txt.apply-tmp", "left over")
        code, out = self.run_apply("apply", self.plan(), "--write")
        self.assertEqual(code, 1, out)
        self.assertIn(".apply-tmp exists", out)
        self.assertEqual(read(self.base, "live/a.txt.apply-tmp"), "left over")

    @unittest.skipIf(WIN, "POSIX file modes")
    def test_an_executable_stays_executable(self):
        os.chmod(os.path.join(self.base, "live", "a.txt"), 0o755)
        self.assertEqual(self.run_apply("apply", self.plan(), "--write")[0], 0)
        self.assertEqual(os.stat(os.path.join(self.base, "live", "a.txt")).st_mode & 0o777, 0o755)

    @unittest.skipIf(WIN, "file links need rights on Windows")
    def test_a_live_file_that_is_a_link_stops(self):
        os.rename(os.path.join(self.base, "live", "a.txt"), os.path.join(self.base, "live", "real.txt"))
        os.symlink("real.txt", os.path.join(self.base, "live", "a.txt"))
        code, out = self.run_apply("apply", self.plan(), "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("is a link", out)

    def test_two_rows_that_reach_one_file_through_a_link_stop(self):
        put(self.base, "cand/d/a.txt", "new a\n")
        put(self.base, "cand/e/a.txt", "other\n")
        put(self.base, "live/d/a.txt", "old a\n")
        at = os.path.join(self.base, "live", "e")
        link(os.path.join(self.base, "live", "d"), at)
        self.links.append(at)
        self.rows = [{"path": "d/a.txt", "candidate": sha("new a\n"), "live": sha("old a\n")},
                     {"path": "e/a.txt", "candidate": sha("other\n"), "live": sha("old a\n")}]
        code, out = self.run_apply("apply", self.plan(), "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("are the same live file", out)

    def test_a_file_and_a_folder_of_one_name_stop(self):
        self.rows = [{"path": "n", "candidate": sha("x"), "live": "absent"},
                     {"path": "n/m.txt", "candidate": sha("x"), "live": "absent"}]
        self.assertIn("needs a folder where the plan puts the file n", self.run_apply("check", self.plan())[1])

    def test_git_s_own_folder_is_refused(self):
        self.rows = [{"path": ".git/hooks/pre-commit", "candidate": sha("x"), "live": "absent"}]
        code, out = self.run_apply("check", self.plan())
        self.assertEqual(code, 1, out)
        self.assertIn("git's own", out)

    def test_a_receipt_on_a_listed_file_stops(self):
        self.rows.append({"path": "b.txt", "candidate": sha("b"), "live": "absent"})
        put(self.base, "cand/b.txt", "b")
        code, out = self.run_apply("apply", self.plan(receipt="live/b.txt"), "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("in the way", out)
        self.assertEqual(read(self.base, "live/a.txt"), "old a\n")

    def test_a_list_of_live_hashes_must_match_the_targets(self):
        self.rows[0]["live"] = [sha("old a\n"), "absent"]
        self.assertEqual(self.run_apply("check", self.plan())[0], 1)


class Hostile(LateBase):
    """Inputs that once got past a check, or ended in a traceback."""

    def test_a_target_inside_git_s_own_folder_is_refused(self):
        os.makedirs(os.path.join(self.base, "live", ".git", "hooks"))
        self.rows = [{"path": "hooks/pre-commit", "candidate": sha("x"), "live": "absent"}]
        put(self.base, "cand/hooks/pre-commit", "x")
        code, out = self.run_apply("apply", self.plan(targets=["live/.git"]), "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("git's own", out)
        self.assertEqual(os.listdir(os.path.join(self.base, "live", ".git", "hooks")), [])

    def test_a_link_that_leads_into_git_s_own_folder_is_refused(self):
        os.makedirs(os.path.join(self.base, "live", ".git", "hooks"))
        at = os.path.join(self.base, "live", "g")
        link(os.path.join(self.base, "live", ".git"), at)
        self.links.append(at)
        self.rows = [{"path": "g/hooks/pre-commit", "candidate": sha("x"), "live": "absent"}]
        put(self.base, "cand/g/hooks/pre-commit", "x")
        code, out = self.run_apply("apply", self.plan(), "--write")
        self.assertEqual(code, 1, out)
        self.assertEqual(os.listdir(os.path.join(self.base, "live", ".git", "hooks")), [])

    def test_a_folder_swapped_for_a_link_after_the_checks_is_not_written_through(self):
        os.makedirs(os.path.join(self.base, "live", "d"))
        os.makedirs(os.path.join(self.base, "outside"))
        put(self.base, "cand/d/n.txt", "new\n")
        self.rows = [{"path": "d/n.txt", "candidate": sha("new\n"), "live": "absent"}]
        at = os.path.join(self.base, "live", "d")

        def swap():
            os.rmdir(at)
            link(os.path.join(self.base, "outside"), at)
            self.links.append(at)
        code, out = self.write_with(swap)
        self.assertEqual(code, 3, out)
        self.assertEqual(os.listdir(os.path.join(self.base, "outside")), [])

    def test_folders_that_no_disk_can_name_are_a_stop_not_a_traceback(self):
        for bad in ["r\0x"] + ([] if WIN else ["r\ud800x"]):
            for more in ({"receipt": bad}, {"candidate": bad}, {"targets": [bad]}):
                with self.subTest(more=ascii(more)):
                    code, out = self.run_apply("apply", self.plan(**more), "--write")
                    self.assertEqual(code, 1, out)
                    self.assertIn("names no", out)
        self.assertEqual(read(self.base, "live/a.txt"), "old a\n")

    def test_a_name_too_long_for_the_temporary_file_stops_before_any_write(self):
        name = "z" * 250
        put(self.base, "cand/" + name, "x")
        self.rows.append({"path": name, "candidate": sha("x"), "live": "absent"})
        code, out = self.run_apply("apply", self.plan(), "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("too long", out)
        self.assertEqual(read(self.base, "live/a.txt"), "old a\n")

    def test_an_interrupted_write_still_leaves_a_receipt(self):
        put(self.base, "cand/b.txt", "new b\n")
        self.rows.append({"path": "b.txt", "candidate": sha("new b\n"), "live": "absent"})
        real = apply_reviewed.replace_file

        def stop_at_b(src, dst, *more):
            if dst.endswith("b.txt"):
                raise KeyboardInterrupt
            real(src, dst, *more)
        with mock.patch.object(apply_reviewed, "replace_file", stop_at_b):
            code, out = self.run_apply("apply", self.plan(), "--write")
        self.assertEqual(code, 3, out)
        self.assertIn("interrupted", self.receipt()["error"])
        self.assertEqual([r["after"] for r in self.receipt()["rows"]], [sha("new a\n"), "absent"])

    @unittest.skipUnless(hasattr(os, "geteuid") and os.geteuid() == 0, "only root can give a file to another user")
    def test_the_owner_of_a_replaced_file_is_kept(self):
        p = os.path.join(self.base, "live", "a.txt")
        os.chown(p, 1234, 1235)
        os.chmod(p, 0o640)
        self.assertEqual(self.run_apply("apply", self.plan(), "--write")[0], 0)
        st = os.stat(p)
        self.assertEqual((st.st_uid, st.st_gid, st.st_mode & 0o777), (1234, 1235, 0o640))

    @unittest.skipIf(GIT is None, "git is not installed")
    def test_a_tracked_file_that_was_deleted_and_not_committed_stops(self):
        make_repo(os.path.join(self.base, "live"), {"a.txt": "old a\n"})
        head = git(os.path.join(self.base, "live"), "rev-parse", "HEAD")
        os.remove(os.path.join(self.base, "live", "a.txt"))
        self.rows[0]["live"] = "absent"
        code, out = self.run_apply("apply", self.plan(targets=[{"path": "live", "head": head}]), "--write")
        self.assertEqual(code, 1, out)
        self.assertIn("uncommitted", out)

    @unittest.skipIf(GIT is None or WIN, "needs git, and Windows allows no * in a name")
    def test_the_printed_rollback_touches_only_the_written_file(self):
        live = os.path.join(self.base, "live")
        make_repo(live, {"a*.txt": "old\n", "a.txt": "old a\n"})
        put(self.base, "cand/a*.txt", "new\n")
        self.rows = [{"path": "a*.txt", "candidate": sha("new\n"), "live": sha("old\n")}]
        code, out = self.run_apply("apply", self.plan(targets=[{"path": "live", "head": git(live, "rev-parse", "HEAD")}]),
                                   "--write")
        self.assertEqual(code, 0, out)
        put(live, "a.txt", "someone's edit\n")
        line = [n for n in out.splitlines() if n.startswith("rollback: ")][0]
        subprocess.run(line[len("rollback: "):], shell=True, env=ENV, check=True, capture_output=True)
        self.assertEqual(read(live, "a*.txt"), "old\n")
        self.assertEqual(read(live, "a.txt"), "someone's edit\n")

    @unittest.skipIf(WIN, "file links need rights on Windows")
    def test_a_plain_name_that_links_to_a_secret_is_never_opened(self):
        put(self.base, "cand/.env", "MADE=up\n")
        os.remove(os.path.join(self.base, "cand", "a.txt"))
        os.symlink(".env", os.path.join(self.base, "cand", "a.txt"))
        code, out = self.run_apply("check", self.plan())
        self.assertEqual(code, 1, out)
        self.assertIn("never-open", out)

    def test_a_receipt_with_a_never_open_name_stops(self):
        code, out = self.run_apply("apply", self.plan(receipt="out/.env"), "--write")
        self.assertEqual(code, 1, out)
        self.assertEqual(read(self.base, "live/a.txt"), "old a\n")

    def test_a_plan_that_gives_a_key_twice_stops(self):
        p = self.plan()
        with open(p, encoding="utf-8") as fh:
            text = fh.read()
        with open(p, "w", encoding="utf-8") as fh:
            fh.write('{"targets": ["elsewhere"], ' + text[1:])
        code, out = self.run_apply("check", p)
        self.assertEqual(code, 1, out)
        self.assertIn("given twice", out)

    @unittest.skipIf(WIN, "POSIX file modes")
    def test_a_copy_left_after_a_stop_is_readable_by_its_owner_only(self):
        self.write_with(lambda: put(self.base, "live/a.txt", "someone's edit\n"))
        self.assertEqual(os.stat(os.path.join(self.base, "live", "a.txt.apply-tmp")).st_mode & 0o777, 0o600)

    def test_a_manifest_row_is_never_dropped_or_guessed(self):
        h, g = sha("new a\n"), sha("old a\n")
        good = "| `a.txt` | %s | %s |\n" % (h, g)
        put(self.base, "cand/b.txt", "new a\n")
        put(self.base, "live/b.txt", "old a\n")
        for row, want in (("`b.txt` | %s | %s" % (h, g), 0),                     # no pipe at the start: still a row
                          ("| **`b.txt`** | %s | %s |" % (h[:-1], g[:-1]), 1),   # both hashes one digit short
                          ("| `b.txt` | %s or %s | %s |" % (h, g, g), 1),        # which one was reviewed?
                          ("| `b.txt` and `c.txt` | %s | %s |" % (h, g), 1)):    # which file?
            with self.subTest(row=row[:30]):
                put(self.base, "M.md", good + row + "\n")
                code, out = self.run_apply("plan", os.path.join(self.base, "M.md"), "--candidate",
                                           os.path.join(self.base, "cand"), "--target", os.path.join(self.base, "live"),
                                           "--out", os.path.join(self.base, "P.json"))
                self.assertEqual(code, want, out)
                self.assertEqual("BAD ROW" in out, bool(want), out)
                with open(os.path.join(self.base, "P.json"), encoding="utf-8") as fh:
                    self.assertEqual(len(json.load(fh)["files"]), 2)


class NeverOpen(unittest.TestCase):
    def test_names_that_hold_secrets_are_closed_and_code_about_them_is_open(self):
        for name in (".env", ".env.local", "prod.env", "credentials", "credentials.json", "api-secret.txt", "secrets.yaml",
                     "server.pem", "server.key", "id_rsa", "id_ed25519.pub", ".netrc", ".npmrc", "auth.json", "Login Data",
                     ".ssh/config", "deploy_key", "client_secret_1.json", "prod.tfvars", ".envrc", ".env-prod", ".env_local",
                     ".vault-token", "passwords.txt"):
            self.assertTrue(apply_reviewed.never_open(os.path.join("x", *name.split("/"))), name)
        for name in ("env", "environment.md", ".env.example", ".env-example", "secrets.py", "credentials.ts", "my-auth.js", "keys.md",
                     "secretary.txt", "monkey.txt", "tokens.json"):
            self.assertFalse(apply_reviewed.never_open(os.path.join("x", name)), name)


class CommandLine(unittest.TestCase):
    def test_help_and_a_missing_command(self):
        script = apply_reviewed.__file__
        done = subprocess.run([sys.executable, "-I", "-B", script, "--help"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("reviewed candidate files", done.stdout)
        self.assertEqual(subprocess.run([sys.executable, "-I", "-B", script], capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
