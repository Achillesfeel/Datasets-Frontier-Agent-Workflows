"""Tests for check_pages.py: made-up pages, folders and sources in a temp folder. Offline."""
import io
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import check_pages
import count

FILES = ("tools/common.py", "docs/adr/0001-one.md", "tests/deep/test_x.py", "READ ME/notes.md")


def run(*argv):
    """(exit code, everything printed)"""
    out = io.StringIO()
    with redirect_stdout(out), redirect_stderr(out):
        code = check_pages.main(list(argv))
    return code, out.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = os.path.join(tmp.name, "repo")
        for rel in FILES:
            path = os.path.join(self.repo, *rel.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("x\n")
        self.page = os.path.join(self.repo, "PAGE.md")

    def write(self, text, page=None):
        with open(page or self.page, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)

    def check(self, text, *more):
        self.write(text)
        return run(self.page, *more)


class Found(Base):
    def test_every_named_path_that_exists_is_found(self):
        code, out = self.check("Rules are in `tools/common.py`.\nThe records are in `docs/adr`, see `docs/adr/0001-one.md`.\n")
        self.assertEqual(code, 0, out)
        self.assertIn("named 3 | found 3 | found deeper or by name 0 | not found 0", out)
        self.assertTrue(out.strip().endswith("not found in all: 0"), out)

    def test_a_missing_path_is_named_with_its_line(self):
        code, out = self.check("Intro.\n\nRun `python check.py` and read `tools/common.py`.\n")
        self.assertEqual(code, 1, out)
        self.assertIn("named 2 | found 1 | found deeper or by name 0 | not found 1", out)
        self.assertIn("NOT FOUND: check.py (line 3)", out)
        self.assertTrue(out.strip().endswith("not found in all: 1"), out)

    def test_a_path_found_deeper_or_by_its_file_name_is_a_note_not_a_failure(self):
        code, out = self.check("`adr/0001-one.md` and `test_x.py`\n")
        self.assertEqual(code, 0, out)
        self.assertIn("found 0 | found deeper or by name 2 | not found 0", out)
        self.assertIn("note: adr/0001-one.md (line 1) is deeper: docs/adr/0001-one.md", out)
        self.assertIn("note: test_x.py (line 1) is at: tests/deep/test_x.py", out)

    def test_a_path_is_counted_once_however_often_the_page_names_it(self):
        code, out = self.check("`tools/common.py`\n`tools/common.py`\n`tools\\common.py`\n")
        self.assertIn("named 1 | found 1", out)

    def test_a_full_path_is_tested_on_this_disk_spaces_and_all(self):
        there = os.path.join(self.repo, "READ ME", "notes.md")
        code, out = self.check("`%s` and `%s`\n" % (there, os.path.join(self.repo, "READ ME", "gone.md")))
        self.assertEqual(code, 1, out)
        self.assertIn("named 2 | found 1", out)
        self.assertIn("NOT FOUND: %s (line 1)" % os.path.join(self.repo, "READ ME", "gone.md"), out)

    def test_a_secret_looking_full_path_with_a_space_is_one_name_and_is_not_opened(self):
        page = "`C:\\Work\\secrets\\Sample Folder\\library.md`\n"
        self.assertEqual(check_pages.named(page), [("C:\\Work\\secrets\\Sample Folder\\library.md", 1)])

    def test_a_command_line_that_starts_with_a_full_path_is_read_word_by_word(self):
        there, gone = os.path.join(self.repo, "tools", "common.py"), os.path.join(self.repo, "gone.md")
        code, out = self.check("`%s --check %s`\n" % (there, gone))
        self.assertEqual(code, 1, out)
        self.assertIn("named 2 | found 1 | found deeper or by name 0 | not found 1", out)
        self.assertIn("NOT FOUND: %s (line 1)" % gone, out)

    def test_words_and_commands_in_code_marks_are_not_paths(self):
        code, out = self.check("`python -m tools find <words>` `--fix` `CHECK PASS` `https://example.com/a/b.md` `3/4`\n")
        self.assertEqual(code, 0, out)
        self.assertIn("named 0 |", out)

    def test_a_count_a_choice_and_an_address_with_a_slash_are_not_paths(self):
        code, out = self.check("`CHECK PASS n/n` `p/n` `take\\|diff\\|compare` `scheme://user:PASSWORD@host/x.md`\n")
        self.assertEqual(code, 0, out)
        self.assertIn("named 0 |", out)

    def test_a_home_path_is_a_full_path(self):
        code, out = self.check("`~/no-such-folder-zq7/notes.md`\n", "--root", self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("NOT FOUND: ~/no-such-folder-zq7/notes.md (line 1)", out)
        with unittest.mock.patch.dict(os.environ, {"HOME": self.repo, "USERPROFILE": self.repo}):
            code, out = self.check("`~/tools/common.py`\n", "--root", os.path.join(self.repo, "docs"))
        self.assertEqual(code, 0, out)
        self.assertIn("named 1 | found 1 | found deeper or by name 0", out)

    def test_a_fenced_block_is_not_read(self):
        code, out = self.check("```\npython `gone/away.py`\n```\n`tools/common.py`\n")
        self.assertEqual(code, 0, out)
        self.assertIn("named 1 | found 1", out)


class NotTested(Base):
    def test_a_secret_looking_name_is_counted_and_not_tested(self):
        code, out = self.check("`tools/common.py` `config/credentials.json` `.env`\n")
        self.assertEqual(code, 0, out)
        self.assertIn("named 3 | found 1", out)
        self.assertIn("secret-looking, not tested 2", out)

    def test_a_secret_looking_name_is_not_looked_up_in_a_file_list_either(self):
        listing = os.path.join(os.path.dirname(self.repo), "tree.txt")
        self.write("config/credentials.json\nsrc/app.py\n", listing)
        code, out = self.check("`config/credentials.json` `src/app.py`\n", "--list", listing)
        self.assertEqual(code, 0, out)
        self.assertIn("named 2 | found 1 | found deeper or by name 0 | not found 0 | secret-looking, not tested 1", out)

    def test_a_pattern_is_counted_and_not_tested(self):
        code, out = self.check("`tools/*.py` `<name>\\PLAN.md` `docs/adr/NNNN-<slug>.md`\n")
        self.assertEqual(code, 0, out)
        self.assertIn("patterns, not tested 3", out)

    def test_skip_takes_a_name_out_by_a_pattern_of_your_own(self):
        text = "`example-org/example-repo` `true/false` `tools/common.py`\n"
        self.assertEqual(self.check(text)[0], 1)
        code, out = self.check(text, "--skip", "^example-org/", "--skip", "^true/false$")
        self.assertEqual(code, 0, out)
        self.assertIn("named 3 | found 1", out)
        self.assertIn("skipped by --skip 2", out)


class Places(Base):
    def test_a_file_list_stands_in_for_a_repo_that_is_not_on_this_disk(self):
        listing = os.path.join(os.path.dirname(self.repo), "tree.txt")
        self.write("src/app.py\nsrc/pages/Home.tsx\nREADME.md\n", listing)
        page = os.path.join(os.path.dirname(self.repo), "SKILL.md")
        self.write("`src/app.py` `src/pages` `Home.tsx` `src/gone.py`\n", page)
        code, out = run(page, "--list", listing)
        self.assertEqual(code, 1, out)
        self.assertIn("named 4 | found 2 | found deeper or by name 1 | not found 1", out)
        self.assertIn("NOT FOUND: src/gone.py (line 1)", out)

    def test_root_names_the_folder_a_page_is_about(self):
        page = os.path.join(os.path.dirname(self.repo), "plans", "plan.md")
        os.makedirs(os.path.dirname(page))
        self.write("`tools/common.py`\n", page)
        self.assertEqual(run(page)[0], 1, "beside the page there is no tools folder")
        self.assertEqual(run(page, "--root", self.repo)[0], 0)

    def test_a_path_that_climbs_out_of_the_root_is_not_found_there(self):
        self.write("outside the repo\n", os.path.join(os.path.dirname(self.repo), "outside.md"))
        code, out = self.check("`../outside.md` `docs/../../outside.md`\n")
        self.assertEqual(code, 1, out)
        self.assertIn("named 2 | found 0 | found deeper or by name 0 | not found 2", out)

    def test_each_page_gets_its_own_line_and_the_total_covers_all(self):
        other = os.path.join(self.repo, "OTHER.md")
        self.write("`gone/one.md`\n", other)
        self.write("`gone/two.md` `tools/common.py`\n")
        code, out = run(self.page, other)
        self.assertEqual(code, 1, out)
        self.assertEqual(sum(1 for line in out.splitlines() if "| found " in line), 2)
        self.assertTrue(out.strip().endswith("not found in all: 2"), out)


class CannotDecide(Base):
    def test_a_page_that_is_not_there(self):
        code, out = run(os.path.join(self.repo, "NOPE.md"))
        self.assertEqual(code, 2, out)
        self.assertIn("cannot decide", out)

    def test_a_secret_looking_page_is_not_opened(self):
        page = os.path.join(self.repo, "credentials-plan.md")
        self.write("`gone/one.md`\n", page)
        code, out = run(page)
        self.assertEqual(code, 2, out)
        self.assertNotIn("gone/one.md", out)

    def test_a_root_that_is_not_a_folder(self):
        self.write("`tools/common.py`\n")
        code, out = run(self.page, "--root", os.path.join(self.repo, "nowhere"))
        self.assertEqual(code, 2, out)
        self.assertIn("cannot decide", out)


class Lists(Base):
    def listed(self, data, text):
        listing = os.path.join(os.path.dirname(self.repo), "tree.txt")
        Path(listing).write_bytes(data)
        return self.check(text, "--list", listing)

    def test_a_name_git_printed_in_quotes_is_read_back(self):
        code, out = self.listed(b'"docs/caf\\303\\251.md"\nsrc/app.py\n', "`docs/caf\u00e9.md` `src/app.py`\n")
        self.assertEqual(code, 0, out)
        self.assertIn("found 2", out)

    def test_a_byte_order_mark_and_windows_line_ends_do_not_hide_a_name(self):
        code, out = self.listed(b"\xef\xbb\xbfsrc/app.py\r\nREADME.md\r\n", "`src/app.py` `README.md`\n")
        self.assertEqual(code, 0, out)
        self.assertIn("found 2", out)

    def test_a_utf_16_list_cannot_decide(self):
        code, out = self.listed("src/app.py\n".encode("utf-16"), "`src/app.py`\n")
        self.assertEqual(code, 2, out)
        self.assertIn("UTF-16", out)


class Lines(Base):
    def test_a_line_number_after_a_name_is_not_part_of_it(self):
        code, out = self.check("`tools/common.py:80` `tools/common.py:80:5` `tools/common.py:80-90` `PAGE.md:3` `gone.py:3`\n")
        self.assertEqual(code, 1, out)
        self.assertIn("named 5 | found 4 | found deeper or by name 0 | not found 1", out)
        self.assertIn("NOT FOUND: gone.py:3 (line 1)", out)

    def test_only_the_mark_that_opened_a_block_closes_it(self):
        code, out = self.check("```\n~~~\n`gone.py`\n```\n`tools/common.py`\n")
        self.assertEqual(code, 0, out)
        self.assertIn("named 1 | found 1", out)

    def test_a_form_feed_does_not_shift_the_line_number(self):
        self.assertEqual(check_pages.named("a\fb\u2028c\r\n`gone.py`\r\n"), [("gone.py", 2)])


class NotPrintedOrAsked(Base):
    def test_a_path_on_another_computer_is_never_asked_for(self):
        asked = []
        real = os.path.exists
        with unittest.mock.patch.object(os.path, "exists", lambda p: asked.append(str(p)) or real(p)):
            code, out = self.check("`\\\\server\\share\\a.md` `//server/share/b c.md` `\\\\?\\UNC\\server\\c.md`\n", "--check", "both")
        self.assertEqual(code, 0, out)
        self.assertIn("on another computer, not tested 3", out)
        self.assertFalse([p for p in asked if "server" in p], asked)

    def test_a_key_shape_in_a_name_is_not_printed(self):
        key = "ghp_" + "a1B2" * 8
        code, out = self.check("`gone/%s.md`\n" % key)
        self.assertEqual(code, 1, out)
        self.assertNotIn(key, out)
        self.assertIn("gone/[hidden].md (line 1)", out)

    def test_a_link_into_a_secret_folder_is_not_tested(self):
        hidden = os.path.join(os.path.dirname(self.repo), "secrets")
        os.makedirs(hidden)
        self.write("x\n", os.path.join(hidden, "a.md"))
        try:
            os.symlink(hidden, os.path.join(self.repo, "plain"), target_is_directory=True)
        except OSError:
            self.skipTest("links cannot be made here")
        code, out = self.check("`plain/a.md`\n")
        self.assertEqual(code, 0, out)
        self.assertIn("secret-looking, not tested 1", out)

    def test_a_full_path_through_a_link_into_a_secret_folder_is_not_tested(self):
        hidden, plain = (os.path.join(os.path.dirname(self.repo), x) for x in ("secrets", "plain"))
        os.makedirs(hidden)
        try:
            os.symlink(hidden, plain, target_is_directory=True)
        except OSError:
            self.skipTest("links cannot be made here")
        code, out = self.check("`%s`\n" % os.path.join(plain, "a.md"))
        self.assertEqual(code, 0, out)
        self.assertIn("secret-looking, not tested 1", out)

    def test_a_file_inside_a_secret_or_cache_folder_is_not_offered_as_a_note(self):
        for folder in ("secrets", "node_modules"):
            os.makedirs(os.path.join(self.repo, folder))
            self.write("x\n", os.path.join(self.repo, folder, "inner.md"))
        code, out = self.check("`inner.md`\n")
        self.assertEqual(code, 1, out)
        self.assertNotIn("secrets/", out)


class Index(Base):
    def setUp(self):
        super().setUp()
        self.index = os.path.join(os.path.dirname(self.repo), "index")
        with redirect_stdout(io.StringIO()), unittest.mock.patch.object(sys, "argv", ["count.py", "build", self.repo, self.index]):
            count.main()

    def test_an_index_gives_the_same_answer_and_the_folder_is_not_walked(self):
        text = "`tools/common.py` `adr/0001-one.md` `gone.md`\n"
        walked = self.check(text, "--root", self.repo)
        with unittest.mock.patch.object(count, "walk", side_effect=AssertionError("walked")):
            indexed = self.check(text, "--index", self.repo, self.index)
        self.assertEqual(walked, indexed)
        self.assertIn("found 1 | found deeper or by name 1 | not found 1", indexed[1])

    def test_a_file_that_has_gone_since_the_index_is_not_a_note(self):
        os.remove(os.path.join(self.repo, "docs", "adr", "0001-one.md"))
        code, out = self.check("`0001-one.md`\n", "--index", self.repo, self.index)
        self.assertEqual(code, 1, out)

    def test_a_key_shape_in_an_index_name_is_not_printed(self):
        key = "ghp_" + "a1B2" * 8
        index = os.path.join(os.path.dirname(self.repo), key)
        os.rename(self.index, index)
        os.remove(os.path.join(index, "files.tsv"))
        code, out = self.check("x\n", "--index", self.repo, index)
        self.assertEqual(code, 2, out)
        self.assertNotIn(key, out)

    def test_an_index_of_another_folder_or_none_cannot_decide(self):
        other = os.path.join(self.repo, "docs")
        for root, index in ((other, self.index), (self.repo, os.path.join(self.repo, "nowhere"))):
            code, out = self.check("`tools/common.py`\n", "--index", root, index)
            self.assertEqual(code, 2, out)
            self.assertIn("the index cannot be used", out)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "nowhere")))


NOTES = """# Notes

We ship on Friday unless the tests fail.
The budget is 12,500 dollars, and
nobody may raise it without asking.
He said "keep it small" twice.
It\u2019s the owner\u2019s call.
"""


class Quotes(Base):
    def setUp(self):
        super().setUp()
        self.notes = os.path.join(self.repo, "notes.md")
        self.write(NOTES, self.notes)

    def quotes(self, text, *more):
        return self.check(text, "--source", "N=" + self.notes, "--check", "quotes", *more)

    def ok(self, text, *more):
        code, out = self.quotes(text, *more)
        self.assertEqual(code, 0, out)
        self.assertIn("| not found 0 | no source named 0", out)
        self.assertNotIn("quotes 0 ", out)
        return out

    def bad(self, text, *more):
        code, out = self.quotes(text, *more)
        self.assertEqual(code, 1, out)
        return out

    def test_a_quote_is_found_at_its_cited_line_and_the_trace_says_where(self):
        out = self.ok('Intro.\n\nThe plan: "ship on Friday" (N:3).\n', "--trace")
        self.assertIn("found: the quote on line 3 is at N:3", out)
        self.assertTrue(out.strip().endswith("quotes that failed in all: 0"), out)

    def test_a_misquote_is_named_by_line_and_neither_text_is_printed(self):
        out = self.bad('Intro.\n\nThe plan: "ship on Monday" (N:3).\n', "--trace")
        self.assertIn("NOT FOUND: the quote on line 3 (14 characters): not in N:3", out)
        for word in ("Monday", "Friday", "ship"):
            self.assertNotIn(word, out)

    def test_the_right_words_at_the_wrong_line_fail_and_say_where_they_are(self):
        text = '"ship on Friday" (N:6)\n'
        self.assertIn("N:6 has it at line 3 instead", self.bad(text))
        self.ok(text, "--near", "3")

    def test_ids_at_the_end_of_a_line_stand_for_every_quote_on_it(self):
        self.ok('- Both "ship on Friday" and "nobody may raise it" are his. [X1, N]\n')
        self.bad('- Both "ship on Friday" and "anybody may raise it" are his. [N]\n')

    def test_a_citation_straight_after_a_quote_is_its_only_source(self):
        other = os.path.join(self.repo, "other.md")
        self.write("We wait for spring.\n", other)
        text = '"wait for spring" (N) and "ship on Friday" (O)\n'
        self.assertIn("quotes 2 | found 0 | not found 2", self.bad(text, "--source", "O=" + other))
        self.ok(text.replace("(N)", "(X)").replace("(O)", "(N)").replace("(X)", "(O)"), "--source", "O=" + other)

    def test_wraps_curly_marks_and_apostrophes_do_not_matter_and_case_does(self):
        self.ok("\u201c12,500 dollars, and nobody may\nraise it\u201d (N:4-5)\n")
        self.ok('"It\'s the owner\'s call" [N]\n')
        self.ok("He wrote 'It\u2019s the owner\u2019s call' [N]\n")
        self.bad('"we ship on friday" [N]\n')
        self.ok('"we ship on friday" [N]\n', "--ignore-case")

    def test_part_of_a_word_or_a_number_is_not_a_match(self):
        self.bad('"hip on Friday" [N]\n')
        self.bad('"budget is 12" [N]\n')
        self.bad('"500 dollars" [N]\n')

    def test_a_quote_with_dots_is_checked_piece_by_piece(self):
        self.ok('"We ship on Friday ... unless the tests fail" (N:3)\n')
        self.ok('"The budget is [...] without asking" (N:4-5)\n')
        self.bad('"We ship on Friday \u2026 whatever the tests say" [N]\n')

    def test_escaped_words_in_json_csv_and_block_quotes_are_found(self):
        data = os.path.join(self.repo, "log.jsonl")
        self.write('{"t": "He said \\"keep it\\nsmall\\" and that\\u2019s all"}\n"a","say ""yes now"" to it"\n'
                   "> a **bold** plan\n> goes on\n", data)
        for quote, line in (("keep it small", 1), ("that's all", 1), ("a bold plan goes on", 3)):
            self.ok('"%s" (J:%d)\n' % (quote, line), "--source", "J=" + data)
        self.ok("\u201csay \"yes now\" to it\u201d (J:2)\n", "--source", "J=" + data)

    def test_a_file_in_code_marks_or_in_brackets_is_a_source(self):
        self.ok('`notes.md` says "ship on Friday".\n')
        self.ok('"ship on Friday" (`notes.md:3`)\n')
        self.ok('"ship on Friday" (notes.md:3), see [the notes](notes.md)\n')
        self.assertIn("notes.md:4 has it at line 3 instead", self.bad('"ship on Friday" (`notes.md:4`)\n'))
        self.assertIn("no key or file was found for gone.md", self.bad('`gone.md` says "ship on Friday".\n'))

    def test_a_citation_with_a_key_that_was_not_given_fails(self):
        self.assertIn("no key or file was found for Z:3", self.bad('"ship on Friday" (Z:3)\n'))

    def test_a_quote_with_no_source_is_counted_and_fails_only_when_asked(self):
        text = 'Set "debug mode" on, as he said [sic] (see below).\n\n"ship on Friday" [N]\n'
        code, out = self.quotes(text)
        self.assertEqual(code, 0, out)
        self.assertIn("quotes 2 | found 1 | not found 0 | no source named 1", out)
        self.assertIn("NO SOURCE: the quote on line 1 (10 characters)", self.bad(text, "--every-quote"))

    def test_quotes_from_is_searched_for_a_quote_that_names_no_source(self):
        code, out = self.check('"ship on Friday"\n\n"ship on Monday"\n', "--quotes-from", self.notes)
        self.assertEqual(code, 1, out)
        self.assertIn("found 1 | not found 1", out)
        self.assertIn("quote on line 3", out)
        self.assertIn("paths not found in all: 0", out)

    def test_code_short_words_and_fenced_blocks_are_not_quotes(self):
        code, out = self.quotes('`say "ship on Monday"` [N] the users\' and dogs\' "no" [N]\n```\n"ship on Monday" [N]\n```\n')
        self.assertEqual(code, 0, out)
        self.assertIn("quotes 1 | found 0 | not found 0", out)
        self.assertIn("shorter than 4 characters, not tested 1", out)

    def test_a_wrapped_quote_is_reported_at_the_line_it_starts_on(self):
        self.assertIn("quote on line 4 ", self.bad('a\n\none\ntwo "ship on\nMonday" and\nmore [N]\n'))

    def test_a_source_that_may_not_be_opened(self):
        hidden = os.path.join(self.repo, "credentials.md")
        self.write("ship on Friday\n", hidden)
        code, out = self.check('`credentials.md` says "ship on Friday"\n', "--check", "quotes")
        self.assertEqual(code, 0, out)
        self.assertIn("source not opened, not tested 1", out)
        code, out = self.check("x\n", "--source", "K=" + hidden)
        self.assertEqual(code, 2, out)
        self.assertIn("cannot decide", out)

    def test_words_missing_from_an_open_source_fail_even_beside_one_that_is_not_opened(self):
        out = self.bad('`.env` and "ship on Monday" are in the notes [N]\n')
        self.assertIn("not in N; .env was not opened", out)

    def test_a_link_target_starts_at_the_page_not_at_the_root(self):
        page = os.path.join(self.repo, "docs", "plan.md")
        self.write('As [the notes](../notes.md#plan) say, "ship on Friday".\n', page)
        code, out = run(page, "--check", "quotes", "--trace", "--root", self.repo)
        self.assertEqual(code, 0, out)
        self.assertIn("found: the quote on line 1 is at ../notes.md:3", out)
        self.write('As [the notes](../notes.md) say, "ship on Monday" in [this](https://example.com/x.md).\n', page)
        self.assertEqual(run(page, "--check", "quotes", "--root", self.repo)[0], 1)

    def test_a_code_mark_inside_a_quote_is_quoted_and_is_not_its_source(self):
        code, out = self.quotes('He said "read `notes.md` first".\n')
        self.assertEqual(code, 0, out)
        self.assertIn("no source named 1", out)

    def test_a_source_only_in_a_file_list_is_not_tested(self):
        listing = os.path.join(os.path.dirname(self.repo), "tree.txt")
        self.write("src/app.md\n", listing)
        code, out = self.check('`src/app.md` says "ship on Friday"\n', "--check", "both", "--list", listing)
        self.assertEqual(code, 0, out)
        self.assertIn("source not opened, not tested 1", out)

    def test_bad_sources_cannot_decide(self):
        for given in ("N", "N=", "=x.md", "3=x.md", "N=" + os.path.join(self.repo, "gone.md")):
            code, out = self.check("x\n", "--source", given)
            self.assertEqual(code, 2, (given, out))

    def test_paths_alone_do_not_read_quotes_and_quote_options_need_quotes(self):
        self.assertNotIn("quotes", self.check('"ship on Monday" `notes.md`\n')[1])
        with self.assertRaises(SystemExit) as stop:
            self.check("x\n", "--check", "paths", "--quotes-from", self.notes)
        self.assertEqual(stop.exception.code, 2)


class Hostile(Base):
    """Odd pages that once gave a wrong answer, a crash or an endless run."""

    def quotes(self, text, *more):
        self.write(NOTES, os.path.join(self.repo, "notes.md"))
        return self.check(text, "--check", "quotes", *more)

    def test_three_marks_on_one_line_and_a_fence_in_a_list_do_not_hide_the_rest_of_the_page(self):
        for text, line in (("```gone.md``` is it.\n", 1), ("- ```sh\n  x\n  ```\n\n`gone.md`\n", 5),
                           ("1. ~~~\n   x\n   ~~~\n`gone.md`\n", 4), ("> ```\n> x\n\n`gone.md`\n", 4)):
            code, out = self.check(text)
            self.assertEqual(code, 1, (text, out))
            self.assertIn("NOT FOUND: gone.md (line %d)" % line, out)

    def test_a_longer_fence_holds_a_shorter_one_and_a_block_quote_can_hold_one(self):
        for text in ("````\n```\n`gone.md`\n```\n````\n", "> ```\n> `gone.md`\n> ```\n", "```\n```sh\n`gone.md`\n```\n"):
            code, out = self.check(text + "`tools/common.py`\n")
            self.assertEqual(code, 0, (text, out))
            self.assertIn("named 1 | found 1", out)

    def test_a_code_mark_that_wraps_does_not_hide_the_names_after_it(self):
        code, out = self.check("Run `python\ntools/gone.py` and `gone.md`.\n")
        self.assertEqual(code, 1, out)
        self.assertIn("named 2 ", out)
        self.assertIn("NOT FOUND: gone.md (line 2)", out)

    def test_brackets_in_a_name_stay_and_brackets_around_it_go(self):
        for given, name in (("pages/[id]", "pages/[id]"), ("[id].tsx", "[id].tsx"), ("(shop)/[id]", "(shop)/[id]"),
                            ("(a/b.md)", "a/b.md"), ("[a/b.md],", "a/b.md"), ("(a/b.md", "a/b.md"), ("a/b.md).", "a/b.md"),
                            ("('a/b.md')", "a/b.md"), ("a/f(1).md", "a/f(1).md"), ("((a/b.md)", "a/b.md")):
            self.assertEqual(check_pages.named("`%s`\n" % given), [(name, 1)], given)

    def test_a_line_number_of_thousands_of_digits_is_not_found_and_does_not_crash(self):
        for cite in ("(notes.md:%s)", "(N:%s)", "(N:3-%s)", "`notes.md:%s`"):
            code, out = self.quotes('"never said" ' + cite % ("9" * 5000), "--source", "N=" + self.page)
            self.assertEqual(code, 1, out[:200])
            self.assertIn("quotes that failed in all: 1", out)

    def test_a_page_is_not_the_source_of_its_own_quotes(self):
        for cite in ("`PAGE.md` says", "(PAGE.md)", "[here](PAGE.md#top)"):
            code, out = self.quotes(cite + ' "never said by anyone".\n', "--every-quote")
            self.assertEqual(code, 1, out)
            self.assertIn("no source named 1", out)

    def test_a_short_piece_of_a_quote_with_dots_is_tested_too(self):
        self.assertEqual(self.quotes('"We ship on Friday ... not" (notes.md)\n')[0], 1)
        self.assertEqual(self.quotes('"We ship ... the ..." (notes.md)\n')[0], 0)

    def test_a_link_title_is_not_a_quote_and_does_not_hide_the_link(self):
        for link in ('[n](notes.md "The big plan")', "[n](<notes.md>)", "[n](<notes.md> 'The big plan')"):
            code, out = self.quotes('In %s he said "ship on Monday".\n' % link)
            self.assertEqual(code, 1, (link, out))
            self.assertIn("quotes 1 | found 0 | not found 1", out)

    def test_a_link_target_with_a_loose_angle_bracket_does_not_crash(self):
        code, out = self.quotes('[n](a<b.md) and [n](notes.md) say "ship on Friday"\n')
        self.assertEqual(code, 0, out)
        self.assertIn("quotes 1 | found 1", out)

    def test_a_value_in_an_html_tag_is_not_a_quote(self):
        code, out = self.quotes('<img alt="A big picture" src="x.png"> `notes.md`: "ship on Friday"\n')
        self.assertEqual(code, 0, out)
        self.assertIn("quotes 1 | found 1", out)

    def test_two_different_bytes_that_are_not_utf_8_are_not_the_same_letter(self):
        Path(self.repo, "old.md").write_bytes(b"we said caf\xe8 now\n")
        for byte, want in ((b"\xe9", 1), (b"\xe8", 0)):
            Path(self.page).write_bytes(b'"said caf' + byte + b' now" (old.md)\n')
            self.assertEqual(run(self.page, "--check", "quotes")[0], want)

    def test_an_emoji_written_as_two_json_escapes_is_found(self):
        self.write('{"t": "nice \\ud83d\\ude00 day"}\n', os.path.join(self.repo, "log.json"))
        code, out = self.quotes('"nice \U0001F600 day" (log.json)\n')
        self.assertEqual(code, 0, out)

    @unittest.skipUnless(os.path.exists("/dev/zero"), "no such device here")
    def test_a_page_that_links_to_an_endless_device_cannot_decide(self):
        os.symlink("/dev/zero", self.page)
        real = open
        with unittest.mock.patch("builtins.open", lambda p, *a, **k: self.fail("opened") if str(p) == self.page else real(p, *a, **k)):
            code, out = run(self.page)
        self.assertEqual(code, 2, out)
        self.assertIn("is a device", out)

    def test_a_long_paragraph_of_quotes_is_checked_in_seconds(self):
        self.write(NOTES, os.path.join(self.repo, "notes.md"))
        cited = 'He said "ship on Friday" [N]\n' * 8000
        for text in (cited, cited.replace("[N]", "to all [N]"), "\u201cab " * 60000, "`" + "(" * 90000 + "a.md`"):
            self.write(text)
            ran = subprocess.run([sys.executable, "-B", check_pages.__file__, self.page, "--check", "both", "--skip", "[(]a", "--source",
                                  "N=" + os.path.join(self.repo, "notes.md")], capture_output=True, timeout=15,
                                 env=dict(os.environ, PYTHONPATH=os.pathsep.join(p for p in sys.path if p)))
            self.assertEqual(ran.returncode, 0, ran.stdout[:300] + ran.stderr[-300:])


class NotOpened(Base):
    """What may not be opened as a source."""

    def test_a_source_on_another_computer_is_never_asked_for(self):
        asked, real = [], os.path.exists
        with unittest.mock.patch.object(os.path, "exists", lambda p: asked.append(str(p)) or real(p)):
            code, out = self.check('`//server/share/a.md` says "ship on Friday"\n', "--check", "quotes")
        self.assertEqual(code, 0, out)
        self.assertIn("source not opened, not tested 1", out)
        self.assertFalse([p for p in asked if "server" in p], asked)

    def test_a_source_that_climbs_out_of_the_root_is_not_opened(self):
        self.write("ship on Friday\n", os.path.join(os.path.dirname(self.repo), "outside.md"))
        code, out = self.check('`../outside.md` says "ship on Friday"\n', "--check", "quotes")
        self.assertEqual(code, 1, out)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "no named pipes here")
    def test_a_pipe_or_a_cloud_file_a_page_names_is_not_opened(self):
        os.mkfifo(os.path.join(self.repo, "pipe.md"))
        self.write("ship on Friday\n", os.path.join(self.repo, "cloud.md"))
        self.write('`pipe.md` says "ship on Friday"\n\n`cloud.md` says "ship on Friday"\n')
        read = []
        real = check_pages.read_text
        with unittest.mock.patch.object(check_pages, "read_text", lambda p, what: read.append(what) or real(p, what)
                                        if what == "page" else self.fail("opened %s" % p)), \
                unittest.mock.patch.object(count, "online_only", lambda info: info.st_size > 0):
            code, out = run(self.page, "--check", "quotes")
        self.assertEqual(code, 0, out)
        self.assertIn("source not opened, not tested 2", out)

    def test_a_secret_root_and_a_key_given_twice_cannot_decide(self):
        hidden = os.path.join(self.repo, "secrets", "x")
        os.makedirs(hidden)
        self.assertEqual(self.check("x\n", "--root", hidden)[0], 2)
        given = "N=" + os.path.join(self.repo, "tools", "common.py")
        code, out = self.check("x\n", "--source", given, "--source", given)
        self.assertEqual(code, 2, out)
        self.assertIn("twice", out)


class CommandLine(Base):
    def test_help_and_a_run_as_a_script_write_nothing(self):
        self.write("`tools/common.py` `gone/caf\u00e9.md`\n")
        before = sorted(p for p in Path(self.repo).rglob("*"))
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(p for p in sys.path if p), PYTHONDONTWRITEBYTECODE="1")
        script = [sys.executable, "-B", check_pages.__file__]
        helped = subprocess.run(script + ["--help"], capture_output=True, env=env)
        self.assertEqual(helped.returncode, 0, helped.stderr)
        self.assertIn(b"--quotes-from", helped.stdout)
        ran = subprocess.run(script + [self.page], capture_output=True, env=env)
        self.assertEqual(ran.returncode, 1, ran.stderr)
        self.assertIn("gone/caf\u00e9.md (line 1)", ran.stdout.decode("utf-8"))
        self.assertEqual(before, sorted(p for p in Path(self.repo).rglob("*")))


if __name__ == "__main__":
    unittest.main()
