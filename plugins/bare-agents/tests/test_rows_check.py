"""Tests for rows_check.py. Offline, with made-up documents and answers only."""
import csv
import hashlib
import io
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import pytest

import rows_check
from rows_check import check, mask_text, quote_in

SCRIPTS = Path(rows_check.__file__).resolve().parent

DOCS = {"docs/a.md": "# Gate\n\nThe gate opens at nine. Bring the red folder and both keys.\n"
                     "Leave by the side door, sign the sheet, and hand the red folder back to the front "
                     "desk before the hour is up.\n",
        "docs/b.md": "Tests run on every core.\nNothing is *installed*: a clone is the whole set-up.\n"}
IDS = "id\tpath\tbytes\nD01\tdocs/a.md\t1\nD02\tdocs/b.md\t2\n"
GOOD = ("Here is what I found.\n\n"
        "DOC | D01 | keep | a note about the gate\n"
        'FIND | D01 | "The gate opens at nine." | the opening time\n'
        "DOC | D02 | park | how the tests run\n"
        "FIND | D02 | tests run on every core | the case differs, the words are there\n")
RULES = ("--once", "DOC", "--quote", "FIND:3", "--allow", "DOC:3=keep,park,drop")
SECRET = "Zq7Rk2" + "Lm9Wx4Tt"  # made up, and joined at run time


def run(*argv):
    out = io.StringIO()
    with redirect_stdout(out), redirect_stderr(out):
        try:
            code = rows_check.main([str(a) for a in argv])
        except SystemExit as stopped:
            code = stopped.code
    return code, out.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        for rel, text in DOCS.items():
            self.write(rel, text)
        self.ids = self.write("ids.tsv", IDS)

    def write(self, rel, text):
        path = os.path.join(self.tmp, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(text if isinstance(text, bytes) else text.encode("utf-8"))
        return path

    def read(self, path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()

    def check(self, answer, *more, rules=RULES):
        return run(self.write("answers/p1.answer.md", answer), "--ids", self.ids, *rules, *more)


class Holds(Base):
    def test_rows_that_hold_are_counted_and_the_exit_is_0(self):
        code, out = self.check(GOOD)
        self.assertEqual(code, 0, out)
        self.assertIn("answers 1 | rows 4 | ids 2: answered once 2, missing 0, doubled 0 | "
                      "quotes 2: exact 2, near 0, not found 0 | problems 0", out)

    def test_a_table_row_a_bullet_and_code_marks_are_read_as_rows(self):
        code, out = self.check("| DOC | D01 | keep | the gate |\n- `FIND | D01 | Bring the red folder | what to bring`\n"
                               "* doc | D02 | drop | lower-case tag\n|---|---|---|---|\n")
        self.assertEqual(code, 0, out)
        self.assertIn("rows 3 | ids 2: answered once 2", out)

    def test_a_decorated_row_is_checked_and_not_passed_over_as_prose(self):
        for line in ("**FIND** | D01 | made up", "1. FIND | D01 | made up", "> FIND | D01 | made up",
                     "- **`FIND`** | D01 | made up", "| **FIND** | D01 | made up |"):
            code, out = self.check(GOOD + line + "\n")
            self.assertEqual(code, 1, line + out)
            self.assertIn("not found 1", out)

    def test_an_escaped_bar_may_end_a_row(self):
        self.write("docs/b.md", "It ends in a bar |\n")
        for line in ("FIND | D02 | It ends in a bar \\|\n", "| FIND | D02 | It ends in a bar \\||\n"):
            code, out = self.check(line, "--out", os.path.join(self.tmp, "%d.tsv" % len(line)), rules=("--quote", "FIND:3"))
            self.assertEqual(code, 0, out)
            self.assertEqual(self.read(os.path.join(self.tmp, "%d.tsv" % len(line))), "FIND\tD02\tIt ends in a bar |\n")

    def test_a_bar_inside_a_cell_is_written_with_a_backslash(self):
        self.write("docs/b.md", "Columns: id | date | bytes\n")
        code, out = self.check("DOC | D01 | keep | x\nDOC | D02 | keep | y\n"
                               "FIND | D02 | Columns: id \\| date \\| bytes | z\n")
        self.assertEqual(code, 0, out)
        self.assertIn("quotes 1: exact 1", out)

    def test_several_answers_are_checked_as_one_run(self):
        two = self.write("answers/p2.answer.md", "DOC | D02 | keep | from the second reader\n")
        one = self.write("answers/p1.answer.md", "DOC | D01 | keep | from the first reader\n")
        code, out = run(one, two, "--ids", self.ids, "--once", "DOC")
        self.assertEqual(code, 0, out)
        self.assertIn("answers 2 | rows 2 | ids 2: answered once 2", out)

    def test_a_folder_stands_for_the_answers_in_it(self):
        self.write("answers/p2.answer.md", "DOC | D02 | keep | from the second reader\n")
        self.write("answers/p1.answer.md", "DOC | D01 | keep | from the first reader\n")
        self.write("answers/notes.md", "DOC | D01 | keep | not an answer file\n")
        code, out = run(os.path.join(self.tmp, "answers"), "--ids", self.ids, "--once", "DOC")
        self.assertEqual(code, 0, out)
        self.assertIn("answers 2 | rows 2", out)

    def test_a_byte_order_mark_hides_no_row_and_refuses_no_list(self):
        self.write("ids.tsv", b"\xef\xbb\xbf" + IDS.encode())
        code, out = self.check("\ufeffDOC | D01 | keep | x\nDOC | D02 | keep | y\n", rules=("--once", "DOC"))
        self.assertEqual(code, 0, out)

    def test_a_utf16_document_is_read(self):
        for encoding in ("utf-16", "utf-16-le", "utf-16-be"):  # the last two have no byte-order mark
            self.write("docs/a.md", "The gate opens at nine.\n".encode(encoding))
            code, out = self.check("FIND | D01 | The gate opens at nine.\n", rules=("--quote", "FIND:3"))
            self.assertEqual(code, 0, encoding + out)


class Problems(Base):
    def test_a_quote_that_is_not_in_its_document_is_named_with_file_and_line(self):
        code, out = self.check(GOOD.replace("The gate opens at nine.", "The gate opens at ten."))
        self.assertEqual(code, 1, out)
        self.assertIn("quotes 2: exact 1, near 0, not found 1 | problems 1", out)
        self.assertIn("PROBLEM: p1.answer.md:4: FIND D01: QUOTE NOT FOUND in docs/a.md:", out)

    def test_a_quote_cut_inside_a_word_is_not_word_for_word(self):
        code, out = self.check(GOOD.replace("The gate opens at nine.", "ens at nin"))
        self.assertEqual(code, 1, out)
        self.assertIn("quotes 2: exact 1, near 0, not found 1", out)

    def test_a_quote_from_another_document_is_not_found_in_its_own(self):
        code, out = self.check(GOOD.replace("FIND | D02 | tests run on every core",
                                            "FIND | D01 | tests run on every core"))
        self.assertEqual(code, 1, out)
        self.assertIn("not found 1", out)

    def test_a_missing_row_and_a_doubled_row_are_both_problems(self):
        code, out = self.check(GOOD.replace("DOC | D02 | park", "DOC | D01 | park"))
        self.assertEqual(code, 1, out)
        self.assertIn("ids 2: answered once 0, missing 1, doubled 1", out)
        self.assertIn("PROBLEM: D01 has 2 DOC rows (p1.answer.md:3, p1.answer.md:5)", out)
        self.assertIn("PROBLEM: D02 has 0 DOC rows", out)

    def test_an_id_that_is_not_in_the_list_is_a_problem(self):
        code, out = self.check(GOOD + "DOC | D09 | keep | made up by the reader\n")
        self.assertEqual(code, 1, out)
        self.assertIn("PROBLEM: p1.answer.md:7: DOC D09: no such id in ids.tsv", out)

    def test_a_value_outside_the_allowed_ones_is_a_problem(self):
        code, out = self.check(GOOD.replace("DOC | D02 | park", "DOC | D02 | maybe"))
        self.assertEqual(code, 1, out)
        self.assertIn("PROBLEM: p1.answer.md:5: DOC D02: cell 3 is 'maybe', not one of keep, park, drop", out)

    def test_a_row_too_short_for_its_rule_is_a_problem(self):
        code, out = self.check(GOOD + "FIND | D02\n")
        self.assertEqual(code, 1, out)
        self.assertIn("PROBLEM: p1.answer.md:7: FIND D02: no cell 3", out)

    def test_a_reworded_quote_is_a_problem_unless_near_is_allowed(self):
        near = ("FIND | D01 | Leave by the side door, sign the sheet, and hand the red folder back to the front "
                "desk before the hour ends | one word differs\n")
        code, out = self.check(GOOD + near)
        self.assertEqual(code, 1, out)
        self.assertIn("quotes 3: exact 2, near 1, not found 0 | problems 1", out)
        self.assertIn("FIND D01: QUOTE ONLY NEAR", out)
        code, out = self.check(GOOD + near, "--near")
        self.assertEqual(code, 0, out)
        self.assertIn("quotes 3: exact 2, near 1, not found 0 | problems 0", out)

    def test_a_secret_value_in_a_row_is_not_printed(self):
        code, out = self.check(GOOD + 'FIND | D01 | db_password = "%s" | made up\n' % SECRET)
        self.assertEqual(code, 1, out)
        self.assertNotIn(SECRET, out)

    def test_a_secret_value_used_as_an_id_is_not_printed(self):
        token = "ghp" + "_" + "a1B2" * 9
        self.write("ids.tsv", IDS + token + "\tdocs/b.md\t1\n")
        code, out = self.check(GOOD, rules=("--once", "DOC"))
        self.assertEqual(code, 1, out)
        self.assertNotIn(token, out)

    def test_answers_that_share_a_file_name_are_told_apart_by_path(self):
        one = self.write("agent1/answer.md", "DOC | D01 | keep\n")
        two = self.write("agent2/answer.md", "DOC | D01 | keep\n")
        _, problems, good = check([one, two], self.ids, once=["DOC"])
        self.assertIn("D01 has 2 DOC rows (%s:1, %s:1)" % (one, two), problems)
        self.assertEqual(good, [])
        _, problems, _ = check([one, one], self.ids, once=["DOC"])  # one file given twice keeps its short name
        self.assertIn("D01 has 2 DOC rows (answer.md:1, answer.md:1)", problems)


class Quotes(unittest.TestCase):
    def test_marks_next_to_punctuation_fold_away(self):
        text = "This is **very important**. Run `make test`, then stop."
        for said in ("This is very important. Run make test, then stop.", "This is **very important**.", ". Run `make test`"):
            self.assertEqual(quote_in(said, text)[0], "exact", said)
        self.assertEqual(quote_in("very import", text)[0], "")
        self.assertEqual(quote_in("see (the note) here", "see (*the note*) here")[0], "exact")
        self.assertEqual(quote_in("Stop: now", "__Stop__: now")[0], "exact")

    def test_a_backslash_before_a_bar_in_the_document(self):
        text = "Rows are `TAG \\| id \\| cell` lines."
        self.assertEqual(quote_in("Rows are TAG | id | cell lines", text)[0], "exact")
        self.assertEqual(quote_in("Rows are TAG | path | cell lines", text)[0], "")
        self.assertEqual(quote_in("C:\\tools\\", "|C:\\tools\\|the folder|")[0], "exact")

    def test_only_dashes_are_no_quote(self):
        text = "- first point\n- second point \u2014 with a dash \u2013 or -- two\n\nwhen a == b it holds\n"
        for said in ("-", "--", "\u2013", "\u2014", "`-`", ""):
            self.assertEqual(quote_in(said, text), ("", 0.0), ascii(said))
        for said in ("- first point", "second point \u2014 with a dash", "=="):
            self.assertEqual(quote_in(said, text)[0], "exact", ascii(said))

    def test_a_quote_cut_inside_a_number_is_not_word_for_word(self):
        for said, text in (("5% of users", "Only 0.5% of users saw the fault."),
                           ("200 a month", "It costs 1,200 a month."), ("it costs 1", "It costs 1,200 a month."),
                           ("the rate was 3", "Last year the rate was 3.5 percent.")):
            self.assertNotEqual(quote_in(said, text)[0], "exact", said)
        for said, text in (("the rate was 3", "The rate was 3. Then it fell."),
                           ("0.5% of users", "Only 0.5% of users saw the fault."),
                           ("5% of users", "It was 0.5% of admins and 5% of users."), ("First item", "1.First item"),
                           ("users saw the fault", "Some users saw the fault.12 Then it went away."), ("2", "1,2,3")):
            self.assertEqual(quote_in(said, text), ("exact", 1.0), said)


    def test_a_cut_word_in_any_script_is_not_word_for_word(self):
        for said, text in (("caf", "a caf\u00e9 here"), ("cafe", "a cafe\u0301 here"),
                           ("\u043f\u0440\u0438\u0432", "\u043f\u0440\u0438\u0432\u0435\u0442"),
                           ("5% growth", "It was -5% growth.")):
            self.assertNotEqual(quote_in(said, text)[0], "exact", ascii(said))
        for said, text in (("\u4e2d\u6587", "\u8fd9\u662f\u4e2d\u6587\u53e5\u5b50"), ("some users", "some users\u00b9 left"),
                           ("caf\u00e9", "a cafe\u0301 here"), ("-5% growth", "It was -5% growth.")):
            self.assertEqual(quote_in(said, text)[0], "exact", ascii(said))

    def test_near_needs_80_percent_of_the_runs(self):
        text = "one two three four five six seven eight nine"  # five runs
        self.assertEqual(quote_in(text.replace("nine", "ten"), text), ("near", 0.8))
        self.assertEqual(quote_in(text.replace("eight", "ten"), text), ("", 0.6))

    def test_near_counts_the_words_of_every_script(self):
        self.assertEqual(quote_in("\u043a\u043e\u0442 \u0441\u044a\u0435\u043b gate", "The gate opens"), ("", 0.0))

    def test_a_long_run_and_many_quotes_of_a_long_document_stay_quick(self):
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import rows_check as r; r.mask_text('token' * 30000); "
                "t = 'The gate opens at nine. ' * 40000; [r.quote_in('made up %d times over again' % n, t) for n in range(200)]")
        subprocess.run([sys.executable, "-I", "-B", "-c", code, str(SCRIPTS)], check=True, timeout=20)


class Masked(Base):
    def test_a_quote_copied_with_its_mask_holds_only_for_that_value(self):
        line = "commit %s fixed the walk"
        self.write("docs/a.md", "# Log\n\n" + line % ("a1" * 20) + "\n")
        right, wrong = mask_text(line % ("a1" * 20)), mask_text(line % ("b2" * 20))
        self.assertIn("<h:", right)
        answer = self.write("answer.txt", "Q | D01 | %s\nQ | D01 | %s\n" % (right, wrong))
        _, problems, good = check([answer], self.ids, quote=["Q:3"])
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("answer.txt:2:", problems[0])
        self.assertEqual(good, [["Q", "D01", right]])

    def test_values_are_masked_and_plain_text_is_not(self):
        for text in ("Authorization: Bearer " + SECRET, "tool --password " + SECRET,
                     "https://user:" + SECRET + "@example.com/x", 'token: "' + SECRET + '"', "ghp" + "_" + "a1B2" * 9):
            masked = mask_text(text)
            self.assertIn("<h:", masked)
            self.assertNotIn(SECRET, masked)
            self.assertNotIn("a1B2a1B2", masked)
        for text in ("src/gate.py:12 opens at 09:00", "The token count is 1,200.", "user@example.com"):
            self.assertEqual(mask_text(text), text)


class GoodRows(Base):
    def test_out_keeps_the_rows_that_hold_and_leaves_out_the_rest(self):
        out_file = os.path.join(self.tmp, "good.tsv")
        code, out = self.check(GOOD.replace("The gate opens at nine.", "The gate opens at ten."), "--out", out_file)
        self.assertEqual(code, 1, out)
        self.assertIn("3 rows that hold -> ", out)
        self.assertEqual(self.read(out_file).splitlines(), [
            "DOC\tD01\tkeep\ta note about the gate", "DOC\tD02\tpark\thow the tests run",
            "FIND\tD02\ttests run on every core\tthe case differs, the words are there"])

    def test_out_masks_a_secret_value_in_a_row_that_holds(self):
        out_file = os.path.join(self.tmp, "good.tsv")
        code, out = self.check(GOOD.replace("a note about the gate", 'the reader copied api_key = "%s"' % SECRET),
                               "--out", out_file)
        self.assertEqual(code, 0, out)
        self.assertNotIn(SECRET, self.read(out_file))
        self.assertIn("DOC\tD01\tkeep\tthe reader copied api_key = \"<h:", self.read(out_file))

    def test_an_existing_output_is_never_written_over(self):
        kept = self.write("good.tsv", "earlier run\n")
        for option in ("--out", "--retry"):
            code, out = self.check(GOOD, option, kept)
            self.assertEqual(code, 2, out)
            self.assertEqual(self.read(kept), "earlier run\n")

    def test_a_missing_output_folder_is_found_before_anything_is_written(self):
        retry = os.path.join(self.tmp, "retry.tsv")
        code, out = self.check(GOOD, "--retry", retry, "--out", os.path.join(self.tmp, "nope", "good.tsv"))
        self.assertEqual(code, 2, out)
        self.assertFalse(os.path.exists(retry))

    def test_one_file_cannot_be_both_outputs(self):
        same = os.path.join(self.tmp, "same.tsv")
        code, out = self.check(GOOD, "--out", same, "--retry", same)
        self.assertEqual(code, 2, out)
        self.assertFalse(os.path.exists(same))

    def test_nothing_is_written_unless_asked(self):
        before = sorted(p for p in Path(self.tmp).rglob("*"))
        self.check(GOOD)
        after = sorted(p for p in Path(self.tmp).rglob("*") if "answers" not in p.parts)
        self.assertEqual(before, after)


class CannotDecide(Base):
    def test_an_id_list_without_id_and_path_columns(self):
        self.write("ids.tsv", "name\twhere\nD01\tdocs/a.md\n")
        code, out = self.check(GOOD)
        self.assertEqual(code, 2, out)
        self.assertIn("cannot decide", out)

    def test_an_id_list_line_that_is_cut_off_is_not_passed_over(self):
        for text in ("id\tpath\nD01\ta.md\nD02", "id\tpath\nD02    b.md\nD01\ta.md\n", "id\tpath\n\tb.md\n"):
            self.write("ids.tsv", text)
            code, out = self.check(GOOD)
            self.assertEqual(code, 2, out)
            self.assertIn("no id or no path", out)

    def test_an_id_listed_twice(self):
        self.write("ids.tsv", IDS + "D01\tdocs/b.md\t3\n")
        code, out = self.check(GOOD)
        self.assertEqual(code, 2, out)
        self.assertIn("D01 twice", out)

    def test_a_quote_whose_document_looks_like_a_secret_is_not_opened(self):
        for rel in ("docs/credentials.md", ".ssh/notes.md", "docs/.env"):
            self.write(rel, "The gate opens at nine.\n")
            self.write("ids.tsv", "id\tpath\nD01\t%s\n" % rel)
            code, out = self.check('DOC | D01 | keep | x\nFIND | D01 | "The gate opens at nine." | y\n')
            self.assertEqual(code, 2, out)
            self.assertIn("looks like a secret; not opened", out)

    def test_a_harmless_name_that_links_to_a_secret_is_not_opened(self):
        self.write("docs/.env", "The gate opens at nine.\n")
        try:
            os.symlink(os.path.join(self.tmp, "docs", ".env"), os.path.join(self.tmp, "docs", "plain.md"))
        except (OSError, NotImplementedError):
            self.skipTest("no right to make a link here")
        self.write("ids.tsv", "id\tpath\nD01\tdocs/plain.md\n")
        code, out = self.check("FIND | D01 | The gate opens at nine.\n", rules=("--quote", "FIND:3"))
        self.assertEqual(code, 2, out)
        self.assertIn("looks like a secret; not opened", out)
        answer = self.write("items.md", "ITEM | docs/plain.md:1 | The gate opens at nine.\n")
        self.assertIn("secret 1", run(answer, "--items", "--root", self.tmp)[1])

    def test_a_pipe_is_refused_and_not_waited_on(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("no pipes in folders here")
        os.mkfifo(os.path.join(self.tmp, "pipe.md"))
        self.write("ids.tsv", "id\tpath\nD01\tpipe.md\n")
        rows = self.write("rows.md", "FIND | D01 | The gate\n")
        items = self.write("items.md", "ITEM | pipe.md:1 | The gate\n")
        for argv, code, said in (((rows, "--ids", self.ids, "--quote", "FIND:3"), 2, "not a regular file"),
                                 ((items, "--items", "--root", self.tmp), 1, "no file 1")):
            done = subprocess.run([sys.executable, "-I", "-B", str(SCRIPTS / "rows_check.py"), *argv],
                                  capture_output=True, text=True, encoding="utf-8", timeout=10)
            self.assertEqual(done.returncode, code, done.stdout + done.stderr)
            self.assertIn(said, done.stdout)

    def test_only_a_line_end_ends_a_line_of_the_id_list(self):
        self.write("docs/a\u2028b.md", "The gate\n")
        self.write("ids.tsv", "id\tpath\r\nD01\tdocs/a\u2028b.md\r\n")
        code, out = self.check("FIND | D01 | The gate\n", rules=("--quote", "FIND:3"))
        self.assertEqual(code, 0, out)

    def test_a_document_that_is_gone(self):
        os.remove(os.path.join(self.tmp, "docs", "b.md"))
        code, out = self.check(GOOD)
        self.assertEqual(code, 2, out)
        self.assertIn("cannot decide", out)

    def test_an_answer_that_is_not_there(self):
        code, out = run(os.path.join(self.tmp, "nope.answer.md"), "--ids", self.ids, "--once", "DOC")
        self.assertEqual(code, 2, out)

    def test_a_folder_with_no_answers(self):
        code, out = run(os.path.join(self.tmp, "docs"), "--ids", self.ids, "--once", "DOC")
        self.assertEqual(code, 2, out)
        self.assertIn("no *.answer.md", out)

    def test_answers_with_no_row_at_all_are_not_a_pass(self):
        for rules in (("--quote", "FIND:3"), ("--allow", "DOC:3=keep"), ("--once", "DOC")):
            code, out = self.check("I read the packet. Nothing stood out, so here is a summary in prose.\n", rules=rules)
            self.assertEqual(code, 2, "%s: %s" % (rules, out))
            self.assertIn("no row", out)

    def test_a_rule_that_cannot_be_read_or_is_missing(self):
        code, out = self.check(GOOD, rules=("--quote", "FIND"))
        self.assertEqual(code, 2, out)
        self.assertIn("TAG:CELL", out)
        code, out = self.check(GOOD, rules=())
        self.assertEqual(code, 2, out)
        self.assertIn("at least one rule", out)

    def test_options_of_the_other_mode_are_refused(self):
        answer = self.write("p1.answer.md", GOOD)
        for argv in ((answer, "--once", "DOC"), (answer, "--items", "--ids", self.ids), (answer, "--items", "--near"),
                     (answer, "--ids", self.ids, "--once", "DOC", "--root", self.tmp)):
            code, out = run(*argv)
            self.assertEqual(code, 2, argv)
            self.assertRegex(out, "go(es)? only with|give --ids")


class Digests(Base):
    """The columns are the ones a packet builder writes: id, path, bytes, sha256, packet, shown."""

    def setUp(self):
        super().setUp()
        self.version(10)
        digest = hashlib.sha256(b"Version 10\r\n").hexdigest()
        self.write("ids.tsv", "id\tpath\tbytes\tsha256\tpacket\tshown\n"
                              "D02\tdocs/b.md\t12\t%s\tdocs--p1.md\twhole\n" % digest)

    def version(self, n):
        self.write("docs/b.md", b"Version %d\r\n" % n)

    def test_quotes_must_match_the_packet_version_even_on_retry(self):
        rules, retry = ("--quote", "FIND:3"), os.path.join(self.tmp, "retry.tsv")
        self.assertEqual(self.check("FIND | D02 | Version 10\n", rules=rules)[0], 0)
        self.assertEqual(self.check("FIND | D02 | Version 11\n", "--retry", retry, rules=rules)[0], 1)
        self.version(11)
        answer = self.write("answer.md", "FIND | D02 | Version 11\n")
        for index in (self.ids, retry):
            good = index + ".good.tsv"
            code, message = run(answer, "--ids", index, *rules, "--out", good)
            self.assertEqual(code, 2, message)
            self.assertIn("D02", message)
            self.assertIn("Rebuild the packet", message)
            self.assertFalse(os.path.exists(good))

    def test_a_blank_digest_is_refused(self):
        self.write("ids.tsv", "id\tpath\tsha256\nD02\tdocs/b.md\t\n")
        self.assertEqual(self.check("FIND | D02 | Version 10\n", rules=("--quote", "FIND:3"))[0], 2)


class TimeMarks(Base):
    def test_claims_that_carry_a_time_mark_hold(self):
        code, out = self.check("SAID | D01 | 09:00 | a\nSAID | D01 | at 1:02:45 | b\nSAID | D02 | 2026-12-11 | c\n",
                               rules=("--timed", "SAID:3"))
        self.assertEqual(code, 0, out)
        self.assertIn("time marks 3: missing 0 | problems 0", out)

    def test_a_claim_with_no_time_mark_is_a_problem(self):
        code, out = self.check("SAID | D01 | 09:00 | a\nSAID | D02 | the morning, page 12 | b\nSAID | D02\n",
                               rules=("--timed", "SAID:3"))
        self.assertEqual(code, 1, out)
        self.assertIn("p1.answer.md:2: SAID D02: NO TIME MARK in cell 3", out)
        self.assertIn("p1.answer.md:3: SAID D02: no cell 3", out)
        self.assertIn("time marks 1: missing 2", out)


class Retry(Base):
    def test_retry_lists_only_the_ids_that_failed(self):
        retry = self.write("retry/keep.txt", "").replace("keep.txt", "ids.tsv")
        code, out = self.check("DOC | D01 | keep | a note\nDOC | D02 | nonsense | a note\n", "--retry", retry,
                               rules=("--once", "DOC", "--allow", "DOC:3=keep,park"))
        self.assertEqual(code, 1, out)
        ids = rows_check.read_ids(retry)
        self.assertEqual(list(ids), ["D02"])
        self.assertTrue(os.path.isfile(ids["D02"][0]), ids)

    def test_retry_lists_an_id_with_no_row(self):
        retry = os.path.join(self.tmp, "retry.tsv")
        self.check("DOC | D02 | keep | a note\n", "--retry", retry, rules=("--once", "DOC"))
        self.assertEqual(list(rows_check.read_ids(retry)), ["D01"])


NOTES = "".join("filler line %d\n" % n for n in range(1, 10)) + "The **red** gate \u201copens\u201d at `nine`.\n" + \
        "".join("filler line %d\n" % n for n in range(11, 21))


class Items(Base):
    def setUp(self):
        super().setUp()
        self.write("notes.md", NOTES)

    def items(self, answer, *more):
        self.write("out/p1.answer.md", answer)
        return run(os.path.join(self.tmp, "out"), "--items", "--root", self.tmp, *more)

    def test_a_quote_on_its_line_or_within_two_lines_is_confirmed(self):
        for line, code in ((7, 1), (8, 0), (10, 0), (12, 0), (13, 1)):
            got, out = self.items('ITEM | notes.md:%04d | The red gate "opens" at nine. | open | none | a gate\n' % line)
            self.assertEqual(got, code, out)
            self.assertIn("confirmed %d, rejected %d" % (1 - code, code), out)

    def test_each_reason_is_counted_and_named_with_file_and_line(self):
        self.write("docs/credentials.md", "The gate opens at nine.\n")
        code, out = self.items("Some prose.\n"
                               "ITEM | notes.md:10 | The red gate | open | none | holds | with a bar\n"
                               "ITEM | notes.md:10 | The blue gate | open | none | x\n"
                               "ITEM | notes.md | The red gate | open | none | x\n"
                               "ITEM | notes.md:0 | filler line 1 | open | none | x\n"
                               "ITEM | gone.md:1 | The red gate | open | none | x\n"
                               "ITEM | notes.md:10\n"
                               "ITEM|notes.md:10|The red gate\n"
                               "ITEM | ../notes.md:10 | The red gate | open | none | x\n"
                               "ITEM | docs/credentials.md:1 | The gate opens at nine. | open | none | x\n"
                               "ITEM | notes.md:10 | -- | open | none | x\n")
        self.assertEqual(code, 1, out)
        self.assertIn("confirmed 1, rejected 9", out)
        self.assertIn("rejected by reason: fields 2, loc 2, no file 1, outside root 1, quote 2, secret 1", out)
        self.assertIn("confirmed by state: open 1", out)
        self.assertIn("PROBLEM: p1.answer.md:3: quote: ITEM | notes.md:10 | The blue gate", out)

    def test_a_cut_word_or_a_cut_number_is_rejected(self):
        self.write("rate.md", "The rate was 0.5% of users.\n")
        for said in ("rate w", "5% of users"):
            self.assertEqual(self.items("ITEM | rate.md:1 | %s | a | b | c\n" % said)[0], 1, said)

    def test_marks_inside_a_word_are_ignored(self):
        self.write("rate.md", "**N**ote the snake_case name.\n")
        self.assertEqual(self.items("ITEM | rate.md:1 | Note the snake_case name | a | b | c\n")[0], 0)

    def test_a_line_range_after_the_path_an_absolute_path_and_a_bullet_are_read(self):
        full = os.path.join(self.tmp, "notes.md")
        code, out = self.items("- ITEM | notes.md (lines 1-20 of 20):10 | The red gate | open | none | x\n"
                               "ITEM | %s:10 | The red gate\n" % full)
        self.assertEqual(code, 0, out)
        good, _ = rows_check.check_items([self.write("t.md", "| ITEM | notes.md:10 | `The red gate` | open | none | x |\n")],
                                         self.tmp)
        self.assertEqual((good[0]["state"], good[0]["summary"]), ("open", "x"))

    def test_a_form_feed_does_not_shift_the_line_count(self):
        self.write("ff.md", "one\n" + "\f\n" * 6 + "the eighth line\n")
        self.assertEqual(self.items("ITEM | ff.md:8 | the eighth line\n")[0], 0)

    def test_the_two_tables_are_written_only_when_asked_and_never_over_a_file(self):
        good, bad = os.path.join(self.tmp, "items.tsv"), os.path.join(self.tmp, "rejects.tsv")
        answer = ("ITEM | notes.md:10 | The red gate | open | none | copied api_key = %s\n"
                  "ITEM | notes.md:10 | password = %s | open | none | x\n" % (SECRET, SECRET))
        self.items(answer)
        self.assertFalse(os.path.exists(good) or os.path.exists(bad))
        code, out = self.items(answer, "--out", good, "--rejects", bad)
        self.assertEqual(code, 1, out)
        with open(good, encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(list(rows[0]), ["path", "line", "state", "output", "summary", "quote", "src"])
        self.assertEqual((len(rows), rows[0]["path"], rows[0]["line"], rows[0]["src"]),
                         (1, "notes.md", "10", "p1.answer.md"))
        with open(bad, encoding="utf-8", newline="") as fh:
            rejects = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual([(r["why"], r["src"]) for r in rejects], [("quote", "p1.answer.md")])
        self.assertNotIn(SECRET, out + self.read(good) + self.read(bad))
        self.assertEqual(self.items(answer, "--out", good)[0], 2)

    def test_answers_with_no_item_line_are_not_a_pass(self):
        code, out = self.items("Nothing to report.\n")
        self.assertEqual(code, 2, out)
        self.assertIn("no ITEM line", out)

    def test_a_root_that_is_not_a_folder(self):
        answer = self.write("p1.answer.md", "ITEM | notes.md:10 | The red gate\n")
        self.assertEqual(run(answer, "--items", "--root", os.path.join(self.tmp, "nope"))[0], 2)

    def test_a_decorated_item_is_checked_and_not_passed_over_as_prose(self):
        code, out = self.items("ITEM | notes.md:10 | The red gate\n**ITEM** | notes.md:10 | made up\n"
                               "1. ITEM | notes.md:10 | made up\n> ITEM | notes.md:10 | made up\n")
        self.assertEqual(code, 1, out)
        self.assertIn("confirmed 1, rejected 3", out)
        self.assertIn("rejected by reason: quote 3", out)

    def test_a_root_given_through_a_link_holds_the_paths_behind_it(self):
        with tempfile.TemporaryDirectory() as other:
            link = os.path.join(other, "root")
            try:
                os.symlink(self.tmp, link)
            except (OSError, NotImplementedError):
                self.skipTest("no right to make a link here")
            answer = self.write("a.md", "ITEM | %s:10 | The red gate\n" % os.path.realpath(os.path.join(self.tmp, "notes.md")))
            code, out = run(answer, "--items", "--root", link)
        self.assertEqual(code, 0, out)

    def test_a_link_out_of_the_root_is_not_followed(self):
        with tempfile.TemporaryDirectory() as other:
            Path(other, "x.md").write_text("The red gate\n", encoding="utf-8")
            try:
                os.symlink(os.path.join(other, "x.md"), os.path.join(self.tmp, "link.md"))
            except (OSError, NotImplementedError):
                self.skipTest("no right to make a link here")
            code, out = self.items("ITEM | link.md:1 | The red gate\n")
        self.assertEqual(code, 1, out)
        self.assertIn("outside root 1", out)


@pytest.mark.parametrize("option", ["--help", "-h"])
def test_help_runs_isolated(option):
    done = subprocess.run([sys.executable, "-I", "-B", str(SCRIPTS / "rows_check.py"), option],
                          capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert done.returncode == 0
    assert re.search(r"--items", done.stdout)


if __name__ == "__main__":
    unittest.main()
