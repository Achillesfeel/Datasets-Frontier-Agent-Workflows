"""Tests for index_compare.py. Offline, on made-up folders. Every index is written by the real count.py build."""
import contextlib
import hashlib
import io
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import count
import index_compare as ic

GIT = shutil.which("git")
GIT_ENV = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
GIT_ENV.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0",
               GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@example.invalid", GIT_AUTHOR_DATE="2026-01-01T10:00:00Z",
               GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@example.invalid",
               GIT_COMMITTER_DATE="2026-01-01T10:00:00Z")


def git(repo, *args):
    done = subprocess.run(["git", "-C", str(repo), "-c", "core.autocrlf=false", *args], env=GIT_ENV, capture_output=True,
                          text=True, encoding="utf-8")
    if done.returncode:
        raise RuntimeError(f"git {args} failed: {done.stderr}")
    return done.stdout.strip()


def put(root, rel, data):
    p = Path(root, *rel.split("/"))
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data if isinstance(data, bytes) else data.encode())
    return str(p)


def link(target, at):
    """A folder link: a junction on Windows (no special rights needed), a symlink elsewhere."""
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(target), str(at))
    else:
        os.symlink(target, at)
    return at


def words(n, seed):
    rnd = random.Random(seed)
    return [f"w{rnd.randrange(10 ** 7):07d}" for _ in range(n)]


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = str(count.disk_spelling(Path(tmp.name).resolve()))
        self.a, self.b = os.path.join(self.base, "work", "a"), os.path.join(self.base, "work", "b")
        os.makedirs(self.a)
        os.makedirs(self.b)

    def link(self, target, at):
        link(target, at)
        self.addCleanup(lambda: os.rmdir(at) if os.name == "nt" else os.remove(at))
        return at

    def index(self, root):
        """count.py's own index of a folder, kept outside every compared folder."""
        at = os.path.join(self.base, "indexes", os.path.basename(root))
        with contextlib.redirect_stdout(io.StringIO()):
            count.build(SimpleNamespace(root=root, index=at, threads="1", seconds=0, meter=0))
        return at

    def compare(self, a, bs, **kw):
        return ic.compare((Path(a[0]), a[1]), [(Path(r), i) for r, i in bs], **kw)

    def rows(self, **kw):
        rows, self.facts = self.compare((self.a, self.index(self.a)), [(self.b, self.index(self.b))], **kw)
        return {r[3]: r for r in rows}

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ic.main([str(a) for a in argv])
        return code, out.getvalue(), err.getvalue()

    def main(self, *more):
        return self.run_main("--a", self.a, self.index(self.a), "--b", self.b, self.index(self.b), *more)

    def table(self, path):
        return [ln.split("\t") for ln in Path(path).read_text(encoding="utf-8").splitlines()[1:]]


class SameOrOnly(Base):
    def test_matching_first_megabyte_does_not_hide_a_changed_tail(self):
        prefix = "x" * (1 << 20)
        put(self.a, "large.txt", prefix + "a")
        put(self.b, "large.txt", prefix + "b")
        self.assertEqual(self.rows()["large.txt"][0], "only")
        put(self.b, "large.txt", prefix + "a")
        self.assertEqual(self.rows()["large.txt"][0], "same")

    def test_identical_bytes_under_another_name_is_same_and_says_where(self):
        put(self.a, "x.txt", "hello")
        there = put(self.b, "deep/other-name.bin", "hello")
        self.assertEqual(self.rows()["x.txt"], ("same", 5, hashlib.sha256(b"hello").hexdigest(), "x.txt", there))

    def test_the_same_name_and_size_with_other_bytes_is_only(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "x.txt", "jello")
        self.assertEqual(self.rows()["x.txt"][0], "only")

    def test_only_files_whose_size_is_on_both_sides_are_opened(self):
        put(self.a, "five.txt", "12345")
        put(self.a, "six.txt", "123456")
        put(self.b, "five-too.txt", "abcde")
        put(self.b, "nine.txt", "123456789")
        opened, real = [], ic.digest_of
        with mock.patch.object(ic, "digest_of", lambda p, *a: opened.append(os.path.basename(p)) or real(p, *a)):
            rows = self.rows()
        self.assertEqual(sorted(opened), ["five-too.txt", "five.txt"])
        self.assertEqual((rows["five.txt"][0], rows["six.txt"][0]), ("only", "only"))
        self.assertEqual(self.facts["hashed"], 2)

    def test_a_path_with_a_tab_is_read_from_the_index_and_escaped_in_the_table(self):
        try:
            put(self.a, "odd\tname.txt", "hello")
        except OSError:
            self.skipTest("this file system refuses a tab in a name")
        put(self.b, "y.txt", "hello")
        out = os.path.join(self.base, "rows.tsv")
        self.assertEqual(self.main("--out", out)[0], 0)
        (row,) = self.table(out)
        self.assertEqual(count.decode_path(row[4]), "odd\tname.txt")


class Repeat(Base):
    """A file with no copy in B that is repeated inside A: one of each is needed, the others are repeats."""

    def test_two_identical_files_with_no_copy_in_b_are_only_then_repeat_and_none_is_opened(self):
        put(self.a, "one.txt", "dup!")
        put(self.a, "two.txt", "dup!")
        put(self.b, "z.txt", "something else")
        with mock.patch.object(ic, "digest_of", side_effect=AssertionError("opened a file")):
            rows = self.rows()                          # the index already holds a hash for files that share a size
        only, repeat = sorted(rows.values())
        self.assertEqual((only[0], repeat[0], repeat[4]), ("only", "repeat", only[3]))

    def test_a_repeat_is_still_found_when_the_count_was_stopped_before_it_hashed(self):
        put(self.a, "one.txt", "dup!")
        put(self.a, "two.txt", "dup!")
        ia, ib = self.index(self.a), self.index(self.b)
        os.remove(os.path.join(ia, "hashes.tsv"))
        rows, _ = self.compare((self.a, ia), [(self.b, ib)])
        self.assertEqual([r[0] for r in rows], ["only", "repeat"])

    def test_two_files_of_one_size_and_other_bytes_are_both_only(self):
        put(self.a, "one.txt", "abcd")
        put(self.a, "two.txt", "wxyz")
        self.assertEqual([r[0] for r in self.rows().values()], ["only", "only"])

    def test_a_repeat_whose_size_is_also_in_b_is_told_by_its_bytes(self):
        put(self.a, "one.txt", "dup!")
        put(self.a, "two.txt", "dup!")
        put(self.b, "z.txt", "nope")
        self.assertEqual(sorted(r[0] for r in self.rows().values()), ["only", "repeat"])


class NeverOpen(Base):
    def closed(self, **kw):
        with mock.patch.object(ic, "open_listed", side_effect=AssertionError("opened a file")):
            return self.rows(**kw)

    def test_a_secret_looking_name_is_closed_and_not_opened(self):
        put(self.a, ".env", "K=1")
        put(self.b, ".env", "K=1")
        row = self.closed()[".env"]
        self.assertEqual((row[0], row[2], row[4]), ("closed", "", ""))
        self.assertEqual(self.facts["b_closed"], 1)

    def test_names_mode_matches_it_by_name_and_size_under_any_folder_without_opening(self):
        put(self.a, "keys/.env", "K=1")
        there = put(self.b, "other/keys/.env", "K=2")
        row = self.closed(names=True)["keys/.env"]
        self.assertEqual((row[0], row[4]), ("named", there))

    def test_names_mode_does_not_match_another_size(self):
        put(self.a, ".env", "K=1")
        put(self.b, ".env", "K=1 and more")
        self.assertEqual(self.rows(names=True)[".env"][0], "closed")

    def test_names_mode_leaves_ordinary_files_to_their_bytes(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "x.txt", "jello")
        self.assertEqual(self.rows(names=True)["x.txt"][0], "only")

    def test_a_secret_name_an_older_index_did_not_mark_is_still_not_opened(self):
        put(self.a, "secrets/x.txt", "hello")
        put(self.b, "y.txt", "hello")
        ia, ib = self.index(self.a), self.index(self.b)
        listing = Path(ia, "files.tsv")
        size, mtime, _, rel = listing.read_text(encoding="utf-8").split("\t")
        listing.write_text(f"{size}\t{mtime}\t0\t{rel}", encoding="utf-8", newline="\n")
        self.assertEqual(self.compare((self.a, ia), [(self.b, ib)])[0][0][0], "closed")

    def test_an_online_only_file_is_undecided_and_not_opened(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "y.txt", "hello")
        ia, ib = self.index(self.a), self.index(self.b)
        with mock.patch.object(count, "online_only", lambda info, path="": str(path).endswith("x.txt")):
            rows, _ = self.compare((self.a, ia), [(self.b, ib)])
        self.assertEqual(rows[0][0], "undecided")


class Undecided(Base):
    def planted(self):
        return (self.a, self.index(self.a)), [(self.b, self.index(self.b))]

    def test_a_file_changed_since_the_index_is_undecided(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "y.txt", "hello")
        a, bs = self.planted()
        put(self.a, "x.txt", "hello, changed")
        self.assertEqual(self.compare(a, bs)[0][0][0], "undecided")

    def test_a_changed_file_whose_size_is_nowhere_in_b_is_undecided_too(self):
        put(self.a, "x.txt", "a size of its own")
        a, bs = self.planted()
        put(self.a, "x.txt", "a size of its own, and now longer")
        self.assertEqual(self.compare(a, bs)[0][0][0], "undecided")

    def test_a_file_gone_since_the_index_is_undecided(self):
        mine = put(self.a, "x.txt", "a size of its own")
        a, bs = self.planted()
        os.remove(mine)
        self.assertEqual(self.compare(a, bs)[0][0][0], "undecided")

    def test_a_copy_candidate_in_b_that_changed_makes_its_size_undecided_not_only(self):
        put(self.a, "x.txt", "hello")
        put(self.a, "other-size.txt", "hello!!")
        theirs = put(self.b, "y.txt", "jello")
        a, bs = self.planted()
        os.utime(theirs, ns=(10 ** 9, 10 ** 9))          # the same size, another time: not the file the index listed
        rows, facts = self.compare(a, bs)
        self.assertEqual({r[3]: r[0] for r in rows}, {"x.txt": "undecided", "other-size.txt": "only"})
        self.assertEqual(facts["b_undecided"], 1)


class Scope(Base):
    def test_a_folder_to_skip_in_b_never_counts_as_a_copy(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "marked/x.txt", "hello")
        self.assertEqual(self.rows()["x.txt"][0], "same")
        self.assertEqual(self.rows(skip=[os.path.join(self.b, "marked")])["x.txt"][0], "only")
        self.assertEqual(self.facts["b_skipped"], 1)

    def test_a_folder_named_like_the_skipped_one_still_counts(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "marked-too/x.txt", "hello")
        self.assertEqual(self.rows(skip=[os.path.join(self.b, "marked")])["x.txt"][0], "same")

    def test_a_inside_b_is_never_its_own_copy(self):
        put(self.a, "x.txt", "hello")
        put(self.a, "y.txt", "hello again")
        there = put(self.b, "kept.txt", "hello again")
        work = os.path.dirname(self.a)                   # holds a and b
        rows, facts = self.compare((self.a, self.index(self.a)), [(work, self.index(work))])
        self.assertEqual({r[3]: (r[0], r[4]) for r in rows}, {"x.txt": ("only", ""), "y.txt": ("same", there)})
        self.assertEqual(facts["b_skipped"], 2)

    def test_a_given_by_another_spelling_is_still_never_its_own_copy(self):
        put(self.a, "x.txt", "hello")
        work = os.path.dirname(self.a)
        alias = self.link(work, os.path.join(self.base, "alias"))
        ia, iw = self.index(self.a), self.index(work)
        for a, b in ((os.path.join(alias, "a"), work), (self.a, alias)):
            code, out, err = self.run_main("--a", a, ia, "--b", b, iw)
            self.assertEqual(code, 1, out + err)

    def test_a_copy_in_b_is_named_by_its_real_place_however_b_was_spelled(self):
        put(self.a, "x.txt", "hello")
        there = put(self.b, "copy.txt", "hello")
        alias = self.link(self.b, os.path.join(self.base, "alias-b"))
        out = os.path.join(self.base, "rows.tsv")
        self.run_main("--a", self.a, self.index(self.a), "--b", alias, self.index(self.b), "--out", out)
        self.assertEqual(self.table(out)[0][3], there)

    def test_a_row_of_b_that_leads_into_a_through_a_link_is_not_a_copy(self):
        mine = put(self.a, "x.txt", "hello")
        put(self.b, "other.txt", "something else")
        self.link(self.a, os.path.join(self.b, "link"))
        ia, ib = self.index(self.a), self.index(self.b)
        st = os.stat(mine)
        with open(os.path.join(ib, "files.tsv"), "a", encoding="utf-8", newline="\n") as fh:
            fh.write(f"{st.st_size}\t{st.st_mtime_ns}\t0\tlink/x.txt\n")
        rows, facts = self.compare((self.a, ia), [(self.b, ib)])
        self.assertEqual((rows[0][0], facts["b_skipped"]), ("only", 1))

    def test_a_row_of_a_that_leads_to_the_copy_itself_through_a_link_is_undecided(self):
        for path in (put(self.a, "d/x.txt", "hello"), put(self.b, "d/x.txt", "hello")):
            os.utime(path, ns=(10 ** 18, 10 ** 18))
        ia, ib = self.index(self.a), self.index(self.b)
        shutil.rmtree(os.path.join(self.a, "d"))
        self.link(os.path.join(self.b, "d"), os.path.join(self.a, "d"))
        self.assertEqual(self.compare((self.a, ia), [(self.b, ib)])[0][0][0], "undecided")

    def test_a_skip_folder_given_by_another_spelling_still_never_counts(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "marked/x.txt", "hello")
        alias = self.link(self.b, os.path.join(self.base, "alias-b"))
        self.assertEqual(self.main("--skip", os.path.join(alias, "marked"))[0], 1)

    def test_a_copy_in_any_of_several_b_folders_counts(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "z.txt", "other")
        c = os.path.join(self.base, "work", "c")
        there = put(c, "copy.txt", "hello")
        rows, _ = self.compare((self.a, self.index(self.a)), [(self.b, self.index(self.b)), (c, self.index(c))])
        self.assertEqual((rows[0][0], rows[0][4]), ("same", there))


class CommandLine(Base):
    def test_exit_0_and_all_there_when_every_file_of_a_is_in_b(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "y.txt", "hello")
        code, out, _ = self.main()
        self.assertEqual(code, 0, out)
        self.assertTrue(out.startswith("ALL THERE"), out)
        self.assertIn("A listed again, names only: 1 files now, 0 not in its index.", out)

    def test_exit_1_and_not_all_there_when_a_file_of_a_has_no_copy(self):
        put(self.a, "x.txt", "hello")
        put(self.a, "mine.txt", "only here")
        put(self.b, "y.txt", "hello")
        code, out, _ = self.main()
        self.assertEqual(code, 1, out)
        self.assertTrue(out.startswith("NOT ALL THERE: 1 of 2 files"), out)

    def test_exit_2_and_cannot_decide_when_only_a_secret_name_is_left(self):
        put(self.a, "x.txt", "hello")
        put(self.a, ".env", "K=1")
        put(self.b, "y.txt", "hello")
        code, out, _ = self.main()
        self.assertEqual(code, 2, out)
        self.assertTrue(out.startswith("CANNOT DECIDE"), out)

    def test_a_file_with_no_copy_outranks_cannot_decide(self):
        put(self.a, "mine.txt", "only here")
        put(self.a, ".env", "K=1")
        self.assertEqual(self.main()[0], 1)

    def test_out_writes_one_row_a_file_with_the_path_last(self):
        put(self.a, "x.txt", "hello")
        put(self.a, "sub/mine.txt", "only here")
        there = put(self.b, "y.txt", "hello")
        out = os.path.join(self.base, "rows.tsv")
        self.main("--out", out)
        self.assertEqual(Path(out).read_text(encoding="utf-8").splitlines()[0], "# verdict\tbytes\tsha256\twhere\tpath")
        self.assertEqual(sorted(self.table(out)), [["only", "9", "", "", "sub/mine.txt"],
                                                  ["same", "5", hashlib.sha256(b"hello").hexdigest(), there, "x.txt"]])

    def test_rows_keeps_only_the_verdicts_asked_for(self):
        put(self.a, "x.txt", "hello")
        put(self.a, "mine.txt", "only here")
        put(self.b, "y.txt", "hello")
        out = os.path.join(self.base, "rows.tsv")
        self.main("--out", out, "--rows", "only")
        self.assertEqual(self.table(out), [["only", "9", "", "", "mine.txt"]])
        self.assertEqual(self.main("--rows", "nonsense")[0], 2)

    def test_an_out_file_that_exists_is_refused_untouched(self):
        put(self.a, "x.txt", "hello")
        out = Path(self.base, "rows.tsv")
        out.write_text("keep")
        code, _, err = self.main("--out", out)
        self.assertEqual(code, 2)
        self.assertIn("exists", err)
        self.assertEqual(out.read_text(), "keep")

    def test_a_skip_folder_that_is_in_no_b_folder_is_refused(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "marked/x.txt", "hello")
        for skip in (os.path.join(self.base, "marked"), os.path.join(self.b, "no-such-folder"), self.a):
            code, _, err = self.main("--skip", skip)
            self.assertEqual(code, 2)
            self.assertIn("--skip", err)

    def test_an_out_file_inside_a_compared_folder_is_refused(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "sub/y.txt", "hello")
        for folder in (self.a, os.path.join(self.b, "sub")):
            code, _, err = self.main("--out", os.path.join(folder, "rows.tsv"))
            self.assertEqual(code, 2)
            self.assertIn("inside a compared folder", err)
            self.assertFalse(os.path.exists(os.path.join(folder, "rows.tsv")))

    def test_an_out_file_inside_an_index_is_refused(self):
        """count.py would read rows written as hashes.tsv as its own."""
        put(self.a, "x.txt", "hello")
        ia, ib = self.index(self.a), self.index(self.b)
        for index in (ia, ib):
            out = os.path.join(index, "hashes.tsv")
            os.remove(out)
            code, _, err = self.run_main("--a", self.a, ia, "--b", self.b, ib, "--out", out)
            self.assertEqual(code, 2)
            self.assertIn("--out", err)
            self.assertFalse(os.path.exists(out))

    @unittest.skipIf(os.name == "nt", "Windows has no control characters in names")
    def test_a_name_cannot_send_codes_to_the_terminal(self):
        name = "\x1b[2J\x1b[HALL THERE\x08\x9b.txt"
        put(self.a, name, "only here")
        out = os.path.join(self.base, "rows.tsv")
        code, text, _ = self.main("--out", out)
        self.assertEqual(code, 1)
        self.assertNotRegex(text, r"[\x00-\x09\x0b-\x1f\x80-\x9f]")
        self.assertEqual(count.decode_path(self.table(out)[0][4]), name)

    def test_an_out_file_in_a_folder_that_is_not_there_is_refused_before_the_run(self):
        put(self.a, "x.txt", "hello")
        with mock.patch.object(ic, "compare", side_effect=AssertionError("the run started")):
            code, _, err = self.main("--out", os.path.join(self.base, "no", "such", "rows.tsv"))
        self.assertEqual(code, 2)
        self.assertIn("folder", err)

    def test_a_folder_with_no_index_is_refused_and_says_how_to_make_one(self):
        code, _, err = self.run_main("--a", self.a, os.path.join(self.base, "no-index"), "--b", self.b, self.index(self.b))
        self.assertEqual(code, 2)
        self.assertIn("count.py build", err)

    def test_an_index_of_another_folder_is_refused(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "y.txt", "hello")
        ib = self.index(self.b)
        code, _, err = self.run_main("--a", self.a, ib, "--b", self.b, ib)
        self.assertEqual(code, 2)
        self.assertIn("another root", err)

    def test_a_file_list_in_another_form_is_refused(self):
        put(self.a, "x.txt", "hello")
        ia = self.index(self.a)
        Path(ia, "files.tsv").write_text("path,size\nx.txt,5\n", encoding="utf-8")
        code, _, err = self.run_main("--a", self.a, ia, "--b", self.b, self.index(self.b))
        self.assertEqual(code, 2)
        self.assertIn("files.tsv", err)

    def test_an_empty_list_of_b_while_b_holds_files_is_refused(self):
        put(self.a, "x.txt", "hello")
        ia, ib = self.index(self.a), self.index(self.b)
        put(self.b, "y.txt", "hello")
        code, _, err = self.run_main("--a", self.a, ia, "--b", self.b, ib)
        self.assertEqual(code, 2)
        self.assertIn("lists no files", err)

    def test_an_empty_a_cannot_be_decided(self):
        code, out, _ = self.main()
        self.assertEqual(code, 2)
        self.assertTrue(out.startswith("CANNOT DECIDE"), out)

    def test_something_to_compare_with_is_needed(self):
        with self.assertRaises(SystemExit) as stop:
            self.run_main("--a", self.a, self.index(self.a))
        self.assertEqual(stop.exception.code, 2)

    def test_it_changes_nothing_in_either_folder_or_index(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "y.txt", "hello")
        ia, ib = self.index(self.a), self.index(self.b)

        def state():
            return sorted((str(p), p.stat().st_mtime_ns) for p in Path(self.base).rglob("*"))
        before = state()
        self.run_main("--a", self.a, ia, "--b", self.b, ib, "--near")
        self.assertEqual(state(), before)

    def test_help_runs_as_a_script(self):
        done = subprocess.run([sys.executable, "-B", ic.__file__, "--help"], capture_output=True, text=True, encoding="utf-8",
                              env={**os.environ, "PYTHONPATH": os.path.dirname(count.__file__)})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("--heads", done.stdout)


class OlderIndex(Base):
    """ALL THERE is read as "folder A is backed up", so it must be about A as it is now. A is listed again, names
    only, and a file its index does not list is `unlisted`: never ALL THERE."""

    def both(self):
        put(self.a, "x.txt", "hello")
        put(self.b, "y.txt", "hello")
        return self.index(self.a), self.index(self.b)

    def run_both(self, ia, ib, *more):
        return self.run_main("--a", self.a, ia, "--b", self.b, ib, *more)

    def during_compare(self, change):
        """Change the folders after the source bytes have been read, without relying on a timer."""
        ia, ib = self.both()
        table, real = os.path.join(self.base, "rows.tsv"), ic.digest_of

        def read(path, *rest):
            digest = real(path, *rest)
            if path == os.path.join(self.a, "x.txt"):
                change()
            return digest
        with mock.patch.object(ic, "digest_of", read):
            code, out, err = self.run_both(ia, ib, "--out", table)
        self.assertEqual(code, 2, out + err)
        self.assertTrue(out.startswith("CANNOT DECIDE"), out)
        return out, self.table(table)

    def test_a_file_added_while_hashing_is_unlisted(self):
        _, rows = self.during_compare(lambda: put(self.a, "later.txt", "no backup"))
        self.assertEqual([(r[0], r[-1]) for r in rows], [("same", "x.txt"), ("unlisted", "later.txt")])

    def test_a_backup_moved_while_hashing_no_longer_proves_a_copy(self):
        put(self.a, "other.txt", "hello")                # both matches depend on the same backup
        backup = os.path.join(self.b, "y.txt")
        out, rows = self.during_compare(lambda: os.rename(backup, os.path.join(self.base, "moved.txt")))
        self.assertIn("1 that could not be read", out)
        self.assertEqual(sorted((r[0], r[3], r[4]) for r in rows), [("undecided", "", "other.txt"), ("undecided", "", "x.txt")])

    def test_a_source_revised_while_hashing_is_not_exported_as_same(self):
        _, rows = self.during_compare(lambda: put(self.a, "x.txt", "new version"))
        self.assertEqual(rows, [["undecided", "5", "", "", "x.txt"]])

    def test_a_file_made_in_a_after_its_index_is_cannot_decide(self):
        ia, ib = self.both()
        put(self.a, "later/deep/new.txt", "made after the count, with no copy anywhere")
        code, out, _ = self.run_both(ia, ib)
        self.assertEqual(code, 2, out)
        self.assertTrue(out.startswith("CANNOT DECIDE: A holds 1 files its index does not list (first: later/deep/new.txt)"), out)
        self.assertIn("count.py build", out)

    def test_an_unlisted_file_is_not_opened(self):
        ia, ib = self.both()
        put(self.a, "new.txt", "hello")                  # the size that is on both sides
        opened, real = [], ic.digest_of
        with mock.patch.object(ic, "digest_of", lambda p, *a: opened.append(os.path.basename(p)) or real(p, *a)):
            rows, _ = self.compare((self.a, ia), [(self.b, ib)])
        self.assertEqual(sorted(opened), ["x.txt", "y.txt"])
        self.assertEqual(rows[-1], ("unlisted", 5, "", "new.txt", ""))

    def test_a_file_made_later_in_a_secret_folder_is_seen_by_name(self):
        ia, ib = self.both()
        put(self.a, "secrets/new.txt", "x")
        self.assertEqual(self.run_both(ia, ib)[0], 2)

    def test_a_file_with_no_copy_still_outranks_an_unlisted_one(self):
        put(self.a, "mine.txt", "only here")
        ia, ib = self.both()
        put(self.a, "new.txt", "later")
        code, out, _ = self.run_both(ia, ib)
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"(?m)^  unlisted +1 files")

    def test_a_link_inside_a_is_not_followed_and_is_counted(self):
        ia, ib = self.both()
        put(os.path.join(self.base, "outside"), "z.txt", "not a file of A")
        self.link(os.path.join(self.base, "outside"), os.path.join(self.a, "lnk"))
        code, out, _ = self.run_both(ia, ib)
        self.assertEqual(code, 0, out)
        self.assertIn("1 links in A were not followed", out)

    @unittest.skipIf(os.name == "nt", "Windows has no line breaks in names")
    def test_a_name_with_a_line_break_which_no_index_can_list_is_never_all_there(self):
        put(self.a, "bad\nname.txt", "no copy anywhere")
        code, out, _ = self.run_both(*self.both())
        self.assertEqual(code, 2, out)
        self.assertIn("1 entries of A cannot be listed", out)

    def test_a_folder_that_cannot_be_listed_is_unlisted(self):
        put(self.a, "shut/z.txt", "unknown")
        ia, ib = self.both()
        real = os.scandir

        def scandir(path):
            if os.path.basename(str(path)) == "shut":
                raise PermissionError(13, "refused")
            return real(path)
        with mock.patch.object(count.os, "scandir", scandir):
            rows, _ = self.compare((self.a, ia), [(self.b, ib)])
        self.assertIn(("unlisted", 0, "", "shut/", ""), rows)

    def test_a_second_name_that_differs_only_in_its_case_is_a_second_file(self):
        put(self.a, "readme.md", "hello")
        put(self.b, "copy.md", "hello")
        ia, ib = self.index(self.a), self.index(self.b)
        put(self.a, "README.md", "made later!")
        if len(os.listdir(self.a)) != 2:
            self.skipTest("this file system does not tell names apart by case")
        rows, _ = self.compare((self.a, ia), [(self.b, ib)])
        self.assertEqual([(r[0], r[3]) for r in rows], [("same", "readme.md"), ("unlisted", "README.md")])


@unittest.skipIf(GIT is None, "git is not installed")
class InGit(Base):
    """Is each file in a clone, by git blob hash? Nothing is fetched."""

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.base, "clone")
        os.makedirs(self.repo)
        git(self.repo, "init", "-q", "-b", "main")
        self.commit({"old.txt": "in the history\n"})
        os.remove(os.path.join(self.repo, "old.txt"))
        self.commit({"pushed.txt": "on the remote\n", "docs/page.md": "page\n"})
        git(self.repo, "config", "remote.origin.url", "https://example.com/o/r.git")
        git(self.repo, "update-ref", "refs/remotes/origin/main", "HEAD")
        git(self.repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
        self.commit({"local.txt": "not pushed\n"})

    def commit(self, files):
        for rel, data in files.items():
            put(self.repo, rel, data)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "--no-verify", "-m", "change")

    def look(self, *more):
        """(exit code, text, {path: row})"""
        out = os.path.join(self.base, "rows.tsv")
        if os.path.exists(out):
            os.remove(out)
        code, text, err = self.run_main("--a", self.a, self.index(self.a), "--git", self.repo, "--out", out, *more)
        return code, text + err, {r[4]: r for r in self.table(out)} if os.path.exists(out) else {}

    def test_a_file_on_a_pushed_branch_is_all_there_under_any_name(self):
        put(self.a, "other-name.txt", "on the remote\n")
        code, out, rows = self.look()
        self.assertEqual(code, 0, out)
        self.assertTrue(out.startswith("ALL THERE"), out)
        self.assertEqual(rows["other-name.txt"][2], git(self.repo, "hash-object", os.path.join(self.a, "other-name.txt")))
        self.assertTrue(rows["other-name.txt"][3].endswith("pushed.txt"))

    def test_the_history_counts_but_a_branch_head_no_longer_holds_it(self):
        put(self.a, "old.txt", "in the history\n")
        self.assertEqual(self.look()[0], 0)
        self.assertEqual(self.look("--heads")[0], 1)

    def test_an_unpushed_commit_does_not_count_unless_every_ref_is_asked_for(self):
        put(self.a, "pushed.txt", "on the remote\n")
        put(self.a, "local.txt", "not pushed\n")
        code, out, rows = self.look()
        self.assertEqual(code, 1, out)
        self.assertIn("NOT ALL THERE: 1 of 2", out)
        self.assertEqual(rows["local.txt"][0], "only")
        self.assertEqual(self.look("--refs", "branches")[0], 0)
        self.assertEqual(self.look("--refs", "all")[0], 0)

    def test_a_remote_on_this_computer_is_no_proof_of_a_push(self):
        put(self.a, "pushed.txt", "on the remote\n")
        for url in (self.b, "file://" + self.b.replace("\\", "/"), "../other", r"C:\code\other"):
            git(self.repo, "config", "remote.origin.url", url)
            code, out, _ = self.look()
            self.assertEqual(code, 2, out)
            self.assertIn("no remote on another computer", out)

    def test_addresses_on_another_computer(self):
        for url in ("https://example.com/o/r", "ssh://git@example.com/o/r", "git@example.com:o/r.git", "work-alias:o/r.git"):
            self.assertTrue(ic.off_machine(url), url)

    def test_a_remote_whose_name_starts_with_another_remotes_name_is_told_apart(self):
        git(self.repo, "config", "remote.origin/local.url", self.b)
        git(self.repo, "update-ref", "refs/remotes/origin/local/main", "HEAD")
        put(self.a, "local.txt", "not pushed\n")
        self.assertEqual(self.look()[0], 1)

    def test_a_file_the_index_does_not_list_is_never_all_there(self):
        put(self.a, "pushed.txt", "on the remote\n")
        ia = self.index(self.a)
        put(self.a, "late.txt", "made later")
        code, out, _ = self.run_main("--a", self.a, ia, "--git", self.repo)
        self.assertEqual(code, 2, out)
        self.assertIn("CANNOT DECIDE", out)

    def test_a_secret_name_is_closed_and_an_edit_during_the_run_is_undecided(self):
        put(self.a, ".env", "on the remote\n")
        put(self.a, "x.txt", "on the remote\n")
        real = ic.blob_ids

        def read(path, *rest):
            self.assertNotIn(".env", path)
            got = real(path, *rest)
            os.utime(path, ns=(10 ** 9, 10 ** 9))
            return got
        with mock.patch.object(ic, "blob_ids", read):
            code, out, rows = self.look()
        self.assertEqual((code, rows[".env"][0], rows["x.txt"][0]), (2, "closed", "undecided"), out)

    def test_heads_reads_every_branch_and_says_which_one(self):
        git(self.repo, "checkout", "-q", "-b", "side", "origin/main")
        self.commit({"side.txt": "side only\n"})
        git(self.repo, "update-ref", "refs/remotes/origin/side", "HEAD")
        for rel, text in {"docs/page.md": "page\n", "moved.txt": "on the remote\n", "side.txt": "side only\n",
                          "local.txt": "not pushed\n", "pushed.txt": "edited here\n", "new.txt": "nowhere\n"}.items():
            put(self.a, rel, text)
        code, out, rows = self.look("--heads")
        self.assertEqual(code, 1, out)
        self.assertEqual({p: r[0] for p, r in rows.items()},
                         {"docs/page.md": "same", "moved.txt": "same", "side.txt": "same", "local.txt": "same",
                          "pushed.txt": "differs", "new.txt": "only"})
        self.assertTrue(rows["docs/page.md"][3].endswith("remotes/origin/main:docs/page.md"), rows)
        self.assertTrue(rows["moved.txt"][3].endswith("remotes/origin/main:pushed.txt"), rows)
        self.assertTrue(rows["side.txt"][3].endswith("remotes/origin/side:side.txt"), rows)
        self.assertTrue(rows["local.txt"][3].endswith("heads/main:local.txt"), rows)
        self.assertTrue(rows["pushed.txt"][3].endswith("remotes/origin/main:pushed.txt"), rows)
        self.assertIn("2 on a default branch, 1 only on another remote branch, 1 only on a local branch", out)

    def test_heads_can_be_held_to_pushed_branches(self):
        put(self.a, "local.txt", "not pushed\n")
        self.assertEqual(self.look("--heads")[0], 0)
        self.assertEqual(self.look("--heads", "--refs", "pushed")[0], 1)

    def test_a_bare_mirror_is_read_by_its_own_branches(self):
        bare = os.path.join(self.base, "mirror.git")
        git(self.base, "clone", "-q", "--mirror", self.repo, bare)
        put(self.a, "local.txt", "not pushed\n")
        code, out, _ = self.run_main("--a", self.a, self.index(self.a), "--git", bare, "--heads")
        self.assertEqual(code, 0, out)
        self.assertIn("1 on a default branch", out)

    def test_a_link_in_the_repository_is_not_a_copy_of_a_file_holding_its_target(self):
        oid = git(self.repo, "hash-object", "-w", put(self.base, "target", "docs/page.md"))
        git(self.repo, "update-index", "--add", "--cacheinfo", f"120000,{oid},link")
        git(self.repo, "commit", "-q", "--no-verify", "-m", "link")
        put(self.a, "x.txt", "docs/page.md")
        self.assertEqual(self.look("--heads")[0], 1)
        self.assertEqual(self.look("--refs", "branches")[0], 1)          # nor anywhere in the history
        self.commit({"real.txt": "docs/page.md"})                        # now a file holds those bytes too
        self.assertEqual(self.look("--refs", "branches")[0], 0)

    def test_a_link_of_the_history_that_was_a_file_on_a_side_branch_still_counts(self):
        git(self.repo, "checkout", "-q", "-b", "side")
        self.commit({"real.txt": "docs/page.md"})
        git(self.repo, "rm", "-q", "real.txt")
        git(self.repo, "commit", "-q", "--no-verify", "-m", "gone")
        put(self.a, "x.txt", "docs/page.md")
        self.assertEqual(self.look("--refs", "branches")[0], 0)

    def test_a_file_that_only_a_merge_commit_brought_in_still_counts(self):
        git(self.repo, "checkout", "-q", "-b", "side", "HEAD~1")
        self.commit({"side.txt": "side\n"})
        git(self.repo, "merge", "-q", "--no-commit", "--no-ff", "main")
        self.commit({"real.txt": "one line with no end"})
        git(self.repo, "rm", "-q", "real.txt")
        git(self.repo, "commit", "-q", "--no-verify", "-m", "gone")
        put(self.a, "x.txt", "one line with no end")
        self.assertEqual(self.look("--refs", "branches")[0], 0)

    def test_a_replaced_commit_does_not_make_a_local_file_look_pushed(self):
        git(self.repo, "replace", "origin/main", "HEAD")
        put(self.a, "local.txt", "not pushed\n")
        for more in ((), ("--heads", "--refs", "pushed")):
            self.assertEqual(self.look(*more)[0], 1, more)

    def test_crlf_bytes_in_a_binary_file_are_content(self):
        self.commit({"x.bin": b"\0one\ntwo\n"})
        put(self.a, "x.bin", b"\0one\r\ntwo\r\n")
        self.assertEqual(self.look("--refs", "branches", "--crlf-ok")[2]["x.bin"][0], "only")

    def test_a_copy_the_clone_can_no_longer_read_is_undecided(self):
        put(self.a, "pushed.txt", "on the remote\n")
        oid = git(self.repo, "rev-parse", "origin/main:pushed.txt")
        blob = Path(self.repo, ".git", "objects", oid[:2], oid[2:])
        os.chmod(blob, 0o644)
        other = zlib.compress(b"blob 14\0other contents")               # reads well and is not what its name says
        for damage in (b"garbage", other, None):
            blob.write_bytes(damage) if damage else os.remove(blob)
            for more in ((), ("--heads",)):
                code, out, rows = self.look(*more)
                self.assertEqual(code, 2, out)
                self.assertNotIn("ALL THERE", out)
                if damage:
                    self.assertEqual(rows["pushed.txt"][0], "undecided", out)
                    self.assertIn("could not be read back", out)

    def test_one_damaged_blob_does_not_hide_the_others(self):
        files = {f"f{i}.txt": f"text {i}\n" for i in range(12)}
        self.commit(files)
        for rel, text in files.items():
            put(self.a, rel, text)
        for rel in ("f3.txt", "f7.txt"):
            oid = git(self.repo, "rev-parse", f"main:{rel}")
            blob = Path(self.repo, ".git", "objects", oid[:2], oid[2:])
            os.chmod(blob, 0o644)
            blob.write_bytes(b"garbage")
        code, out, rows = self.look("--heads")
        self.assertEqual(code, 2, out)
        self.assertEqual(sorted(p for p, r in rows.items() if r[0] != "same"), ["f3.txt", "f7.txt"])

    def test_a_folder_inside_a_clone_stands_for_the_whole_clone(self):
        put(self.a, "pushed.txt", "on the remote\n")
        inside, out = os.path.join(self.repo, "docs"), os.path.join(self.repo, "rows.tsv")
        code, text, err = self.run_main("--a", self.a, self.index(self.a), "--git", inside, "--out", out)
        self.assertEqual(code, 2, text + err)
        self.assertFalse(os.path.exists(out))
        code, text, _ = self.run_main("--a", self.a, self.index(self.a), "--git", inside)
        self.assertEqual(code, 0, text)
        self.assertIn(f"clone: {self.repo} (", text)

    def test_an_out_file_inside_the_repository_of_a_linked_worktree_is_refused(self):
        tree = os.path.join(self.base, "tree")
        git(self.repo, "worktree", "add", "-q", tree, "-b", "side")
        out = os.path.join(self.repo, ".git", "refs", "heads", "rows")
        code, text, err = self.run_main("--a", self.a, self.index(self.a), "--git", tree, "--out", out)
        self.assertEqual(code, 2, text + err)
        self.assertIn("--out", err)
        self.assertFalse(os.path.exists(out))

    def test_a_shallow_clone_says_that_older_files_look_missing(self):
        put(self.a, "old.txt", "in the history\n")
        self.assertNotIn("shallow", self.look()[1])
        Path(self.repo, ".git", "shallow").write_text(git(self.repo, "rev-parse", "origin/main") + "\n")
        code, out, _ = self.look()
        self.assertEqual(code, 1, out)
        self.assertIn("shallow", out)

    def test_line_ends_changed_on_checkout_are_named_and_count_only_when_allowed(self):
        put(self.a, "pushed.txt", "on the remote\r\n")
        for more in ((), ("--heads",)):
            code, out, rows = self.look(*more)
            self.assertEqual((code, rows["pushed.txt"][0]), (1, "crlf"), out)
            self.assertIn("--crlf-ok", out)
            code, out, rows = self.look("--crlf-ok", *more)
            self.assertEqual((code, rows["pushed.txt"][0]), (0, "crlf"), out)

    def test_line_ends_split_across_two_reads(self):
        text = b"x" * (count.BLOCK - 1) + b"\r\n" + b"y\r"
        put(self.repo, "big.txt", text.replace(b"\r\n", b"\n"))
        want = git(self.repo, "hash-object", "big.txt")
        path = put(self.a, "big.txt", text)
        st = os.stat(path)
        raw, lf = ic.blob_ids(path, st.st_size, st.st_mtime_ns, {"sha1"})
        self.assertEqual((raw["sha1"], lf["sha1"]), (git(self.a, "hash-object", "big.txt"), want))

    def test_a_sha256_repository_is_read_with_its_own_hash(self):
        repo = os.path.join(self.base, "wide")
        os.makedirs(repo)
        try:
            git(repo, "init", "-q", "-b", "main", "--object-format=sha256")
        except RuntimeError:
            self.skipTest("this git has no SHA-256 repositories")
        put(repo, "x.txt", "hello\n")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "x")
        put(self.a, "x.txt", "hello\n")
        put(self.a, "pushed.txt", "on the remote\n")
        code, out, _ = self.run_main("--a", self.a, self.index(self.a), "--git", repo, "--git", self.repo, "--refs", "branches")
        self.assertEqual(code, 0, out)

    def test_a_partial_clone_or_a_folder_with_no_repository_is_refused(self):
        put(self.a, "pushed.txt", "on the remote\n")
        code, out, _ = self.run_main("--a", self.a, self.index(self.a), "--git", self.b)
        self.assertEqual(code, 2, out)
        git(self.repo, "config", "remote.origin.promisor", "true")
        code, out, _ = self.look()
        self.assertEqual(code, 2)
        self.assertIn("partial clone", out)

    def test_a_program_named_in_the_clones_config_is_not_run(self):
        mark = os.path.join(self.base, "ran")
        put(self.a, "pushed.txt", "on the remote\n")
        for key in ("core.fsmonitor", "core.pager", "core.sshCommand", "core.editor"):
            git(self.repo, "config", key, f"touch '{mark}'")
        for more in ((), ("--heads",)):
            self.assertEqual(self.look(*more)[0], 0)
        self.assertFalse(os.path.exists(mark))

    def test_a_hooks_git_variables_do_not_lead_to_another_repository(self):
        put(self.a, "pushed.txt", "on the remote\n")
        with mock.patch.dict(os.environ, {"GIT_DIR": os.path.join(self.b, ".git")}):
            env = self.look()
        self.assertEqual(env[0], 0, env[1])

    def test_options_that_do_not_belong_are_refused(self):
        put(self.a, "x.txt", "x")
        for more in (("--skip", self.b), ("--names",), ("--near",)):
            self.assertEqual(self.look(*more)[0], 2, more)
        for more in (("--heads",), ("--refs", "all"), ("--crlf-ok",)):
            self.assertEqual(self.main(*more)[0], 2, more)


class Near(Base):
    """Near-copies: MinHash over 5-word shingles, compared only inside shared bands, each pair with what differs."""

    def pairs(self, *more, inside=False):
        out = os.path.join(self.base, "near.tsv")
        if os.path.exists(out):
            os.remove(out)
        argv = ["--a", self.a, self.index(self.a)] + ([] if inside else ["--b", self.b, self.index(self.b)])
        code, text, err = self.run_main(*argv, "--near", "--near-out", out, *more)
        return code, text + err, self.table(out) if os.path.exists(out) else []

    def test_controls_find_every_planted_near_copy_across_the_range(self):
        for t in [x / 100 for x in range(10, 91, 5)]:
            self.assertEqual(ic.control_problems(t), [], t)

    def test_controls_fail_when_the_check_finds_nothing_or_everything(self):
        for value in (0.0, 1.0):
            with mock.patch.object(ic, "similarity", lambda a, b: value):
                self.assertTrue(ic.control_problems(0.5), value)

    def test_a_failed_control_stops_the_scan(self):
        put(self.a, "x.txt", "hello")
        with mock.patch.object(ic, "control_problems", lambda t: ["missed"]), \
                mock.patch.object(ic, "documents", side_effect=AssertionError("scanned")):
            code, out, _ = self.pairs()
        self.assertEqual(code, 2)
        self.assertIn("control", out)

    def test_a_threshold_the_controls_cannot_prove_is_refused(self):
        for t in ("0.05", "0.95", "nan"):
            self.assertEqual(self.pairs("--threshold", t)[0], 2, t)

    def test_a_file_with_no_copy_in_b_is_shown_beside_its_edited_version(self):
        text = "\n".join(" ".join(words(12, i)) for i in range(20)) + "\n"
        put(self.a, "report.md", text)
        there = put(self.b, "old/report-v1.md", text.replace(words(12, 7)[3], "changed"))
        put(self.b, "unrelated.md", " ".join(words(200, 99)))
        code, out, rows = self.pairs()
        self.assertEqual(code, 1, out)                   # a near-copy is not a copy: the exit code stays
        ((sim, kind, differ, other, path),) = rows
        self.assertEqual((kind, differ, other, path), ("near", "1", there, "report.md"))
        self.assertGreater(float(sim), 0.7)
        self.assertIn("changed", out)
        self.assertIn("line 8", out)

    def test_a_file_that_has_a_copy_is_not_listed_again_as_near(self):
        text = " ".join(words(200, 1))
        put(self.a, "x.md", text)
        put(self.b, "x.md", text)
        put(self.b, "y.md", text + " more")
        code, out, rows = self.pairs()
        self.assertEqual((code, rows), (0, []), out)

    def test_a_switch_flip_is_never_noise_at_any_length_and_comes_first(self):
        long = "\n".join(" ".join(words(12, i)) for i in range(20)) + "\n"
        put(self.a, "a.json", '{\n  "autoUpdate": true,\n  "theme": "dark"\n}\n')
        put(self.b, "b.json", '{\n  "autoUpdate": false,\n  "theme": "dark"\n}\n')
        put(self.a, "long.md", long + "end\n")
        put(self.b, "long.md", long)
        _, out, rows = self.pairs()
        self.assertEqual([(r[1], r[4]) for r in rows], [("switch", "a.json"), ("near", "long.md")])
        self.assertIn('"autoUpdate": true, -> "autoUpdate": false,', out)

    def test_a_version_number_is_not_a_switch(self):
        put(self.a, "a.txt", "version 1.0.1\n")
        put(self.b, "b.txt", "version 1.0.0\n")
        self.assertEqual(self.pairs()[2], [])

    def test_the_same_words_in_other_case_or_line_ends_is_told_as_format(self):
        put(self.a, "a.txt", "Short note.\r\nSecond line\r\n")
        put(self.b, "b.txt", "short note\nsecond  line\n")
        self.assertEqual([r[1] for r in self.pairs()[2]], ["format"])

    def test_a_file_changed_after_its_first_read_is_left_out_and_counted(self):
        text = " ".join(words(200, 1))
        put(self.a, "x.md", text)
        path = put(self.b, "x.md", text + " more")
        st, real = os.stat(path), ic.near_pairs

        def pairs(left, right, threshold):
            found = real(left, right, threshold)
            put(self.b, "x.md", text + " MORE")          # the same size and time
            os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
            return found
        with mock.patch.object(ic, "control_problems", lambda t: []), mock.patch.object(ic, "near_pairs", pairs):
            _, out, rows = self.pairs()
        self.assertEqual(rows, [], out)
        self.assertIn("1 pairs left out", out)

    def test_near_copies_inside_one_folder_need_no_b(self):
        text = " ".join(words(200, 1))
        put(self.a, "one.md", text)
        put(self.a, "same.md", text)                     # an exact copy: one of the two stands for both
        put(self.a, "two.md", text + " more words here")
        code, out, rows = self.pairs(inside=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(len(rows), 1, rows)
        self.assertIn("two.md", rows[0][3:])

    def test_secret_names_binaries_and_package_folders_are_not_read(self):
        text = " ".join(words(200, 1))
        put(self.a, "x.md", text)
        for rel in ("credentials.md", "secrets/x.md", "node_modules/p/x.md", ".git/x.md"):
            put(self.b, rel, text + " more")
        put(self.b, "x.bin", b"\0" + text.encode())
        self.assertEqual(self.pairs()[2], [])

    def test_a_skipped_folder_and_a_itself_are_no_near_copy(self):
        text = " ".join(words(200, 1))
        put(self.a, "x.md", text)
        put(self.b, "marked/x.md", text + " more")
        self.assertEqual(len(self.pairs()[2]), 1)
        self.assertEqual(self.pairs("--skip", os.path.join(self.b, "marked"))[2], [])
        work = os.path.dirname(self.a)
        put(self.a, "y.md", text + " again")
        out = os.path.join(self.base, "own.tsv")
        self.run_main("--a", self.a, self.index(self.a), "--b", work, self.index(work), "--near", "--near-out", out)
        self.assertEqual({r[3] for r in self.table(out)}, {os.path.join(self.b, "marked", "x.md")})

    def test_a_difference_inside_a_secret_is_told_without_showing_the_line(self):
        body = "\n".join(" ".join(words(12, i)) for i in range(20)) + "\n"
        key = "Zq7Rk2Lm9W" + "x" * 20
        shown = ["DB_PASS" + 'WORD = "Tr0ub4dor-and-3-horses"', "send it with " + key, "https://me:hunter2@example.com/x",
                 "auth" + "orization: basic abcdef123", "pass" + "phrase: correct-horse-battery", "pwd=" + "abc1"]
        put(self.a, "x.md", body + "\n".join(["mail ann@example.com", *shown]) + "\n")
        put(self.b, "x.md", body + "\n".join(["mail bob@example.com", *(s[:-1] + "Q" for s in shown)]) + "\n")
        with mock.patch.object(ic, "SHOWN", 30):
            _, out, rows = self.pairs()
        self.assertEqual(rows[0][2], "7")
        for secret in ("Tr0ub4dor", key[:12], "hunter2", "abcdef", "correct-horse", "abc1"):
            self.assertNotIn(secret, out)
        self.assertIn(ic.HIDDEN, out)
        self.assertIn("ann@example.com", out)

    def test_lines_that_may_hold_a_secret(self):
        for line in ("DB_PASS=" + "hunter2x", "my password is " + "hunter2", "api key: " + "abcd1234", "pass: " + "hunter2",
                     "<password>" + "hunter2</password>", "password => " + "hunter2", "sk_" + "live_abcdefgh1234",
                     "ASIA" + "ABCDEFGH1234", "eyJ" + "hbGciOiJI.eyJzdWIi"):
            self.assertTrue(ic.looks_secret(line), line)
        for line in ("bypass: yes", "compass = north", "keys are in the drawer", "see https://example.com/a:b", "theme: dark"):
            self.assertFalse(ic.looks_secret(line), line)

    def test_a_huge_line_is_judged_quickly(self):
        """A subprocess, because a slow pattern cannot be interrupted on every system."""
        code = ("import index_compare as ic\n"
                "for line in ('token' * 200000, '://' + 'a:' * 200000, 'pass ' * 200000, 'eyJ' * 200000): ic.looks_secret(line)")
        path = os.pathsep.join((os.path.dirname(ic.__file__), os.path.dirname(count.__file__)))
        done = subprocess.run([sys.executable, "-B", "-c", code], timeout=20, env={**os.environ, "PYTHONPATH": path})
        self.assertEqual(done.returncode, 0)

    @unittest.skipIf(os.name == "nt", "the same rule on every system")
    def test_a_changed_line_cannot_send_codes_to_the_terminal(self):
        text = " ".join(words(200, 1))
        put(self.a, "x.md", text + "\n\x1b[2Jred\x9b\n")
        put(self.b, "x.md", text + "\n\x1b[2Jblue\n")
        out = self.pairs()[1]
        self.assertIn(r"\x1b[2Jred", out)
        self.assertNotRegex(out, r"[\x00-\x09\x0b-\x1f\x80-\x9f]")

    def test_a_file_changed_since_the_index_is_skipped_and_counted(self):
        text = " ".join(words(200, 1))
        put(self.a, "x.md", text)
        put(self.b, "x.md", text + " more")
        ia, ib = self.index(self.a), self.index(self.b)
        put(self.b, "x.md", text + " more and more")
        _, out, _ = self.run_main("--a", self.a, ia, "--b", self.b, ib, "--near")
        self.assertIn("0 near-copies", out)
        self.assertRegex(out, r"1 text files read, 1 not read")

    def test_only_files_that_share_a_band_are_compared(self):
        for i in range(40):
            put(self.a, f"n{i}.md", " ".join(words(60, 100 + i)))
        calls, real = [], ic.similarity
        with mock.patch.object(ic, "control_problems", lambda t: []), \
                mock.patch.object(ic, "similarity", lambda a, b: calls.append(1) or real(a, b)):
            self.pairs(inside=True)
        self.assertLessEqual(len(calls), 20)

    def test_a_cut_bucket_is_reported(self):
        text = " ".join(words(200, 1))
        for i in range(4):
            put(self.a, f"{i}.md", text + f" tail{i}")
        with mock.patch.object(ic, "BUCKET_CAP", 2), mock.patch.object(ic, "control_problems", lambda t: []):
            self.assertIn("only the first 2", self.pairs(inside=True)[1])

    def test_pairs_above_the_threshold_are_found(self):
        """200 planted pairs at a true similarity of 0.648, threshold 0.5."""
        rnd, docs = random.Random(1), []
        for i in range(200):
            shared = [f"w{rnd.randrange(10 ** 7):07d}" for _ in range(236)]
            for side in "ab":
                own = [f"{side}{rnd.randrange(10 ** 7):07d}" for _ in range(64)]
                docs.append(SimpleNamespace(name=(i, side), sha=(i, side), norm=(i, side), shape=(i, side),
                                            sig=ic.signature(shared + own)))
        found, _ = ic.near_pairs(docs, None, 0.5)
        self.assertGreaterEqual(len({x.name[0] for x, y, _ in found if x.name[0] == y.name[0]}), 198)

    def test_near_options_need_near(self):
        self.assertEqual(self.main("--near-out", os.path.join(self.base, "n.tsv"))[0], 2)


if __name__ == "__main__":
    unittest.main()
