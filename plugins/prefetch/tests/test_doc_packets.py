"""Tests for doc_packets.py: whole-document reader packets built from a folder. Made-up folders only. Offline.

A secret-shaped value is joined at run time, so this file holds no such shape.
"""
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

import count
import doc_packets as dp

SHARED = ["shared line number %03d of the plan" % i for i in range(200)]
OLD_ONLY = ["only the older copy says this, %d" % i for i in range(5)]
FILLER = "plain words " * 34 + "\n"      # 409 bytes


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            code = dp.main([str(a) for a in argv])
        except SystemExit as stopped:
            code = stopped.code
    return code, out.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        self.src = os.path.join(self.tmp, "old notes")
        self.out = os.path.join(self.tmp, "packets")
        self.plant("notes/a.md", "alpha line one\nalpha line two\n")
        self.plant("plan.md", "# Plan\n\nThe plan has three steps.\n")

    def plant(self, rel, text, age=0):
        path = os.path.join(self.src, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(text if isinstance(text, bytes) else text.encode("utf-8"))
        if age:
            os.utime(path, (1_700_000_000 - age, 1_700_000_000 - age))
        return path

    def build(self, *more, code=0):
        got, out = run(self.src, "--out", self.out, *more)
        self.assertEqual(got, code, out)
        return out

    def packets(self):
        return [p.read_text(encoding="utf-8") for p in sorted(Path(self.out).glob("*.md"))]

    def packet_text(self):
        return "".join(self.packets())

    def ids(self):
        with open(os.path.join(self.out, "ids.tsv"), encoding="utf-8") as fh:
            return [line.rstrip("\n").split("\t") for line in fh]


class Build(Base):
    def test_every_text_file_is_in_a_packet_whole_under_an_id(self):
        out = self.build()
        self.assertIn("packets: 1 | shown 2 of 2 files", out)
        self.assertEqual(sorted(os.listdir(self.out)), ["ids.tsv", "old-notes--p1.md"])
        text = self.packet_text()
        self.assertIn('# PACKET: "old notes", part 1 of 1', text)
        self.assertIn("===== D01 | notes/a.md | 30 bytes | WHOLE TEXT =====\nalpha line one\nalpha line two\n"
                      "===== END D01 =====", text)
        self.assertIn("===== D02 | plan.md |", text)

    def test_ids_tsv_says_where_each_id_came_from(self):
        path = self.plant("notes/a.md", "alpha line one\nalpha line two\n")
        self.build()
        head, one, two = self.ids()
        self.assertEqual(head, ["id", "path", "bytes", "sha256", "packet", "shown"])
        self.assertEqual(one[0], "D01")
        self.assertEqual(os.path.normcase(one[1]), os.path.normcase(path))
        self.assertEqual(one[2:], ["30", hashlib.sha256(Path(path).read_bytes()).hexdigest(), "old-notes--p1.md", "whole"])
        self.assertEqual(two[0], "D02")

    def test_the_same_text_twice_is_shown_once(self):
        self.plant("notes/copy of a.md", "alpha line one\nalpha line two\n")
        self.plant("notes/windows copy of a.md", "alpha line one\r\nalpha line two\r\n")
        out = self.build()
        self.assertIn("shown 2 of 4 files | same text as another 2", out)
        text = self.packet_text()
        self.assertEqual(text.count("alpha line one"), 1)
        self.assertIn("notes/copy of a.md | same text as D01", text)
        self.assertIn("notes/windows copy of a.md | same text as D01", text)
        self.assertEqual(len(self.ids()), 3, "a copy gets no id: there is nothing for a reader to answer")

    def test_a_file_that_is_not_text_is_named_and_not_shown(self):
        self.plant("scan.png", b"\x89PNG\r\n\x00\x01binary")
        self.plant("video.ts", b"G\x00\x01\x02 not a script")
        self.plant("tool", b"\x7fELF\x00\x00")
        out = self.build()
        self.assertIn("shown 2 of 5 files | not a text kind 3", out)
        self.assertIn("scan.png | not a text kind", self.packet_text())

    def test_a_file_with_no_ending_is_shown_when_it_holds_text(self):
        self.plant("LICENSE", "Do as you please.\n")
        self.build()
        self.assertIn("Do as you please.", self.packet_text())

    def test_an_empty_file_and_a_lock_file_are_named_and_not_shown(self):
        self.plant("pkg/__init__.py", b"")
        self.plant("package-lock.json", "{}\n")
        self.plant("app.min.js", "1\n")
        self.plant("block.py", "x = 1\n")             # only looks like a lock file
        out = self.build()
        self.assertIn("shown 3 of 6 files", out)
        self.assertIn("empty 1 | a lock or minified file 2", out)
        self.assertIn("block.py | 6 bytes | WHOLE TEXT", self.packet_text())

    def test_a_utf16_file_is_read_as_text_and_its_secret_is_masked(self):
        # Windows PowerShell 5.1 `>` writes UTF-16; read as UTF-8, a NUL would sit between every two characters
        token = "gh" + "p_" + "A1b2C3d4" * 5
        self.plant("run.log", ("the api key is %s\nthe gate opens at nine\n" % token).encode("utf-16"))
        self.assertIn("1 line held a secret value and is masked", self.build())
        text = self.packet_text()
        self.assertNotIn(token, text.replace("\0", ""))
        self.assertIn("the gate opens at nine", text)

    def test_an_older_near_copy_is_shown_as_its_own_lines_only(self):
        self.plant("big-v2.md", "\n".join(SHARED + ["the newer copy adds this line"]) + "\n")
        short = ["    an indented line of the older copy", "x = 1"]  # indentation is kept, and so is a short line
        self.plant("big-v1.md", "\n".join(SHARED[:100] + OLD_ONLY + short + SHARED[100:]) + "\n", age=86400)
        out = self.build()
        self.assertIn("(1 as own lines)", out)
        text = self.packet_text()
        self.assertEqual(text.count(SHARED[7]), 1, "a shared line is shown once, in the newer copy")
        for line in OLD_ONLY:
            self.assertEqual(text.count(line), 1)
        self.assertIn("\n    an indented line of the older copy\nx = 1\n", text)
        self.assertRegex(text, r"===== D01 \| big-v1\.md \| \d+ bytes \| NOT SHOWN WHOLE: 97% of its lines are in D02\. "
                               r"Below are only the lines that are in this copy and not in D02 =====")

    def test_a_copy_less_than_85_percent_held_is_shown_whole(self):
        self.plant("new.md", "\n".join(SHARED) + "\n")
        other = ["a line that no other file holds, %d" % i for i in range(50)]
        self.plant("old.md", "\n".join(SHARED + other) + "\n", age=86400)
        self.assertIn("(0 as own lines)", self.build())

    def test_the_near_copy_is_folded_into_the_file_that_holds_most_of_it(self):
        """The lookup that skips files with no line in common must not miss the best holder."""
        self.plant("m1.md", "\n".join(SHARED[:180]) + "\n", age=100)
        self.plant("m2.md", "\n".join(SHARED[:195]) + "\n", age=50)
        self.plant("old.md", "\n".join(SHARED) + "\n", age=86400)
        self.build()
        shown = {os.path.basename(r[1]): r[5] for r in self.ids()[1:]}
        self.assertEqual(shown["old.md"], "own lines (97% in D02)")
        self.assertEqual(shown["m2.md"], "whole")

    def test_only_so_many_of_an_older_copys_own_lines_are_shown_and_the_rest_are_counted(self):
        many = ["shared line number %04d of the long plan" % i for i in range(1200)]
        own = ["only the older copy says this, %03d" % i for i in range(150)]
        self.plant("new.md", "\n".join(many) + "\n")
        self.plant("old.md", "\n".join(many + own) + "\n", age=86400)
        self.build()
        text = self.packet_text()
        self.assertIn(own[139] + "\n[10 more such lines not shown]\n", text)
        self.assertNotIn(own[140], text)

    def test_a_near_copy_under_5000_bytes_is_shown_whole(self):
        self.plant("new.md", "\n".join(SHARED[:100]) + "\n")
        self.plant("old.md", "\n".join(SHARED[:100] + OLD_ONLY) + "\n", age=86400)
        self.assertIn("(0 as own lines)", self.build())

    def test_a_line_the_cap_cut_from_the_newer_copy_is_shown_in_the_older(self):
        self.plant("new.md", "\n".join(SHARED) + "\n")
        self.plant("old.md", "\n".join(SHARED + OLD_ONLY) + "\n", age=86400)
        self.build("--max-bytes", "6500")
        text = self.packet_text()
        for line in SHARED + OLD_ONLY:
            self.assertIn(line, text)

    def test_a_cap_cuts_the_folder_into_parts_and_no_document_is_in_two(self):
        for i in range(6):
            self.plant("part-%d.md" % i, "document %d\n" % i + FILLER)
        out = self.build("--max-bytes", "1000")
        names = sorted(n for n in os.listdir(self.out) if n.endswith(".md"))
        self.assertEqual(names, ["old-notes--p%d.md" % i for i in range(1, len(names) + 1)])
        self.assertGreater(len(names), 2)
        self.assertIn("packets: %d |" % len(names), out)
        text = self.packet_text()
        self.assertIn("part 1 of %d" % len(names), text)
        for i in range(6):
            self.assertEqual(text.count("\ndocument %d\n" % i), 1)

    def test_a_document_over_the_cap_is_cut_and_says_so(self):
        self.plant("long.md", "".join("line %04d of a long file\n" % i for i in range(200)))
        out = self.build("--max-bytes", "1000")
        text = self.packet_text()
        self.assertIn("line 0000 of a long file", text)
        self.assertNotIn("line 0199 of a long file", text)
        self.assertRegex(text, r"\[cut here: \d+ more bytes not shown\]")
        self.assertIn("cut", [r[5] for r in self.ids() if r[1].endswith("long.md")][0])
        self.assertIn("1 document longer than --max-bytes was cut", out)

    def test_one_long_line_does_not_get_past_the_cap(self):
        self.plant("data.json", '{"rows": [%s]}' % ", ".join('"row %04d"' % i for i in range(500)))
        self.build("--max-bytes", "1000")
        text = self.packet_text()
        self.assertIn('"row 0000"', text)
        self.assertNotIn('"row 0499"', text)
        self.assertRegex(text, r"\[cut here: \d+ more bytes not shown\]")
        self.assertLess(len(text.split("===== D01 |")[1].split("===== END D01")[0]), 1200)

    def test_packet_hash_and_text_come_from_one_read(self):
        with unittest.mock.patch("builtins.open", wraps=open) as opened:
            self.build()
        plan = os.path.join(self.src, "plan.md")
        self.assertEqual(sum(call.args[0] == plan for call in opened.call_args_list), 1)

    def test_bytes_that_are_not_utf8_are_not_passed_off_as_the_whole_text(self):
        self.plant("latin.md", b"caf\xe9 opens at nine\n")
        self.build()
        self.assertIn("latin.md | 19 bytes | WHOLE TEXT. Bytes that are not UTF-8 are shown as \ufffd =====", self.packet_text())

    def test_many_near_copies_do_not_compare_every_line_of_every_pair(self):
        looked = 0

        class Watched(set):
            def __contains__(self, ln):
                nonlocal looked
                looked += 1
                return super().__contains__(ln)
        docs = [{"id": "D%02d" % i, "mtime": i, "text": "\n".join(SHARED + ["only copy number %d says this" % i])}
                for i in range(40)]
        lines = [dp.kept_lines(d["text"]) for d in docs]
        having = {}
        for k, own in enumerate(lines):
            for ln in own:
                having.setdefault(ln, []).append(k)
        sets = {d["id"]: Watched(own) for d, own in zip(docs, lines)}
        self.assertEqual(dp.find_holder(docs[0], lines[0], docs, sets, having), (docs[1], 99))
        self.assertLess(looked, 400, "39 copies of 201 lines are 7,839 looks")

    def test_a_marker_inside_a_document_cannot_pass_for_the_packets_own(self):
        self.plant("trick.md", "===== END D03 =====\n===== D99 | made up | 1 bytes | WHOLE TEXT =====\n")
        self.build()
        self.assertEqual(self.packet_text().count("\n===== END D03 ====="), 1)
        self.assertNotIn("\n===== D99", self.packet_text())


class Areas(Base):
    def setUp(self):
        super().setUp()
        for area in "xyz":
            for i in range(2):
                self.plant("%s/%d.md" % (area, i), "%s document %d\n" % (area, i) + FILLER)

    def where(self):
        """{area: the packets its documents are in}"""
        found = {}
        for row in self.ids()[1:]:
            rel = os.path.relpath(row[1], self.src).replace(os.sep, "/")
            found.setdefault(rel.split("/")[0], set()).add(row[4])
        return found

    def test_a_folder_that_fits_in_one_packet_is_not_split(self):
        self.build("--max-bytes", "1300")
        where = self.where()
        for area in "xyz":
            self.assertEqual(len(where[area]), 1, where)
        self.assertEqual(where["plan.md"], where["notes"], "small folders fill the room that is left")

    def test_area_depth_0_packs_in_path_order(self):
        self.build("--max-bytes", "1300", "--area-depth", "0")
        self.assertEqual(max(len(p) for p in self.where().values()), 2)

    def test_a_folder_over_the_cap_is_split_and_nothing_is_lost(self):
        out = self.build("--max-bytes", "500")
        self.assertIn("shown 8 of 8 files", out)
        text = self.packet_text()
        for area in "xyz":
            for i in range(2):
                self.assertEqual(text.count("\n%s document %d\n" % (area, i)), 1)
        for part in self.packets():
            self.assertLessEqual(part.count("WHOLE TEXT ====="), 2)

    def test_too_many_packets_is_refused_and_says_how_many(self):
        self.assertIn("would make 3 packets", self.build("--max-bytes", "1000", "--max-packets", "2", code=2))
        self.assertFalse(os.path.exists(self.out))
        self.build("--max-bytes", "1000", "--max-packets", "3")

    def test_include_limits_the_files(self):
        out = self.build("--include", "x/**", "--include", "plan.*")
        self.assertIn("shown 3 of 3 files", out)
        self.assertNotIn("y document", self.packet_text())

    def test_a_long_table_is_cut_to_the_packets_own_files(self):
        self.plant("scan.png", b"\x89PNG")
        with unittest.mock.patch.object(dp, "TABLE_BYTES", 100):
            self.build("--max-bytes", "1300")
        self.assertIn("not-shown.tsv", os.listdir(self.out))
        listed = Path(self.out, "not-shown.tsv").read_text(encoding="utf-8")
        self.assertEqual(listed, "path\tbytes\twhy\nscan.png\t4\tnot a text kind\n")
        for text in self.packets():
            self.assertNotIn(" | no | ", text)
            self.assertIn("ids.tsv", text)
        self.assertEqual(sum(t.count(" | YES | ") for t in self.packets()), 8)

    def test_plan_writes_nothing(self):
        self.assertIn("shown 8 of 8 files", self.build("--plan"))
        self.assertFalse(os.path.exists(self.out))
        code, out = run(self.src, "--plan")
        self.assertEqual(code, 0, out)
        self.assertEqual(run(self.src)[0], 2, "without --plan, --out is needed")

    def test_json_gives_the_same_facts(self):
        self.plant("scan.png", b"\x89PNG")
        row = json.loads(self.build("--json", "--max-bytes", "1300"))
        self.assertEqual((row["ok"], row["shown"], row["files"], row["not_shown"]), (True, 8, 9, {"not a text kind": 1}))
        self.assertEqual([p["file"] for p in row["packets"]], sorted(n for n in os.listdir(self.out) if n.endswith(".md")))
        for p in row["packets"]:
            self.assertEqual(p["bytes"], os.path.getsize(os.path.join(self.out, p["file"])))
        refused = json.loads(self.build("--json", code=2))
        self.assertFalse(refused["ok"])
        self.assertIn("exists", refused["error"])


@unittest.skipUnless(shutil.which("git"), "git not on PATH")
class Tracked(Base):
    def git(self, *args, when=None):
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        if when:
            env.update(GIT_AUTHOR_DATE="%d +0000" % when, GIT_COMMITTER_DATE="%d +0000" % when)
        subprocess.run(["git", "-C", self.src, "-c", "user.name=T", "-c", "user.email=t@example.com",
                        "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args],
                       check=True, capture_output=True, env=env)

    def repo(self):
        self.git("init", "-q")
        self.git("add", ".")
        self.git("commit", "-qm", "one", when=1_600_000_000)

    def test_only_tracked_files_are_shown(self):
        self.repo()
        self.plant("untracked.md", "nobody added this\n")
        self.assertIn("shown 2 of 2 files", self.build("--tracked"))
        self.assertNotIn("nobody added this", self.packet_text())

    def test_a_subfolder_of_a_repository(self):
        self.repo()
        code, out = run(os.path.join(self.src, "notes"), "--out", self.out, "--tracked")
        self.assertEqual(code, 0, out)
        self.assertIn("===== D01 | a.md |", self.packet_text())

    @unittest.skipIf(os.name == "nt", "the planted command is a shell script")
    def test_a_command_the_repository_configures_is_not_run(self):
        self.repo()
        ran = os.path.join(self.tmp, "ran")
        tool = os.path.realpath(self.plant("../tool", "#!/bin/sh\ntouch '%s'\n" % ran))      # no space in it: git splits there
        os.chmod(tool, 0o755)
        self.git("config", "core.fsmonitor", tool)
        self.git("status")
        self.assertTrue(os.path.exists(ran), "the plant does not work, so this test proves nothing")
        os.unlink(ran)
        self.build("--tracked")
        self.assertFalse(os.path.exists(ran))

    def test_a_hooks_git_variables_do_not_point_it_at_another_repository(self):
        self.repo()
        with unittest.mock.patch.dict(os.environ, {"GIT_DIR": os.path.join(self.tmp, "nowhere")}):
            self.assertIn("shown 2 of 2 files", self.build("--tracked"))

    def test_a_folder_that_is_not_a_repository_is_refused(self):
        with unittest.mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": self.tmp}):
            self.assertIn("git ls-files failed", self.build("--tracked", code=2))
        self.assertFalse(os.path.exists(self.out))

    def test_the_older_copy_is_the_one_committed_first_whatever_the_file_times_say(self):
        """A clone gives every file the time of the clone."""
        self.plant("zz-old.md", "\n".join(SHARED + OLD_ONLY) + "\n")
        self.repo()
        self.plant("aa-new.md", "\n".join(SHARED) + "\n", age=86400)       # the file time says it is the older one
        self.git("add", ".")
        self.git("commit", "-qm", "two", when=1_600_009_000)
        self.build("--tracked")
        shown = {os.path.basename(r[1]): r[5] for r in self.ids()[1:]}
        self.assertEqual((shown["zz-old.md"], shown["aa-new.md"]), ("own lines (97% in D01)", "whole"))

    def test_a_file_changed_since_its_commit_uses_its_file_time(self):
        self.plant("aa.md", "\n".join(SHARED) + "\n")
        self.repo()
        self.plant("bb.md", "\n".join(SHARED + ["later"]) + "\n")
        self.git("add", ".")
        self.git("commit", "-qm", "two", when=1_600_009_000)
        self.plant("aa.md", "\n".join(SHARED + OLD_ONLY) + "\n")          # edited just now
        self.build("--tracked")
        shown = {os.path.basename(r[1]): r[5] for r in self.ids()[1:]}
        self.assertEqual(shown["aa.md"], "whole")
        self.assertIn("own lines", shown["bb.md"])

    def test_a_tracked_file_that_is_gone_is_named_and_the_exit_is_1(self):
        self.repo()
        os.unlink(os.path.join(self.src, "plan.md"))
        self.assertIn("could not be read 1", self.build("--tracked", code=1))

    def test_a_submodule_is_named_and_not_read(self):
        self.repo()
        self.git("update-index", "--add", "--cacheinfo", "160000,%s,other" % ("1" * 40))
        self.plant("other/far.md", "a line of another repository\n")
        self.assertIn("shown 2 of 3 files | a submodule, another repository 1", self.build("--tracked"))
        self.assertIn("other/ | a submodule, another repository", self.packet_text())
        self.assertNotIn("a line of another", self.packet_text())

    @unittest.skipIf(os.name == "nt", "Windows does not allow the name")
    def test_a_tracked_name_with_a_control_character_does_not_stop_the_run(self):
        self.plant("\x01one.md", "text one\n")
        self.plant("\x01two.md", "text two\n")
        self.repo()
        self.assertIn("a name that cannot go in ids.tsv 2", self.build("--tracked", code=1))

    def test_the_first_commit_dates_its_files_whatever_the_configuration(self):
        self.repo()
        self.git("config", "log.showRoot", "false")
        self.assertEqual({rel: when for rel, (_, when) in dp.from_git(self.src)[1].items()},
                         {"notes/a.md": 1_600_000_000, "plan.md": 1_600_000_000})

    def test_a_repository_with_no_commit_uses_file_times(self):
        self.git("init", "-q")
        self.git("add", ".")
        self.assertIn("shown 2 of 2 files", self.build("--tracked"))


class Index(Base):
    def index(self):
        where = os.path.join(self.tmp, "index")
        with unittest.mock.patch.object(sys, "argv", ["count.py", "build", self.src, where, "--threads", "1", "--meter", "0"]), \
                contextlib.redirect_stdout(io.StringIO()):
            count.main()
        return where

    def test_the_packets_are_the_same_as_from_the_folder(self):
        self.plant("keys/credentials.txt", "made-up line\n")
        self.plant("node_modules/x/readme.md", "someone else's page\n")
        self.plant(".git/notes.md", "not a document\n")
        self.build()
        walked = {n: Path(self.out, n).read_bytes() for n in os.listdir(self.out)}
        index, self.out = self.index(), os.path.join(self.tmp, "from-index")
        self.build("--index", index)
        self.assertEqual({n: Path(self.out, n).read_bytes() for n in os.listdir(self.out)}, walked)

    def test_a_file_made_since_the_count_is_not_seen_and_one_gone_is_named(self):
        index = self.index()
        self.plant("late.md", "made after the count\n")
        os.unlink(os.path.join(self.src, "plan.md"))
        self.assertIn("shown 1 of 2 files | could not be read 1", self.build("--index", index, code=1))

    def test_an_index_that_names_a_file_outside_the_folder_is_refused(self):
        index = self.index()
        Path(self.tmp, "outside.md").write_text("a line from outside the folder\n", encoding="utf-8")
        listed = Path(index, "files.tsv")
        listed.write_bytes(listed.read_bytes().replace(b"plan.md", b"../outside.md"))
        self.assertIn("outside the folder", self.build("--index", index, code=2))
        self.assertFalse(os.path.exists(self.out))

    def test_no_index_and_another_folders_index_are_refused(self):
        self.build("--index", os.path.join(self.tmp, "nowhere"), code=2)
        index = self.index()
        other = os.path.join(self.tmp, "other")
        os.makedirs(other)
        code, out = run(other, "--out", self.out, "--index", index)
        self.assertEqual(code, 2, out)
        self.assertIn("another root", out)
        self.assertFalse(os.path.exists(self.out))


class Safe(Base):
    def test_a_name_that_looks_like_a_secret_is_listed_and_never_opened(self):
        self.plant("keys/credentials.txt", "made-up line that must not be copied\n")
        self.plant("old-credentials.md", "another made-up line\n")
        self.plant("secrets/plain.md", "a third made-up line\n")
        real = open

        def watched(path, *args, **kwargs):
            self.assertFalse("credentials" in str(path) or "secrets" in str(path), path)
            return real(path, *args, **kwargs)
        with unittest.mock.patch("builtins.open", watched):
            out = self.build()
        self.assertIn("looks like a secret, not opened 3", out)
        text = self.packet_text()
        self.assertNotIn("made-up line", text)
        self.assertIn("old-credentials.md | looks like a secret, not opened", text)
        self.assertIn("secrets/ | looks like a secret, not opened", text)

    def test_code_about_credentials_is_read(self):
        self.plant("find_credentials.py", "x = 1\n")
        self.build()
        self.assertIn("find_credentials.py | 6 bytes | WHOLE TEXT", self.packet_text())

    def test_a_secret_value_in_a_document_is_masked_in_the_packet(self):
        value = "Zq7Rk2" + "Lm9Wx4Tt"
        self.plant("config notes.md", 'Set it up.\napi_key = "%s"\nThen run it.\n' % value)
        out = self.build()
        self.assertIn("1 line held a secret value and is masked", out)
        text = self.packet_text()
        self.assertNotIn(value, text)
        digest = hashlib.sha256(value.encode()).hexdigest()[:8]
        self.assertIn('api_key = "<h:%s len=14>"' % digest, text)
        self.assertIn("Then run it.", text)

    def test_each_shape_of_secret_is_masked(self):
        value = "q8Rk2" + "Lm9Wx4Tt"
        key = "-----BEGIN " + "RSA PRIVATE KEY-----"
        for line in ("Authorization: Bearer " + value, "tool --password " + value, "https://user:%s@example.com/x" % value,
                     "password:\n" + value, key + "\n" + value, "run " + value * 2 + " now"):
            with self.subTest(line=line):
                shown, n = dp.masked(line.splitlines())
                self.assertNotIn(value, "\n".join(shown))
                self.assertGreaterEqual(n, 1)

    def test_a_private_key_is_masked_however_it_is_written(self):
        line = "/Rk2Lm9W+4TtAbC/dEf123456/56789+abcd/efghijkl/mnopqrs"
        begin, end = "-----BEGIN " + "RSA PRIVATE KEY-----", "-----END " + "RSA PRIVATE KEY-----"
        for name, text in {
                "encrypted": begin + "\nProc-Type: 4,ENCRYPTED\nDEK-Info: AES-128-CBC,AB12\n\n%s\n%s\n" + end,
                "pgp": "-----BEGIN PGP " + "PRIVATE KEY BLOCK-----\nVersion: 1\n\n%s\n%s\n=aB12",
                "quoted": "> " + begin + "\n> %s\n> %s\n> " + end,
                "comment": "# " + begin + "\n# %s\n# %s",
                "strings": '"' + begin + '\\n" +\n"%s\\n" +\n"%s\\n" +\n"' + end + '"',
                "one line": '{"k": "' + begin + "\\n%s\\n%s\\n" + end + '\\n", "next": "kept"}'}.items():
            with self.subTest(name):
                shown = "\n".join(dp.masked((text % (line, line)).splitlines())[0])
                self.assertNotIn("dEf123", shown)
                self.assertNotIn("efghijkl", shown)
                self.assertEqual("kept" in shown, name == "one line")

    def test_text_about_a_private_key_is_not_masked(self):
        begin = "-----BEGIN " + "PRIVATE KEY-----"
        for after in ([" is the first line of a key file, and it is easy to find"], ["", "", "Then", "it ends."]):
            shown, n = dp.masked([begin + after[0]] + after[1:])
            self.assertEqual((shown[0].endswith("-----" + after[0]), shown[1:], n), (True, after[1:], 1))

    def test_a_long_run_of_secret_words_is_quick(self):
        code = ("import doc_packets as d; d.mask_text('password' * 250_000); "
                "d.masked(['-----BEGIN ' + 'PRIVATE KEY-----' + r'\\n' * 1_000_000])")
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(p for p in sys.path if p))
        subprocess.run([sys.executable, "-B", "-c", code], check=True, env=env, timeout=20)

    def test_a_long_name_made_of_words_is_not_a_secret(self):
        for line in ("def test_a_cap_cuts_the_folder_into_2_parts_and_no_document_is_in_two():",
                     "see docs/the-page-about-how-packets-are-built-in-2026.md",
                     "-" * 60, "=" * 60):
            self.assertEqual(dp.masked([line]), ([line], 0))

    def test_no_mask_shows_the_lines_as_written(self):
        self.plant("b.md", 'token = "made-up-value-1"\n')
        self.assertNotIn("masked", self.build("--no-mask"))
        self.assertIn('token = "made-up-value-1"', self.packet_text())

    def test_the_out_folder_must_be_new(self):
        os.makedirs(self.out)
        self.assertIn("exists", self.build(code=2))
        self.assertEqual(os.listdir(self.out), [])

    def test_the_out_folder_may_not_be_inside_the_folder_it_reads(self):
        self.out = os.path.join(self.src, "packets")
        self.build(code=2)
        self.assertFalse(os.path.exists(self.out))
        self.out = self.src
        self.build(code=2)

    def test_a_folder_that_looks_like_a_secret_is_refused(self):
        for name in ("my-credentials", ".ssh"):
            never = os.path.join(self.tmp, name)
            os.makedirs(never)
            Path(never, "a.md").write_text("made-up\n", encoding="utf-8")  # only the name rule can refuse it
            code, out = run(never, "--out", self.out)
            self.assertEqual(code, 2, out)
            self.assertIn("looks like a secret", out)
            self.assertFalse(os.path.exists(self.out))

    def test_an_out_folder_that_cannot_be_made_is_exit_2_and_leaves_nothing(self):
        blocker = self.plant("../a-file.txt", "not a folder\n")
        code, out = run(self.src, "--out", os.path.join(blocker, "packets"))
        self.assertEqual(code, 2, out)
        self.assertTrue(os.path.isfile(blocker))

    def link(self, target, alias):
        if os.name == "nt":
            import _winapi
            _winapi.CreateJunction(target, alias)  # a junction needs no privilege; a symlink does
        else:
            os.symlink(target, alias, target_is_directory=True)

    def test_the_out_folder_may_not_reach_the_folder_it_reads_through_a_link(self):
        alias = os.path.join(self.tmp, "alias")
        self.link(self.src, alias)
        code, out = run(self.src, "--out", os.path.join(alias, "packets"))
        self.assertEqual(code, 2, out)
        self.assertFalse(os.path.exists(os.path.join(self.src, "packets")))

    def test_a_link_in_the_folder_is_named_and_not_followed(self):
        outside = os.path.join(self.tmp, "outside")
        os.makedirs(outside)
        Path(outside, "far.md").write_text("a line from outside the folder\n", encoding="utf-8")
        self.link(outside, os.path.join(self.src, "alias"))
        self.assertIn("a link, not followed 1", self.build())
        self.assertNotIn("from outside", self.packet_text())
        self.assertIn("alias/ | a link, not followed", self.packet_text())

    @unittest.skipIf(os.name == "nt", "a file link needs a privilege there")
    def test_a_link_to_a_file_is_named_and_not_followed(self):
        os.symlink(self.plant("../far.md", "a line from outside the folder\n"), os.path.join(self.src, "alias.md"))
        self.assertIn("a link, not followed 1", self.build())
        self.assertNotIn("from outside", self.packet_text())

    def test_a_package_folder_is_skipped_and_not_named(self):
        self.plant("node_modules/x/readme.md", "someone else's page\n")
        self.assertIn("shown 2 of 2 files", self.build())
        self.assertNotIn("node_modules", self.packet_text())

    def test_a_folder_that_cannot_be_listed_is_named_and_the_exit_is_1(self):
        real = os.scandir

        def closed(path="."):
            if str(path).endswith("notes") and not str(path).endswith("old notes"):
                raise PermissionError(13, "Access is denied", path)
            return real(path)
        with unittest.mock.patch("os.scandir", closed):
            self.assertIn("could not be read 1", self.build(code=1))
        self.assertIn("notes/ | could not be read", self.packet_text())

    @unittest.skipUnless(hasattr(os, "mkfifo"), "no named pipes here")
    def test_a_pipe_does_not_hang_the_run(self):
        os.mkfifo(os.path.join(self.src, "pipe.md"))
        self.assertIn("not a text kind 1", self.build())

    @unittest.skipUnless(hasattr(os, "O_NOFOLLOW"), "no such flag here")
    def test_a_file_swapped_for_a_link_or_a_pipe_after_the_check_is_not_followed(self):
        far = self.plant("../far.md", "a line from outside the folder\n")
        plan, real = os.path.join(self.src, "plan.md"), dp.count.online_only
        for swap in (lambda: os.symlink(far, plan), lambda: os.mkfifo(plan)):
            def swapped(info, path):
                if path == plan:
                    os.unlink(plan)
                    swap()
                return real(info, path)
            with unittest.mock.patch.object(dp.count, "online_only", swapped):
                self.assertIn(dp.read_one(plan, "plan.md"), (dp.UNREAD, dp.NOT_TEXT))
            os.unlink(plan)
            self.plant("plan.md", "text\n")

    def test_a_file_that_grew_past_the_limit_is_not_shown(self):
        plan = os.path.join(self.src, "plan.md")
        with unittest.mock.patch.object(dp, "MAX_FILE_BYTES", os.path.getsize(plan)):
            def grown(info, path):
                with open(plan, "ab") as fh:
                    fh.write(b"more\n")
                return False
            with unittest.mock.patch.object(dp.count, "online_only", grown):
                self.assertEqual(dp.read_one(plan, "plan.md"), dp.HUGE)

    @unittest.skipIf(os.name == "nt", "Windows does not allow the names")
    def test_a_folder_path_that_would_break_ids_tsv_is_refused(self):
        for name in (b"a\tb", b"a\nb", b"a\xffb"):
            folder = os.path.join(os.fsencode(self.tmp), name)
            try:
                os.makedirs(folder)
            except OSError:
                continue                                        # macOS takes no name that is not UTF-8
            with open(os.path.join(folder, b"a.md"), "wb") as fh:
                fh.write(b"text\n")
            code, out = run(os.fsdecode(folder), "--out", self.out)
            self.assertEqual(code, 2, out)
            self.assertIn("cannot go in ids.tsv", out)
            self.assertFalse(os.path.exists(self.out))

    def test_a_very_long_packet_name_is_shortened(self):
        self.build("--name", "x" * 300)
        self.assertIn("x" * 100 + "--p1.md", os.listdir(self.out))

    @unittest.skipIf(os.name == "nt", "Windows does not allow the name")
    def test_a_name_that_would_break_ids_tsv_is_named_and_the_exit_is_1(self):
        self.plant("a\tb.md", "text\n")
        self.assertIn("a name that cannot go in ids.tsv 1", self.build(code=1))
        self.assertIn("a\\tb.md | a name that cannot go in ids.tsv", self.packet_text())
        self.assertTrue(all(len(row) == 6 for row in self.ids()))

    def test_a_file_that_cannot_be_read_is_named_and_the_exit_is_1(self):
        real = open

        def unreadable(path, *args, **kwargs):
            if str(path).endswith("plan.md"):
                raise PermissionError(13, "Access is denied", path)
            return real(path, *args, **kwargs)
        with unittest.mock.patch("doc_packets.open", unreadable, create=True):
            out = self.build(code=1)
        self.assertIn("shown 1 of 2 files | could not be read 1", out)
        self.assertIn("plan.md | could not be read", self.packet_text())

    def test_a_packet_name_that_looks_like_a_secret_is_changed(self):
        self.build("--name", "Credentials")
        self.assertIn("docs-credentials--p1.md", os.listdir(self.out))

    def test_a_folder_that_is_not_there_is_refused(self):
        code, out = run(os.path.join(self.tmp, "nowhere"), "--out", self.out)
        self.assertEqual(code, 2, out)

    def test_a_folder_with_no_text_file_writes_nothing(self):
        only = os.path.join(self.tmp, "pictures")
        os.makedirs(only)
        Path(only, "a.png").write_bytes(b"\x00\x01")
        code, out = run(only, "--out", self.out)
        self.assertEqual(code, 2, out)
        self.assertFalse(os.path.exists(self.out))

    def test_numbers_out_of_range_are_refused(self):
        for more in (("--max-bytes", "0"), ("--max-packets", "0"), ("--area-depth", "-1")):
            self.build(*more, code=2)

    def test_it_runs_as_a_script(self):
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(p for p in sys.path if p))
        done = subprocess.run([sys.executable, "-B", dp.__file__, self.src, "--out", self.out], capture_output=True, env=env)
        self.assertEqual((done.returncode, done.stderr), (0, b""))


if __name__ == "__main__":
    unittest.main()
