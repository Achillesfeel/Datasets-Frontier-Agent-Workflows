"""Tests for proof.py: a hash list of files and folders, checked later or against a copy. Made-up folders only. Offline."""
import contextlib
import hashlib
import io
import os
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock
import sys

import proof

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


FILES = {"plan.md": b"the plan\n", "notes/a.txt": b"alpha\n", "notes/deep/b.txt": b"beta\n"}


def run(*argv):
    with redirect_stdout(io.StringIO()) as out:
        code = proof.main(list(argv))
    return code, out.getvalue()


def plant(root, files=FILES):
    for rel, data in files.items():
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(data)


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        self.src = os.path.join(self.tmp, "work")
        plant(self.src)
        self.list = os.path.join(self.tmp, "before.tsv")

    def take(self, *paths):
        code, out = run("take", *(paths or (self.src,)), "--out", self.list)
        self.assertEqual(code, 0, out)
        return out


class Take(Base):
    def test_take_lists_every_file_with_its_hash_and_size(self):
        out = self.take()
        self.assertIn("3 files listed", out)
        with open(self.list, encoding="utf-8") as fh:
            rows = [line.rstrip("\n").split("\t") for line in fh]
        self.assertEqual(rows[0], ["root", "path", "sha256", "bytes"])
        self.assertEqual(rows[1][1:], ["/", "folder", "0"], "the folder itself has a row, so an empty one is still listed")
        self.assertEqual(sorted(r[1:] for r in rows[2:]),
                         sorted([rel, hashlib.sha256(data).hexdigest(), str(len(data))] for rel, data in FILES.items()))
        self.assertEqual({r[0] for r in rows[1:]}, {os.path.abspath(self.src)})

    def test_check_says_unchanged_when_nothing_was_touched(self):
        self.take()
        code, out = run("check", self.list)
        self.assertEqual(code, 0, out)
        self.assertIn("unchanged | same 3 of 3 | changed 0 | gone 0 | new 0", out)
        self.assertTrue(out.strip().endswith("everything unchanged: yes"), out)

    def test_one_file_can_be_listed_beside_a_folder(self):
        single = os.path.join(self.tmp, "memory.md")
        with open(single, "wb") as fh:
            fh.write(b"one file\n")
        self.assertIn("4 files listed", self.take(self.src, single))
        self.assertEqual(run("check", self.list)[0], 0)
        with open(single, "ab") as fh:
            fh.write(b"edited\n")
        code, out = run("check", self.list)
        self.assertEqual(code, 1, out)
        self.assertIn("changed: memory.md", out)


class Check(Base):
    def test_a_changed_a_gone_and_a_new_file_are_each_named(self):
        self.take()
        with open(os.path.join(self.src, "plan.md"), "wb") as fh:
            fh.write(b"the plan, edited\n")
        os.remove(os.path.join(self.src, "notes", "a.txt"))
        plant(self.src, {"notes/stray.txt": b"x"})
        code, out = run("check", self.list)
        self.assertEqual(code, 1, out)
        self.assertIn("CHANGED | same 1 of 3 | changed 1 | gone 1 | new 1", out)
        for line in ("changed: plan.md", "gone: notes/a.txt", "new: notes/stray.txt"):
            self.assertIn(line, out)
        self.assertTrue(out.strip().endswith("everything unchanged: NO"), out)

    def test_a_copy_made_elsewhere_is_proved_whole_against_the_list(self):
        self.take()
        copy = os.path.join(self.tmp, "copy")
        shutil.copytree(self.src, copy)
        code, out = run("check", self.list, "--at", copy)
        self.assertEqual(code, 0, out)
        self.assertIn("same 3 of 3", out)
        os.remove(os.path.join(copy, "notes", "deep", "b.txt"))
        code, out = run("check", self.list, "--at", copy)
        self.assertEqual(code, 1, out)
        self.assertIn("gone: notes/deep/b.txt", out)

    def test_a_file_name_that_looks_like_a_token_is_still_named_in_full(self):
        # a git object, a cache entry: the name is a path
        name = "objects/" + "ab12cd34" * 5
        plant(self.src, {name: b"one\n"})
        self.take()
        plant(self.src, {name: b"two\n"})
        code, out = run("check", self.list)
        self.assertEqual(code, 1, out)
        self.assertIn("changed: " + name, out)

    def test_at_needs_a_list_of_one_folder(self):
        other = os.path.join(self.tmp, "other")
        plant(other, {"x.txt": b"x"})
        self.take(self.src, other)
        code, out = run("check", self.list, "--at", self.src)
        self.assertEqual(code, 2, out)
        self.assertIn("cannot decide", out)


class Refuse(Base):
    def test_take_does_not_write_over_a_list_that_exists(self):
        self.take()
        with open(self.list, "rb") as fh:
            before = fh.read()
        plant(self.src, {"later.txt": b"later"})
        code, out = run("take", self.src, "--out", self.list)
        self.assertEqual(code, 2, out)
        with open(self.list, "rb") as fh:
            self.assertEqual(fh.read(), before)

    def test_take_does_not_put_the_list_inside_what_it_lists(self):
        inside = os.path.join(self.src, "notes", "list.tsv")
        code, out = run("take", self.src, "--out", inside)
        self.assertEqual(code, 2, out)
        self.assertFalse(os.path.exists(inside))

    def test_a_never_open_name_is_listed_and_not_hashed(self):
        plant(self.src, {"notes/credentials.txt": b"made-up line\n"})
        out = self.take()
        self.assertIn("3 files listed", out)
        self.assertIn("1 never-open name left unopened", out)
        with open(self.list, encoding="utf-8") as fh:
            row = [line for line in fh if "credentials.txt" in line][0].rstrip("\n").split("\t")
        self.assertEqual(row[1:], ["notes/credentials.txt", "never-open", "0"])
        code, out = run("check", self.list)
        self.assertEqual(code, 0, out)
        self.assertIn("never-open, not hashed 1", out)

    def test_a_never_open_folder_is_not_listed_at_all(self):
        never = os.path.join(self.tmp, ".ssh")
        plant(never, {"a.txt": b"made-up\n"})  # it is there, so only the never-open rule can refuse it
        code, out = run("take", never, "--out", self.list)
        self.assertEqual(code, 2, out)
        self.assertIn("never-open", out)
        self.assertFalse(os.path.exists(self.list))

    def test_a_never_open_name_that_goes_or_appears_is_named_without_being_opened(self):
        plant(self.src, {"notes/credentials.txt": b"made-up line\n"})
        self.take()
        os.remove(os.path.join(self.src, "notes", "credentials.txt"))
        plant(self.src, {"notes/credentials-2.txt": b"another made-up line\n"})
        code, out = run("check", self.list)
        self.assertEqual(code, 1, out)
        self.assertIn("gone: notes/credentials.txt", out)
        self.assertIn("new: notes/credentials-2.txt", out)

    def test_an_empty_folder_is_still_held_to_its_list(self):
        empty = os.path.join(self.tmp, "inbox")
        os.makedirs(empty)
        self.assertIn("0 files listed", self.take(empty))
        self.assertEqual(run("check", self.list)[0], 0)
        plant(empty, {"arrived.txt": b"x"})
        code, out = run("check", self.list)
        self.assertEqual(code, 1, out)
        self.assertIn("new: arrived.txt", out)

    def test_a_list_that_names_no_place_is_cannot_decide(self):
        with open(self.list, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("root\tpath\tsha256\tbytes\n")
        code, out = run("check", self.list)
        self.assertEqual(code, 2, out)
        self.assertIn("cannot decide", out)

    def test_a_list_that_cannot_be_written_is_exit_2_and_leaves_nothing(self):
        out_file = os.path.join(self.tmp, "no-such-folder", "list.tsv")
        code, out = run("take", self.src, "--out", out_file)
        self.assertEqual(code, 2, out)
        self.assertFalse(os.path.exists(os.path.dirname(out_file)))

    def link(self, target, at):
        if os.name == "nt":
            import _winapi
            _winapi.CreateJunction(target, at)  # a junction needs no privilege; a symlink does
        else:
            os.symlink(target, at, target_is_directory=True)

    def test_the_list_may_not_reach_the_listed_folder_through_a_link(self):
        alias = os.path.join(self.tmp, "alias")
        self.link(self.src, alias)
        code, out = run("take", self.src, "--out", os.path.join(alias, "notes", "list.tsv"))
        self.assertEqual(code, 2, out)
        self.assertFalse(os.path.exists(os.path.join(self.src, "notes", "list.tsv")))

    def test_a_folder_given_as_a_link_is_not_followed(self):
        alias = os.path.join(self.tmp, "alias")
        self.link(self.src, alias)
        code, out = run("take", alias, "--out", self.list)
        self.assertEqual(code, 2, out)
        self.assertIn("link", out)
        self.assertFalse(os.path.exists(self.list))

    def test_at_a_folder_that_is_not_there_is_cannot_decide_not_all_gone(self):
        self.take()
        code, out = run("check", self.list, "--at", os.path.join(self.tmp, "typo"))
        self.assertEqual(code, 2, out)
        self.assertNotIn("gone:", out)

    def test_a_missing_path_is_cannot_decide(self):
        code, out = run("take", os.path.join(self.tmp, "nowhere"), "--out", self.list)
        self.assertEqual(code, 2, out)
        self.assertFalse(os.path.exists(self.list))

    def test_a_link_in_the_folder_is_cannot_decide(self):
        target = os.path.join(self.tmp, "elsewhere")
        plant(target, {"x.txt": b"x"})
        self.link(target, os.path.join(self.src, "link"))
        code, out = run("take", self.src, "--out", self.list)
        self.assertEqual(code, 2, out)
        self.assertIn("link", out)
        self.assertFalse(os.path.exists(self.list))

    def test_a_damaged_list_is_cannot_decide(self):
        self.take()
        with open(self.list, "a", encoding="utf-8", newline="\n") as fh:
            fh.write("only\ttwo cells\n")
        code, out = run("check", self.list)
        self.assertEqual(code, 2, out)
        self.assertIn("cannot decide", out)


class SideEffects(Base):
    """A run's side effects by script: git status, pack counts and the file list, held to allowed places."""

    def repo(self, config=""):
        path = make_repo(os.path.join(self.tmp, "repo"), {"a.txt": "a\n"}, config=config)
        return os.path.abspath(path)

    def test_a_change_in_git_status_is_named(self):
        repo = self.repo()
        self.take(self.src, "--git", repo)
        self.assertEqual(run("check", self.list)[0], 0)
        write(repo, {"stray.txt": "x"})
        code, out = run("check", self.list)
        self.assertEqual(code, 1, out)
        self.assertIn("new: status ?? stray.txt", out)

    def test_a_new_pack_is_named_by_the_pack_count(self):
        repo = self.repo()
        self.take(self.src, "--git", repo)
        git(repo, "repack", "-a", "-d", "-q")
        code, out = run("check", self.list)
        self.assertEqual(code, 1, out)
        self.assertIn("changed: packs 0 -> 1", out)

    def test_git_on_a_folder_that_is_not_a_repository_is_cannot_decide(self):
        code, out = run("take", self.src, "--git", self.src, "--out", self.list)
        self.assertEqual(code, 2, out)
        self.assertFalse(os.path.exists(self.list))

    def test_git_on_a_folder_inside_a_repository_is_cannot_decide_not_the_parents_state(self):
        repo = self.repo()
        write(repo, {"sub/b.txt": "b"})
        code, out = run("take", self.src, "--git", os.path.join(repo, "sub"), "--out", self.list)
        self.assertEqual(code, 2, out)
        self.assertIn("not the top of a repository", out)

    def test_git_is_not_run_where_the_repository_config_would_run_a_program(self):
        repo = self.repo()
        with open(os.path.join(repo, ".git", "config"), "a", newline="\n") as fh:
            fh.write('[filter "x"]\n\tclean = cat\n')
        code, out = run("take", self.src, "--git", repo, "--out", self.list)
        self.assertEqual(code, 2, out)
        self.assertIn("run a program", out)
        self.assertFalse(os.path.exists(self.list))

    def test_a_change_inside_an_allowed_place_is_shown_and_not_flagged(self):
        self.take()
        plant(self.src, {"notes/new.txt": b"x"})
        code, out = run("check", self.list, "--allow", os.path.join(self.src, "notes"))
        self.assertEqual(code, 0, out)
        self.assertIn("allowed, new: notes/new.txt", out)

    def test_a_change_outside_the_allowed_places_is_still_flagged(self):
        self.take()
        plant(self.src, {"notes/new.txt": b"x", "plan.md": b"edited\n"})
        code, out = run("check", self.list, "--allow", os.path.join(self.src, "notes"))
        self.assertEqual(code, 1, out)
        self.assertIn("    changed: plan.md", out)
        self.assertIn("allowed, new: notes/new.txt", out)

    def test_a_git_status_change_inside_an_allowed_file_is_not_flagged(self):
        repo = self.repo()
        self.take(self.src, "--git", repo)
        write(repo, {"a.txt": "edited\n"})
        code, out = run("check", self.list, "--allow", os.path.join(repo, "a.txt"))
        self.assertEqual(code, 0, out)
        self.assertIn("allowed, new: status  M a.txt", out)

    def test_a_git_status_line_that_goes_is_named(self):
        repo = self.repo()
        write(repo, {"a.txt": "edited\n"})
        self.take(self.src, "--git", repo)
        write(repo, {"a.txt": "a\n"})
        code, out = run("check", self.list)
        self.assertEqual(code, 1, out)
        self.assertIn("gone: status  M a.txt", out)

    def test_a_rename_out_of_an_allowed_place_is_flagged(self):
        repo = self.repo()
        write(repo, {"d/b.txt": "b\n"})
        git(repo, "add", "d/b.txt")
        git(repo, "commit", "-q", "-m", "add b")
        self.take(self.src, "--git", repo)
        git(repo, "mv", "d/b.txt", "c.txt")
        code, out = run("check", self.list, "--allow", os.path.join(repo, "d"))
        self.assertEqual(code, 1, out)
        self.assertIn("    new: status R  d/b.txt -> c.txt", out)


class Growth(Base):
    def test_check_says_how_much_a_place_has_grown(self):
        self.take()
        plant(self.src, {"notes/a.txt": b"alpha and more\n", "added.bin": b"12345"})
        code, out = run("check", self.list)
        self.assertEqual(code, 1, out)
        self.assertIn(" | grew 14 bytes", out)

    def test_check_says_how_much_a_place_has_shrunk(self):
        self.take()
        os.remove(os.path.join(self.src, "plan.md"))
        code, out = run("check", self.list)
        self.assertIn(" | shrank 9 bytes", out)


class ListInsideTheRepository(unittest.TestCase):
    """A list that `take --git REPO` writes inside REPO must not come back from `check` as a new untracked git status
    line, so a repository nothing touched still exits 0."""

    def taken(self, tmp):
        """A new repository with one untracked folder, and the list of it written at the top of the repository."""
        repo = os.path.join(tmp, "repo")
        os.makedirs(os.path.join(repo, "src"))
        with open(os.path.join(repo, "src", "a.txt"), "w", encoding="utf-8") as fh:
            fh.write("a\n")
        self.assertEqual(proof.git(tmp, "init", "-q", repo)[0], 0)
        out = os.path.join(repo, "before.tsv")
        code, message = proof.take([os.path.join(repo, "src")], out, [repo])
        self.assertEqual(code, 0, message)
        self.assertTrue(os.path.isfile(out))
        return repo, out

    def test_a_list_inside_the_git_repository_is_not_reported_as_a_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, out = self.taken(tmp)
            code, lines = proof.check(out)
            self.assertEqual(code, 0, lines)
            self.assertFalse(any("before.tsv" in line for line in lines), lines)
            self.assertEqual(lines[-1], "everything unchanged: yes")

    def test_another_new_file_in_the_repository_is_still_flagged_and_the_list_is_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, out = self.taken(tmp)
            with open(os.path.join(repo, "made_by_the_run.txt"), "w", encoding="utf-8") as fh:
                fh.write("new\n")
            code, lines = proof.check(out)
            self.assertEqual(code, 1, lines)
            self.assertTrue(any(line.endswith("new: status ?? made_by_the_run.txt") for line in lines), lines)
            self.assertFalse(any("before.tsv" in line for line in lines), lines)
            self.assertEqual(lines[-1], "everything unchanged: NO")


@unittest.skipUnless(shutil.which("git"), "needs git")
class EmptyDotGit(unittest.TestCase):
    """`--git` on a folder whose `.git` is an empty folder, inside another repository, must be "cannot decide", not
    the outer repository's state under the inner folder's name."""

    def init(self, folder):
        os.makedirs(folder, exist_ok=True)
        code, text = proof.git(folder, "init", "-q")
        self.assertEqual(code, 0, text)

    def outer_repository(self, d):
        """A repository with one untracked file of its own."""
        outer = os.path.join(d, "outer")
        self.init(outer)
        with open(os.path.join(outer, "note.txt"), "w", encoding="utf-8") as fh:
            fh.write("the outer repository's own file\n")
        return outer

    def test_take_on_an_empty_dot_git_is_cannot_decide_and_writes_no_list(self):
        with tempfile.TemporaryDirectory() as d:
            sub = os.path.join(self.outer_repository(d), "sub")
            os.makedirs(os.path.join(sub, ".git"))
            out = os.path.join(d, "list.tsv")
            code, message = proof.take([], out, [sub])
            self.assertEqual(code, 2, message)
            self.assertFalse(os.path.lexists(out))

    def test_a_real_inner_repository_is_listed_and_check_is_cannot_decide_once_its_dot_git_is_empty(self):
        with tempfile.TemporaryDirectory() as d:
            sub = os.path.join(self.outer_repository(d), "sub")
            self.init(sub)
            out = os.path.join(d, "list.tsv")
            code, message = proof.take([], out, [sub])
            self.assertEqual(code, 0, message)
            code, lines = proof.check(out)
            self.assertEqual(code, 0, lines)
            os.rename(os.path.join(sub, ".git"), os.path.join(d, "moved"))
            os.mkdir(os.path.join(sub, ".git"))
            code, lines = proof.check(out)
            self.assertEqual(code, 2, lines)


UNCHANGED = "%s: unchanged | same 1 of 1 | changed 0 | gone 0 | new 0"  # and no byte note after it


def plant_one(folder):
    os.makedirs(folder)
    path = os.path.join(folder, "a.txt")
    with open(path, "wb") as fh:
        fh.write(b"twelve bytes")
    return path


class PlaceGivenTwice(unittest.TestCase):
    """A place given twice to `take` must be listed once, so an untouched place is not counted twice and `check` does
    not say it shrank."""

    def test_a_folder_given_in_two_spellings_is_listed_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "work")
            plant_one(folder)
            out = os.path.join(tmp, "list.tsv")
            code, message = proof.take([folder, folder + os.sep], out)
            self.assertEqual(code, 0, message)
            self.assertIn(" 1 files listed", message)
            code, lines = proof.check(out)
            self.assertEqual(code, 0, lines)
            self.assertEqual(lines[0], UNCHANGED % os.path.abspath(folder))

    def test_one_file_given_in_two_spellings_is_listed_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = os.path.join(tmp, "work")
            path = plant_one(folder)
            out = os.path.join(tmp, "list.tsv")
            code, message = proof.take([path, os.path.join(folder, ".", "a.txt")], out)
            self.assertEqual(code, 0, message)
            self.assertIn(" 1 files listed", message)
            code, lines = proof.check(out)
            self.assertEqual(code, 0, lines)
            self.assertEqual(lines[0], UNCHANGED % os.path.abspath(path))

    def test_a_whole_copy_of_a_folder_given_twice_has_not_shrunk(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder, copy = os.path.join(tmp, "work"), os.path.join(tmp, "copy")
            plant_one(folder)
            plant_one(copy)
            out = os.path.join(tmp, "list.tsv")
            code, message = proof.take([folder, folder], out)
            self.assertEqual(code, 0, message)
            code, lines = proof.check(out, copy)
            self.assertEqual(code, 0, lines)
            self.assertEqual(lines[0], UNCHANGED % os.path.abspath(copy))


def write_text(*parts):
    with open(os.path.join(*parts), "w", encoding="utf-8") as fh:
        fh.write("some text\n")


@unittest.skipUnless(shutil.which("git"), "needs git")
class UntrackedFolder(unittest.TestCase):
    """`check` must name a new file in a folder git already showed as untracked."""

    def repo_in(self, d):
        """A new repository in d with one untracked folder, loose, that already holds a file."""
        repo = os.path.join(d, "repo")
        self.assertEqual(proof.git(d, "init", "-q", repo)[0], 0)
        os.makedirs(os.path.join(repo, "loose"))
        write_text(repo, "loose", "a.txt")
        return repo

    def take_clean(self, repo, out):
        """Take the list, and see that a check with nothing touched is clean."""
        code, message = proof.take([], out, [repo])
        self.assertEqual(code, 0, message)
        code, lines = proof.check(out)
        self.assertEqual(code, 0, lines)

    def test_a_new_file_in_a_folder_already_untracked_is_named(self):
        with tempfile.TemporaryDirectory() as d:
            repo, out = self.repo_in(d), os.path.join(d, "list.tsv")
            self.take_clean(repo, out)
            write_text(repo, "loose", "b.txt")
            code, lines = proof.check(out)
            self.assertEqual(code, 1, lines)
            self.assertIn("    new: status ?? loose/b.txt", lines)

    def test_a_new_file_is_named_where_the_config_hides_untracked_files(self):
        with tempfile.TemporaryDirectory() as d:
            repo, out = self.repo_in(d), os.path.join(d, "list.tsv")
            self.assertEqual(proof.git(repo, "config", "status.showUntrackedFiles", "no")[0], 0)
            self.take_clean(repo, out)
            write_text(repo, "new.txt")
            code, lines = proof.check(out)
            self.assertEqual(code, 1, lines)
            self.assertIn("    new: status ?? new.txt", lines)

    def test_a_list_kept_in_the_untracked_folder_is_not_named_but_a_new_file_beside_it_is(self):
        with tempfile.TemporaryDirectory() as d:
            repo = self.repo_in(d)
            out = os.path.join(repo, "loose", "list.tsv")
            self.take_clean(repo, out)
            write_text(repo, "loose", "b.txt")
            code, lines = proof.check(out)
            self.assertEqual(code, 1, lines)
            self.assertEqual([ln for ln in lines if ln.startswith("    ")], ["    new: status ?? loose/b.txt"])


class FileNowALink(unittest.TestCase):
    """`check` must not follow a listed file that has become a link and call it unchanged."""

    def listed_file(self, d):
        """(the file, its list) after `take` of one file in the folder d."""
        f, out = os.path.join(d, "a.txt"), os.path.join(d, "list.tsv")
        with open(f, "wb") as fh:
            fh.write(b"same bytes")
        code, message = proof.take([f], out)
        self.assertEqual(code, 0, message)
        return f, out

    def test_a_listed_file_that_is_now_a_reparse_point_is_cannot_decide(self):
        # simulated, so it also runs on a computer where symlinks cannot be made
        with tempfile.TemporaryDirectory() as d:
            f, out = self.listed_file(d)
            root = os.path.normcase(os.path.abspath(f))
            with mock.patch.object(proof, "is_reparse", side_effect=lambda p: os.path.normcase(p) == root):
                code, lines = proof.check(out)
            self.assertEqual(code, 2, lines)
            self.assertIn("link or junction", lines[0])

    def test_a_listed_file_moved_away_and_linked_back_is_cannot_decide(self):
        with tempfile.TemporaryDirectory() as d:
            f, out = self.listed_file(d)
            moved = os.path.join(d, "b.txt")
            os.replace(f, moved)
            try:
                os.symlink(moved, f)
            except (OSError, NotImplementedError) as e:
                self.skipTest("symlinks cannot be made here: %s" % e)
            code, lines = proof.check(out)
            self.assertEqual(code, 2, lines)
            self.assertIn("link or junction", lines[0])

    def test_an_ordinary_listed_file_is_still_unchanged_and_then_gone(self):
        with tempfile.TemporaryDirectory() as d:
            f, out = self.listed_file(d)
            code, lines = proof.check(out)
            self.assertEqual(code, 0, lines)
            self.assertIn("unchanged | same 1 of 1", lines[0])
            os.remove(f)
            code, lines = proof.check(out)
            self.assertEqual(code, 1, lines)
            self.assertIn("gone 1", lines[0])


class EmptyFolderGone(unittest.TestCase):
    """`check` must not say "unchanged" when a listed empty folder is gone."""

    def take_empty(self, d):
        """An empty folder in d and the list taken of it, as (folder, list)."""
        root, listed = os.path.join(d, "out"), os.path.join(d, "list.tsv")
        os.mkdir(root)
        code, message = proof.take([root], listed)
        self.assertEqual(code, 0, message)
        return root, listed

    def test_a_listed_empty_folder_that_is_removed_is_gone(self):
        with tempfile.TemporaryDirectory() as d:
            root, listed = self.take_empty(d)
            self.assertEqual(proof.check(listed)[0], 0)  # still there and still empty: unchanged
            os.rmdir(root)
            code, lines = proof.check(listed)
            self.assertEqual(code, 1, lines)
            self.assertIn("    gone: /", lines)
            self.assertEqual(lines[-1], "everything unchanged: NO")

    def test_a_listed_empty_folder_replaced_by_a_file_is_gone(self):
        with tempfile.TemporaryDirectory() as d:
            root, listed = self.take_empty(d)
            os.rmdir(root)
            with open(root, "wb") as fh:
                fh.write(b"now a file")
            code, lines = proof.check(listed)
            self.assertEqual(code, 1, lines)
            self.assertEqual(lines[-1], "everything unchanged: NO")

    def test_allow_is_held_against_the_removed_folder_itself(self):
        with tempfile.TemporaryDirectory() as d:
            root, listed = self.take_empty(d)
            os.rmdir(root)
            code, lines = proof.check(listed, allow=[root])
            self.assertEqual(code, 0, lines)
            self.assertIn("    allowed, gone: /", lines)
            code, lines = proof.check(listed, allow=[os.path.join(d, "other")])
            self.assertEqual(code, 1, lines)


class EmptyAllow(unittest.TestCase):
    """`check --allow ""` must be refused, not read as the whole current folder."""

    def check_after_a_change(self, *allow):
        """(exit code, output) of `check`, run from the folder above a listed folder with one changed file."""
        here = os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            top = os.path.realpath(d)  # the spelling the current folder will have
            root = os.path.join(top, "work")
            os.mkdir(root)
            with open(os.path.join(root, "a.txt"), "w") as fh:
                fh.write("one")
            made = os.path.join(top, "list.tsv")
            code, message = proof.take([root], made)
            self.assertEqual(code, 0, message)
            with open(os.path.join(root, "a.txt"), "w") as fh:
                fh.write("two!")
            args = ["check", made]
            for value in allow:
                args += ["--allow", value]
            out = io.StringIO()
            os.chdir(top)
            try:
                with contextlib.redirect_stdout(out):
                    code = proof.main(args)
            finally:
                os.chdir(here)  # before the folder is removed: Windows keeps a current folder in use
        return code, out.getvalue()

    def test_an_empty_allow_value_is_refused(self):
        code, text = self.check_after_a_change("")
        self.assertEqual(code, 2, text)
        self.assertIn("--allow", text)

    def test_an_empty_allow_value_beside_a_real_one_is_refused(self):
        code, text = self.check_after_a_change("elsewhere", "")
        self.assertEqual(code, 2, text)

    def test_the_current_folder_can_still_be_allowed_by_name(self):
        code, text = self.check_after_a_change(".")
        self.assertEqual(code, 0, text)
        self.assertIn("allowed, changed: a.txt", text)


class Edges(Base):
    def test_the_last_line_says_when_a_name_was_not_hashed(self):
        plant(self.src, {".env": b"MADE=up\n"})
        self.take()
        plant(self.src, {".env": b"MADE=differently\n"})
        code, out = run("check", self.list)
        self.assertEqual(code, 0, out)
        self.assertTrue(out.strip().endswith("everything unchanged: yes (1 never-open name not hashed)"), out)

    @unittest.skipIf(os.name == "nt", "Windows allows no such name")
    def test_a_name_that_would_break_the_list_is_cannot_decide(self):
        plant(self.src, {"a\tb.txt": b"x"})
        code, out = run("take", self.src, "--out", self.list)
        self.assertEqual(code, 2, out)
        self.assertFalse(os.path.exists(self.list))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "needs a named pipe")
    def test_a_named_pipe_is_cannot_decide_and_does_not_hang(self):
        os.mkfifo(os.path.join(self.src, "pipe"))
        code, out = run("take", self.src, "--out", self.list)
        self.assertEqual(code, 2, out)
        self.assertIn("not a plain file", out)

    def test_allow_does_not_cover_a_neighbour_whose_name_starts_the_same(self):
        plant(self.src, {"out/a.txt": b"1", "out2/a.txt": b"1"})
        self.take()
        plant(self.src, {"out2/a.txt": b"2"})
        code, out = run("check", self.list, "--allow", os.path.join(self.src, "out"))
        self.assertEqual(code, 1, out)

    def test_a_listed_folder_moved_away_and_linked_back_is_cannot_decide(self):
        self.take()
        moved = self.src + "-moved"
        os.rename(self.src, moved)
        try:
            os.symlink(moved, self.src, target_is_directory=True)
        except OSError:
            self.skipTest("no links here")
        code, out = run("check", self.list)
        self.assertEqual(code, 2, out)
        self.assertIn("link or junction", out)

    @unittest.skipUnless(shutil.which("git") and sys.platform.startswith("linux"), "needs git and names that are not UTF-8")
    def test_git_names_that_are_not_utf8_are_told_apart(self):
        repo = make_repo(os.path.join(self.src, "repo"), {"a.txt": b"x"})
        one, two = (os.path.join(os.fsencode(repo), n) for n in (b"\xff", b"\xfe"))
        with open(one, "wb"):
            pass
        code, message = proof.take([], self.list, [repo])
        self.assertEqual(code, 0, message)
        self.assertEqual(proof.check(self.list)[0], 0)
        os.rename(one, two)
        self.assertEqual(proof.check(self.list)[0], 1)

    def test_the_command_runs_on_its_own(self):
        for args, code in ((["--help"], 0), ([], 2), (["take", self.src, "--out", self.list], 0), (["check", self.list], 0)):
            done = subprocess.run([sys.executable, "-I", "-B", proof.__file__, *args], capture_output=True, text=True)
            self.assertEqual(done.returncode, code, done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
