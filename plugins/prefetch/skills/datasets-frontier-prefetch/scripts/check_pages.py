"""Check a finished page: every file it names exists, and every phrase it quotes is in the source it names.

  check_pages.py PAGE [...] [--root FOLDER ...] [--index FOLDER INDEX ...] [--list FILE ...] [--skip REGEX ...]
  check_pages.py PAGE [...] --check both [--source KEY=FILE ...] [--quotes-from FILE ...] [--every-quote] [--trace]

Reads only, and starts nothing. A page's paths are looked up, never opened. A source is opened only to find a quote.

What counts as a named path: inside `code marks`, a word with a slash and 2 letters together, a word that ends in a
file extension, or a dot-name (.gitignore). A mark may wrap over lines. A fenced block is not read. A full path is
taken whole, spaces and all.
An address (x://), a flag, a bare number, a count (n/n) and a table cell's choice (a\\|b) are not paths.

Where each is looked for:
  - a full path (C:\\..., ~/..., and /... off Windows): on this disk;
  - any other: under each --root folder, and in each --list file (one path a line, as `git ls-files` prints them:
    a repository that is not on this disk). With neither, under the page's own folder.
A path found only deeper down, or only by its file name, is a note, not a failure. --index FOLDER INDEX is
--root FOLDER with the index `count.py build FOLDER INDEX` wrote for it: the folder is not walked.

Not tested, and counted: a secret-looking name, a path on another computer (\\\\server\\...: asking for it signs you
in there), a pattern (`tools/*.py`, `<name>/x.md`), and anything a --skip pattern matches (--skip "^true/false$").

What a quoted phrase names as its source, in its own paragraph, list item or table row:
  - a key given with --source KEY=FILE, cited as (KEY), [KEY], [KEY, OTHER], (KEY:12) or (KEY:12-14);
  - a file in code marks or alone in brackets, `notes/plan.md` or (notes/plan.md:12), or a Markdown link to a file,
    [the plan](../notes/plan.md), which starts at the page's own folder;
  - failing both, any --quotes-from file.
The page is never its own source, unless --source or --quotes-from gives it.
A citation straight after the quote is its only source. Otherwise any source its paragraph names will do, and a cited
line must be the line the words are on. Spacing, line wraps, curly marks, escaped quotes and Markdown marks do not
matter. Letter case does, unless --ignore-case. A quote with ... in it is checked piece by piece.
Neither the quote nor the source's text is printed: only line numbers.

Exit: 0 every tested path and quote was found; 1 one or more were not; 2 cannot decide (a page, root, index, list or
given source that cannot be read, or that has a secret-looking name).
"""
import argparse
from bisect import bisect_left, bisect_right
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import count as counter  # noqa: E402  (the file walk and the saved index)
import packet  # noqa: E402  (the secret-name and quote rules)

EXT = re.compile(r"\.(md|txt|py|ps1|psm1|sh|cmd|bat|js|mjs|cjs|ts|tsx|jsx|css|html|json|jsonl|tsv|csv|yml|yaml|toml|"
                 r"ini|cfg|xml|sql|zip|exe|db|htaccess|rst|ipynb|go|rs|java|kt|c|h|cc|cpp|hpp|cs|rb|php|swift|lua|"
                 r"pdf|docx|xlsx|pptx|png|jpg|jpeg|gif|svg|webp)$", re.I)
EXT_ONLY = re.compile(r"\*?" + EXT.pattern, re.I)         # `.md`, `*.py`: a kind of file, not a file
DOT_NAME = re.compile(r"\.[A-Za-z][\w.-]+")               # .gitignore, .gitattributes
FULL = re.compile(r"[A-Za-z]:[\\/]|\\\\")
# A name as plain `git ls-files` prints it in double quotes (core.quotepath): each byte git will not print is a
# backslash and 3 octal digits or a backslash and one of these letters; a quote and a backslash get one before them.
GIT_QUOTED = re.compile(r'"(?:[^"\\]|\\(?:[0-3][0-7]{2}|[abfnrtv"\\]))*"')
GIT_ESCAPE = {b"a": b"\a", b"b": b"\b", b"f": b"\f", b"n": b"\n", b"r": b"\r", b"t": b"\t", b"v": b"\v"}
NOT_A_PATH = ("-", "http://", "https://", "$", "%", "@")
PATTERN = re.compile(r"[*<>{}]|\.\.\.")
SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")     # as many marks close it as opened it
# A fence may start inside a block quote or a list item. ```x``` on one line is a code mark, not a fence.
FENCE = re.compile(r"((?:[\s>]|[-*+]\s|\d{1,9}[.)]\s)*)(`{3,}(?=[^`]*$)|~{3,})")
FENCE_END = re.compile(r"[\s>]*(`{3,}|~{3,})\s*$")
AT_LINE = re.compile(r"(?<=\w):(\d+)(?:([:-])(\d+))?$")   # src/run.py:80, :80:5 and :80-90 name src/run.py
# A path on another computer: \\server\..., \\?\UNC\server\...; not \\?\C:\, \\localhost\ or WSL, which are this one.
REMOTE = re.compile(r"[\\/]{2}(?:[?.][\\/](?:.*[\\/])?UNC[\\/])?"
                    r"(?!(?:localhost|127\.0\.0\.1|wsl\$|wsl\.localhost|[?.])(?:[\\/]|$))", re.I)
# Known key and token shapes. A name that holds one is not printed.
TOKEN = re.compile(r"(?:gh[a-z]_|github_pat_|glpat-|sk-|xox[a-z]-|AKIA|AIza|eyJ)[\w-]{12,}")

ITEM = re.compile(r"\s*(?:[-*+]|\d+[.)])\s|\s*(?:\||#)")   # a line that starts a block of its own
QUOTE_BAR = re.compile(r"\A\s*(?:>\s?)+")                  # the mark at the start of a Markdown block quote
CITED = re.compile(r"\[([^\[\]\n]+)\](?![(\[:])|\(([^()\n]+)\)")
KEY_FORM = re.compile(r"([A-Za-z][\w.-]*)(?::L?(\d+)(?:-L?(\d+))?)?")
LINK_TARGET = re.compile(r"<?([^<>]*?)>?(?:\s[\"'].*)?")     # without the <> around it and the "title" after it
NOT_QUOTED = re.compile(r"\]\([^()]*\)|<[A-Za-z][\w-]*\s[^<>]*>")   # a link's title and an HTML tag's values
AFTER_QUOTE = re.compile(r"[\s.,;:(\[]*")                  # what may stand between a quote and its own citation
DOUBLE = re.compile(r'“([^“”]+)”|(?<!\w)"([^"]+)"(?!\w)')
SINGLE = re.compile(r"(?<![\w'])'((?:[^'\n]|(?<=\w)'(?=\w))+?)'(?![\w'])")
CUT = re.compile(r"\[?(?:\.\.\.|…)\]?")
STRAIGHT = str.maketrans("“”‘’", "\"\"''")


class CannotDecide(Exception):
    pass


def closed(path, resolve=True):
    """True for a path that may not be opened: a secret-looking name, a name inside a secret folder, or with
    resolve a link to one. The spelling is checked first, so a secret folder is not touched to resolve it."""
    if packet.secret_path(re.split(r"[\\/]", str(path))):
        return True
    if not resolve:
        return False
    try:
        return packet.secret_path(re.split(r"[\\/]", os.path.realpath(path)))
    except (OSError, ValueError):
        return True


def full(s):
    """True for a path that names its own place on this disk (a home path, ~/x, is one)."""
    return bool(FULL.match(s)) or s.startswith(("~/", "~\\")) or (os.name != "nt" and s.startswith("/"))


def pathlike(tok):
    """A word with a slash and 2 letters together (`n/n` is a count), or a file extension, or a dot-name; never
    an address (`x://`), a table cell's choice (`a\\|b`), a flag, a bare number or a kind of file (`.md`)."""
    if (not tok or tok.startswith(NOT_A_PATH) or "://" in tok or "|" in tok or re.fullmatch(r"[\d./\\:-]+", tok)
            or EXT_ONLY.fullmatch(tok)):
        return False
    return bool(EXT.search(AT_LINE.sub("", tok)) or DOT_NAME.fullmatch(tok)
                or (("/" in tok or "\\" in tok) and re.search(r"[A-Za-z]{2}", tok)))


def not_there(path):
    """True when a full path cannot be looked up, or is not on this disk."""
    return bool(REMOTE.match(path)) or closed(path) or not os.path.exists(path)


def words(span):
    """The words of a code mark. A quoted full path with a space (`python "C:/my tools/run.py"`) stays one word,
    unless its first word is itself there (a command line in quotes); a secret-looking first word is not looked up."""
    out = []
    for w in re.findall(r"\"[^\"]+\"(?=\s|$)|'[^']+'(?=\s|$)|\S+", span):
        inner = w[1:-1] if w[0] in "\"'" else ""
        there = os.path.expanduser(inner.split()[0]) if full(inner) and len(inner.split()) > 1 else ""
        out += [w] if there and not_there(there) else w.split()
    return out


def lines_of(text):
    """The lines as an editor numbers them. splitlines() would also break at a form feed or a Unicode separator."""
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def open_lines(text):
    """[(line number, line)] outside fenced blocks. A block ends at a mark like its own, at least as long, or where
    the block quote it is in ends."""
    out, fence, quoted = [], "", False
    for n, line in enumerate(lines_of(text), 1):
        if fence and quoted and not line.lstrip().startswith(">"):
            fence = ""
        if fence:
            end = FENCE_END.match(line)
            if end and end.group(1).startswith(fence):
                fence = ""
            continue
        start = FENCE.match(line)
        if start:
            fence, quoted = start.group(2), ">" in start.group(1)
            out.append((n, ""))                    # a block breaks the paragraph around it
        else:
            out.append((n, line))
    return out


def wrapped(tok):
    """True when tok's first bracket is closed by its last character, or either has no partner: `(a.md)`, `(a.md`.
    The brackets of `[id].tsx` and `(shop)/[id]` are part of the name."""
    depth, first = 0, tok[:1] in ("(", "[")
    for i, c in enumerate(tok):
        depth += (c in "([") - (c in ")]")
        if depth < 0 or depth == 0 and first:
            return i == len(tok) - 1
    return depth > 0 and first


def trimmed(tok):
    """A word without the quote marks, punctuation and brackets put around it."""
    tok = tok.strip("\"'`,;:").rstrip(".")
    for _ in range(4):                             # a limit, so a long run of brackets stays cheap
        if not wrapped(tok):
            break
        tok = (tok[1:] if tok[0] in "([" else tok[:-1]).strip("\"'`,;:").rstrip(".")
        if tok[-1:] in (")", "]") and tok.count("(") + tok.count("[") < tok.count(")") + tok.count("]"):
            tok = tok[:-1].strip("\"'`,;:").rstrip(".")
    return tok


def names_in(span):
    """The paths one code mark names, in order."""
    span = span.strip("` ")
    first = span.split()[0] if span.split() else ""
    # a full path is one name, spaces and all, unless its first word is itself there (a command line)
    whole = full(span) and " " in span and not_there(os.path.expanduser(first))
    return [tok for tok in map(trimmed, [span] if whole else words(span)) if pathlike(tok)]


def named(text):
    """[(name, line number)] for every path a page names in its code marks, each once, in order."""
    out, seen = [], set()
    for block, marks in blocks(text):
        starts = [at for at, _ in marks]
        for m in SPAN.finditer(block):
            for tok in names_in(m.group(2)):
                key = tok.replace("\\", "/")
                if key not in seen:
                    seen.add(key)
                    out.append((tok, marks[bisect_right(starts, m.start()) - 1][1]))
    return out


def plain_rel(tok):
    rel = tok.replace("\\", "/").strip("/")
    return rel[2:] if rel.startswith("./") else rel


def read_text(path, what):
    """The text of a page, list or given source, or CannotDecide."""
    if closed(path):
        raise CannotDecide("the %s has a secret-looking name, not opened: %s" % (what, shown(path)))
    try:
        if stat.S_ISCHR(os.stat(path).st_mode) and not os.path.samefile(path, os.devnull):
            raise CannotDecide("the %s is a device, not a file: %s" % (what, shown(path)))   # /dev/zero has no end
        # a byte that is not UTF-8 stays itself, so two different ones are never taken for the same letter
        with open(path, encoding="utf-8-sig", errors="surrogateescape", newline="") as fh:
            text = fh.read()
    except (OSError, ValueError) as e:
        raise CannotDecide("the %s cannot be read: %s (%s)" % (what, shown(path), getattr(e, "strerror", None) or "bad name"))
    if "\x00" in text:
        raise CannotDecide("the %s is not UTF-8 text (it holds NUL characters; was it saved as UTF-16?): %s"
                           % (what, shown(path)))
    return text


class Place:
    """One place a relative path is looked for: a folder on this disk, or a file list."""

    def __init__(self, root=None, listing=None, index=None):
        self.root, self.names, self.index, self.order = root, None, index, None
        if root is not None and (closed(root) or not os.path.isdir(root)):
            raise CannotDecide("not a folder that may be read: %s" % shown(root))
        if index is not None:
            try:
                counter.bind_root(root, index, create=False)   # checks the label; writes nothing
                self.names = self.spread(self.open_names(counter.load(index)[0]))
            except (OSError, ValueError) as e:
                raise CannotDecide("the index cannot be used: %s: %s. Make one with: count.py build FOLDER INDEX"
                                   % (shown(index), shown(e)))
        if listing is not None:
            self.names = self.spread(self.unquoted(ln.strip()).replace("\\", "/").strip("/")
                                     for ln in lines_of(read_text(listing, "list")))

    @staticmethod
    def open_names(rows):
        """The paths a walk or an index holds, without secret-looking files and package or cache folders."""
        return sorted(rel for rel, _, _, secret in rows
                      if not secret and not packet.SKIP_FOLDERS.intersection(rel.split("/")[:-1]))

    @staticmethod
    def spread(rels):
        """Every listed path and every folder above it, lower case -> as written."""
        names = {}
        for rel in rels:
            parts = [p for p in rel.split("/") if p] if rel and not rel.startswith("#") else []
            for k in range(1, len(parts) + 1):
                names.setdefault("/".join(parts[:k]).lower(), "/".join(parts[:k]))
        return names

    @staticmethod
    def unquoted(ln):
        """A list line as plain `git ls-files` prints it: a name with a non-ASCII letter, a quote, a backslash or
        a control character comes in double quotes with those bytes escaped (GIT_QUOTED), and the name itself is
        given back. Any other line, and a quoted line git could not have printed, is given back as it is."""
        if not GIT_QUOTED.fullmatch(ln):
            return ln

        def byte(m):
            return bytes([int(m.group(1), 8)]) if len(m.group(1)) == 3 else GIT_ESCAPE.get(m.group(1), m.group(1))
        return re.sub(rb"\\([0-3][0-7]{2}|.)", byte, ln[1:-1].encode("utf-8", "surrogateescape")).decode(
            "utf-8", "surrogateescape")

    def known(self):
        if self.names is None:                     # a folder with no index: walked once, when first needed
            self.names = self.spread(self.open_names(counter.walk(self.root, prune=packet.SKIP_FOLDERS)))
        return self.names

    def exact(self, rel):
        """True when rel is there; None when it may not be looked at (a link into a secret folder)."""
        if ".." in rel.split("/"):
            return False                           # a path that climbs out of the place is not in it
        if self.root is not None:
            there = os.path.join(self.root, *rel.split("/"))
            return None if closed(there) else os.path.exists(there)
        return rel.lower() in self.known()

    def deeper(self, rel):
        tail = "/" + rel.lower()
        if self.order is None:
            self.order = sorted(self.known().items())   # once: the names do not change after they are read
        # an index can name a file that has gone since it was built
        return next((name for low, name in self.order if low.endswith(tail)
                     and (self.index is None or os.path.lexists(os.path.join(self.root, *name.split("/"))))), None)


def judge(tok, places, skips):
    """(state, where) for one named path: found, note, missing, secret, remote, pattern or skipped."""
    if any(s.search(tok) for s in skips):
        return "skipped", ""
    if closed(tok, resolve=False):
        return "secret", ""
    if PATTERN.search(tok):
        return "pattern", ""
    if REMOTE.match(tok):
        return "remote", ""
    if full(tok):
        there = os.path.expanduser(tok)
        return ("secret", "") if closed(there) else ("found" if os.path.exists(there) else "missing", "")
    rel = plain_rel(tok)
    there = [p.exact(rel) for p in places]
    if any(there):
        return "found", ""
    if None in there:
        return "secret", ""
    for p in places:
        where = p.deeper(rel)
        if where:
            return "note", "is %s: %s" % ("deeper" if "/" in rel else "at", where)
    return "missing", ""


def shown(name):
    """A name as it may be printed: as written, unless it holds a known key shape or a character that is not text."""
    name = TOKEN.sub("[hidden]", str(name))
    return "".join(c if c.isprintable() else "\\x%02x" % ord(c) for c in name)


def check_paths(page, text, places, skips):
    """One page's paths: (how many were not found, report lines)."""
    count = dict.fromkeys(("found", "note", "missing", "secret", "remote", "pattern", "skipped"), 0)
    detail = []
    for tok, n in named(text):
        state, where = judge(tok, places, skips)
        bare = AT_LINE.sub("", tok)
        if state == "missing" and bare != tok:
            state, where = judge(bare, places, skips)
        count[state] += 1
        if state == "missing":
            detail.append("    NOT FOUND: %s (line %d)" % (shown(tok), n))
        elif state == "note":
            detail.append("    note: %s (line %d) %s" % (shown(tok), n, shown(where)))
    head = "%s: named %d | found %d | found deeper or by name %d | not found %d" % (
        shown(page), sum(count.values()), count["found"], count["note"], count["missing"])
    for state, label in (("secret", "secret-looking, not tested"), ("remote", "on another computer, not tested"),
                         ("pattern", "patterns, not tested"), ("skipped", "skipped by --skip")):
        head += " | %s %d" % (label, count[state]) if count[state] else ""
    return count["missing"], [head] + sorted(detail, key=lambda d: not d.startswith("    NOT"))


def tidy(s):
    """Straight quote marks and single spaces."""
    return re.sub(r"\s+", " ", s.translate(STRAIGHT))


def unescaped(s):
    """The words of a CSV, JSON or source-code string, without its escapes or Markdown's bold and code marks."""
    s = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s)
    s = re.sub("[\ud800-\udbff][\udc00-\udfff]",                # JSON writes an emoji as two escapes
               lambda m: m.group().encode("utf-16", "surrogatepass").decode("utf-16"), s)
    s = re.sub(r"\\[nrt]", " ", s).replace('\\"', '"').replace("\\'", "'").replace('""', '"')
    return s.replace("`", "").replace("**", "").replace("__", "")


class Source:
    """A file that quotes are looked for in. Each form is its whole text on one line, with where each line starts."""

    def __init__(self, text, ignore_case=False):
        self.lines, self.ignore_case, self.forms = lines_of(text), ignore_case, {}

    def form(self, loose):
        if loose not in self.forms:
            starts, parts, at = [], [], 0
            for ln in self.lines:
                ln = tidy(unescaped(QUOTE_BAR.sub("", ln)) if loose else ln).strip()
                ln = ln.casefold() if self.ignore_case else ln
                starts.append(at)
                if ln:
                    parts.append(ln)
                    at += len(ln) + 1
            self.forms[loose] = " ".join(parts), starts
        return self.forms[loose]

    def spans(self, quote):
        """[(first line, last line)] of every place the words are: as written first, then without escapes."""
        out = []
        for loose in (False, True):
            words_ = tidy(unescaped(quote) if loose else quote).strip()
            words_ = words_.casefold() if self.ignore_case else words_
            text, starts = self.form(loose)
            at = text.find(words_) if words_ else -1
            while at >= 0:
                end = at + len(words_)
                # never part of a longer word or number: packet's own rule, on the words and what touches them
                if packet.has_quote(words_, text[max(0, at - 3):end + 6]):
                    out.append((bisect_right(starts, at), bisect_right(starts, end - 1)))
                at = text.find(words_, at + 1)
            if out:
                break
        return out


def blocks(text):
    """[(text, [(offset, page line)])]: each paragraph, list item, heading and table row, its lines joined by a space."""
    out, joined, marks = [], "", []
    for n, line in open_lines(text) + [(0, "")]:
        if (not line.strip() or ITEM.match(line)) and marks:
            out.append((joined, marks))
            joined, marks = "", []
        if line.strip():
            marks.append((len(joined), n))
            joined += QUOTE_BAR.sub("", line).strip() + " "
            if line.lstrip().startswith("#"):       # a heading ends at its own line
                out.append((joined, marks))
                joined, marks = "", []
    return out


def quotes_in(block):
    """[(start, end, words)] of the double-quoted phrases, then the single-quoted ones, in page order.
    A quote mark inside a code mark is code, and an apostrophe inside a word is not a quote mark."""
    def blank(m):
        return re.sub("[\"'“”‘’]", "\0", m.group())
    s = NOT_QUOTED.sub(blank, SPAN.sub(blank, block))
    found = [(m.start(), m.end(), m.start(m.lastindex), m.end(m.lastindex)) for m in DOUBLE.finditer(s)]
    rest = list(s.translate(STRAIGHT))
    for a, b, _, _ in found:
        rest[a:b] = "\0" * (b - a)
    found += [(m.start(), m.end(), m.start(1), m.end(1)) for m in SINGLE.finditer("".join(rest))]
    return [(a, b, block[c:d]) for a, b, c, d in sorted(found)]


def line_number(digits):
    return int(digits) if len(digits) < 10 else 10 ** 9     # int() refuses thousands of digits


class Quotes:
    """The sources a run knows, and the check of one page's quotes against them."""

    def __init__(self, a, places, skips):
        self.a, self.places, self.skips, self.cache, self.page = a, places, skips, {}, "."
        self.keys, self.common = {}, []
        for item in a.source:
            key, eq, path = item.partition("=")
            if not (eq and path and KEY_FORM.fullmatch(key) and ":" not in key):
                raise CannotDecide("--source takes KEY=FILE, and a key is a letter, then letters, digits, _ . or -")
            if key in self.keys:
                raise CannotDecide("--source gives the key %s twice" % shown(key))
            self.keys[key] = Source(read_text(path, "source"), a.ignore_case)
        for path in a.quotes_from:
            self.common.append((shown(path), Source(read_text(path, "source"), a.ignore_case), None))

    def from_page(self, tok, link=False):
        """(name, Source, cited lines) for a file in a code mark, or for a link's target, which starts at the page.
        The Source is None when it is not there, and False when it may not be opened or is not text. None alone for
        a folder, a pattern or the page itself, which name no source."""
        if any(s.search(tok) for s in self.skips) or PATTERN.search(tok):
            return None
        m = AT_LINE.search(tok)
        bare = tok[:m.start()] if m else tok
        cited = tuple(map(line_number, (m.group(1), m.group(3) if m.group(2) == "-" else m.group(1)))) if m else None
        if REMOTE.match(bare) or closed(bare, resolve=False):
            return shown(tok), False, cited
        if link and not full(bare):
            tries, listed = [os.path.normpath(os.path.join(os.path.dirname(self.page), bare))], False
        elif full(bare):
            tries, listed = [os.path.expanduser(bare)], False
        else:
            rel = plain_rel(bare)
            tries = [os.path.join(p.root, *rel.split("/")) for p in self.places if p.root is not None]
            tries = tries if ".." not in rel.split("/") else []
            listed = any(p.root is None and p.exact(rel) for p in self.places)
        path = next((t for t in tries if not closed(t) and os.path.exists(t)), None)
        if path is None:
            return shown(tok), False if listed or any(closed(t) for t in tries) else None, cited
        if os.path.isdir(path) or os.path.realpath(path) == os.path.realpath(self.page):
            return None
        if path not in self.cache:
            try:
                # a cloud file that is not on this computer is not opened: a read would download it
                away = counter.online_only(os.stat(path)) or not os.path.isfile(path)
                self.cache[path] = False if away else Source(read_text(path, "source"), self.a.ignore_case)
            except (OSError, CannotDecide):
                self.cache[path] = False
        return shown(tok), self.cache[path], cited

    def cited(self, block):
        """[(start, sources)] of every citation in a block, in order."""
        out = []
        marked = [(m.start(), m.end()) for m in SPAN.finditer(block)]
        for m in CITED.finditer(block):
            if any(a <= m.start() < b for a, b in marked):
                continue
            got = []
            if m.group(2) and block[m.start() - 1:m.start()] == "]":   # a Markdown link: its target, without the #part
                target = LINK_TARGET.fullmatch(m.group(2).strip())
                item = unquote(target.group(1).split("#")[0].strip()) if target else ""
                got = [self.from_page(item, link=True)] if pathlike(item) and EXT.search(item) else []
                items = []
            else:
                items = [x.strip() for x in re.split("[,;]", m.group(1) or m.group(2))]
            for item in items:
                i = KEY_FORM.fullmatch(item)
                if i and i.group(1) in self.keys or i and i.group(2) and not EXT.search(i.group(1)):
                    # an unknown KEY:12 is a citation that leads nowhere; an unknown word in brackets is only a word
                    lines = (line_number(i.group(2)), line_number(i.group(3) or i.group(2))) if i.group(2) else None
                    got.append((shown(item), self.keys.get(i.group(1)), lines))
                elif " " not in item and pathlike(item) and EXT.search(AT_LINE.sub("", item)):
                    got.append(self.from_page(item))
            got = [g for g in got if g]
            if got:
                out.append((m.start(), got))
        for m in SPAN.finditer(block):
            got = [g for g in map(self.from_page, names_in(m.group(2))) if g]
            if got:
                out.append((m.start(), got))
        return sorted(out, key=lambda c: c[0])

    def look(self, words_, sources):
        """(state, what to say) for one quote: found, missing or closed."""
        pieces = [words_]
        if CUT.search(words_):
            pieces += [p.strip(" .;,") for p in CUT.split(words_)]
        why, shut = [], []
        for name, source, cited in sources:
            if source is None:
                why.append("no key or file was found for %s" % name)
                continue
            if source is False:
                shut.append(name)
                continue
            tries = [[pieces[0]]]                  # whole first: a source can hold the dots themselves
            parts = [p for p in pieces[1:] if re.search(r"\w", p)]   # a short piece counts too: "we ship ... not"
            if parts:
                tries.append(parts)
            elsewhere = None
            for wanted in tries:
                spans = [source.spans(w) for w in wanted]
                if not all(spans):
                    continue
                if cited:
                    lo, hi = cited[0] - self.a.near, cited[1] + self.a.near
                    near = [[s for s in one if s[0] <= hi and s[1] >= lo] for one in spans]
                    if not all(near):
                        elsewhere = elsewhere or spans[0][0][0]
                        continue
                    spans = near
                name_ = re.sub(r":L?\d+(?:[-:]L?\d+)?$", "", name)
                return "found", "%s:%s" % (name_, ",".join(str(one[0][0]) for one in spans))
            why.append("%s has it at line %d instead" % (name, elsewhere) if elsewhere else "not in %s" % name)
        if not why:
            return "closed", ", ".join(shut)
        return "missing", "; ".join(why + ["%s was not opened" % name for name in shut])

    def check(self, page, text):
        """One page's quotes: (how many failed, report lines). No quoted or source text is in the lines."""
        self.page = os.path.abspath(page)
        count = dict.fromkeys(("found", "missing", "closed", "none", "short"), 0)
        detail = []
        for block, marks in blocks(text):
            quotes = quotes_in(block)
            cites = self.cited(block) if quotes else []
            starts, places = [m[0] for m in marks], [at for at, _ in cites]
            every = list(dict.fromkeys(s for _, got in cites for s in got))
            for start, end, raw in quotes:
                n = marks[bisect_right(starts, start) - 1][1]
                words_ = tidy(raw).strip(" .;,")
                if len(words_) < self.a.min_quote:
                    count["short"] += 1
                    continue
                first, after = bisect_left(places, start), bisect_left(places, end)
                if after < len(cites) and places[after] <= AFTER_QUOTE.match(block, end).end():
                    sources = cites[after][1]
                elif first == after:
                    sources = every
                else:                              # a code mark inside a quote is quoted, and is not its source
                    sources = [s for _, got in cites[:first] + cites[after:] for s in got]
                sources = sources or self.common
                if not sources:
                    count["none"] += 1
                    if self.a.every_quote:
                        detail.append("    NO SOURCE: the quote on line %d (%d characters) names none" % (n, len(words_)))
                    continue
                state, say = self.look(words_, sources)
                count[state] += 1
                if state == "missing":
                    detail.append("    NOT FOUND: the quote on line %d (%d characters): %s" % (n, len(words_), say))
                elif state == "closed":
                    detail.append("    not tested: the quote on line %d: %s may not be opened, or is not text on this disk"
                                  % (n, say))
                elif self.a.trace:
                    detail.append("    found: the quote on line %d is at %s" % (n, say))
        head = "%s: quotes %d | found %d | not found %d | no source named %d" % (
            shown(page), sum(count.values()), count["found"], count["missing"], count["none"])
        head += " | source not opened, not tested %d" % count["closed"] if count["closed"] else ""
        head += " | shorter than %d characters, not tested %d" % (self.a.min_quote, count["short"]) if count["short"] else ""
        failed = count["missing"] + (count["none"] if self.a.every_quote else 0)
        return failed, [head] + sorted(detail, key=lambda d: not d.startswith("    NO"))


def whole(text):
    n = int(text) if re.fullmatch(r"\d{1,6}", text) else -1
    if n < 0:
        raise argparse.ArgumentTypeError("%r is not a whole number of 0 or more" % text)
    return n


def main(argv=None):
    ap = argparse.ArgumentParser(prog="check_pages.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pages", nargs="+", metavar="PAGE", help="a Markdown or text page")
    ap.add_argument("--check", choices=("paths", "quotes", "both"),
                    help="what to check (default: paths, or both when a --source or --quotes-from is given)")
    p = ap.add_argument_group("paths")
    p.add_argument("--root", action="append", default=[], metavar="FOLDER",
                   help="a folder the page's paths belong to (a clone); may be given again")
    p.add_argument("--index", action="append", default=[], nargs=2, metavar=("FOLDER", "INDEX"), dest="indexes",
                   help="like --root FOLDER, with the index `count.py build FOLDER INDEX` wrote for it: "
                        "the folder is not walked; may be given again")
    p.add_argument("--list", action="append", default=[], metavar="FILE", dest="lists",
                   help="a file list, one path a line, for a repository that is not on this disk; may be given again")
    p.add_argument("--skip", action="append", default=[], metavar="REGEX",
                   help="a name matching this is counted and not tested; may be given again")
    q = ap.add_argument_group("quotes")
    q.add_argument("--source", action="append", default=[], metavar="KEY=FILE",
                   help="the file a citation such as [KEY] or (KEY:12) means; may be given again")
    q.add_argument("--quotes-from", action="append", default=[], metavar="FILE",
                   help="a file to look in for a quote that names no source; may be given again")
    q.add_argument("--every-quote", action="store_true", help="fail a quote that names no source")
    q.add_argument("--min-quote", type=whole, default=4, metavar="N",
                   help="count shorter quotes and do not test them (default 4 characters)")
    q.add_argument("--near", type=whole, default=0, metavar="N",
                   help="accept the words up to N lines from the cited line (default 0)")
    q.add_argument("--ignore-case", action="store_true", help="treat capital and small letters as the same")
    q.add_argument("--trace", action="store_true", help="also print where each found quote is, as source:line")
    a = ap.parse_args(argv)
    if a.check == "paths" and (a.source or a.quotes_from or a.every_quote):
        ap.error("--source, --quotes-from and --every-quote need --check quotes or both")
    what = a.check or ("both" if a.source or a.quotes_from or a.every_quote else "paths")
    try:
        skips = [re.compile(s) for s in a.skip]
        places = ([Place(root=r) for r in a.root] + [Place(root=r, index=i) for r, i in a.indexes]
                  + [Place(listing=f) for f in a.lists])
        quotes = Quotes(a, places, skips) if what != "paths" else None
        missing, failed, lines, own = 0, 0, [], {}
        for page in a.pages:
            text = read_text(page, "page")
            here = places
            if not here:                           # pages side by side share one walk
                folder = os.path.dirname(os.path.abspath(page))
                if folder not in own:
                    own[folder] = Place(root=folder)
                here = [own[folder]]
            if what != "quotes":
                n, out = check_paths(page, text, here, skips)
                missing, lines = missing + n, lines + out
            if quotes:
                quotes.places = here
                n, out = quotes.check(page, text)
                failed, lines = failed + n, lines + out
    except (CannotDecide, re.error) as e:
        print("check_pages.py: cannot decide: %s" % e, file=sys.stderr)
        return 2
    print("\n".join(lines))
    if what != "quotes":
        print("paths not found in all: %d" % missing)
    if quotes:
        print("quotes that failed in all: %d" % failed)
    return 1 if missing or failed else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    sys.exit(main())
