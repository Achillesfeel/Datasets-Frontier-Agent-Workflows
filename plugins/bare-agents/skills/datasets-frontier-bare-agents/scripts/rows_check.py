#!/usr/bin/env python3
"""Check the rows agents hand back against the documents they were given. Offline; starts no agent.

Rows, against the id list the packets were built from:
  rows_check.py ANSWER [...] --ids IDS.tsv [--once TAG] [--quote TAG:CELL] [--allow TAG:CELL=a,b,c]
                [--timed TAG:CELL] [--near] [--out GOOD.tsv] [--retry IDS.tsv]
Quoted items, against the cited file and line:
  rows_check.py ANSWER [...] --items [--root DIR] [--out ITEMS.tsv] [--rejects REJECTS.tsv]

ANSWER is a file an agent wrote, or a folder, which stands for the *.answer.md files in it.

A row is a line of cells with `|` between them: `TAG | id | cell | cell`. Cell 1 is the tag, cell 2 the id. A table
row, a bullet, a list number, a `>` and code marks around the line, or a bold tag, are read the same way. Write a bar
inside a cell as `\\|`. Every other line is prose.

IDS.tsv is tab-separated with a header that has `id` and `path`. A path is taken from the list's own folder. When the
list has a `sha256` column, --quote checks that the document still has those bytes first.

The rules, each given as often as needed:
  --once TAG              every id in the list has exactly one TAG row across the answers given
  --quote TAG:CELL        that cell is in the id's document: word for word once case, quote marks, Markdown marks and
                          white space are folded; `near` when 80% or more of its 5-word runs are there, which is a
                          problem unless --near is given
  --allow TAG:CELL=a,b    that cell is one of these values
  --timed TAG:CELL        that cell holds a clock time (09:00, 1:02:45) or a date (2026-12-11). That it is there is
                          checked, not that it is right
A row whose id is not in the list is always a problem. A row with a problem is counted and left out of --out, never
repaired.

An item is `ITEM | path:line | exact words | state | output | summary`. The last three cells are optional. The words
must be on the cited line or within two lines of it. A path is taken from --root, and one outside it is not opened.

A file whose name looks like a secret is never opened. Secret values are masked in what is printed or written.
Files are written only by --out, --retry and --rejects, and never over an existing file.

Exit: 0 everything holds; 1 one or more problems; 2 cannot decide or refused (no row found, a file that cannot be read,
a document changed since its packet was built, a rule that cannot be read, an output that exists).
"""
import argparse
import collections
import csv
import fnmatch
import functools
import hashlib
import os
import re
import sys
import unicodedata

NEAR = 0.8
AROUND = 2              # an item's words may be this many lines from the line it cites
SHOWN = 80
TIME_MARK = re.compile(r"(?<![\d:])(?:\d{1,3}:[0-5]\d(?::[0-5]\d)?|\d{4}-\d\d-\d\d)(?![\d:])")
ITEM_FIELDS = ("path", "line", "state", "output", "summary", "quote", "src")
REJECT_FIELDS = ("why", "src", "raw")


class CannotDecide(Exception):
    pass


# ---- Files that are not opened. The same names as Prefetch's packers leave out, kept here so this script stands alone.
SECRET_NAMES = re.compile("|".join(fnmatch.translate(p) for p in (
    ".env", ".env.*", "*.env", "*.pem", "*.key", "*.pfx", "*.p12", "*.jks", "*.keystore", "*.kdbx", "id_rsa*", "id_dsa*",
    "id_ecdsa*", "id_ed25519*", "deploy_key", "*.ppk", "*.p8", "credentials*", "secrets*", "*.token", "token.json",
    "tokens.json", "auth.json", "client_secret*.json", "service-account*.json", ".netrc", ".npmrc", ".pypirc",
    ".htpasswd", ".git-credentials", ".pgpass", ".dockercfg", "*.tfvars", "*.tfvars.json")))
SECRET_FOLDERS = {"credentials", "secrets", ".secrets", ".ssh", ".aws", ".gnupg", ".kube"}


def spelt_secret(path):
    parts = [unicodedata.normalize("NFKC", p).casefold() for p in re.split(r"[/\\]", str(path)) if p not in ("", ".")]
    if not parts:
        return False
    # Windows drops a stream name and trailing dots and spaces, so .env::$DATA and ".env." open .env there.
    names = {parts[-1], parts[-1].split(":", 1)[0].rstrip(" .")}
    return any(SECRET_NAMES.match(n) for n in names) or any(p.rstrip(" .") in SECRET_FOLDERS for p in parts[:-1])


def is_secret(path):
    """True when the path as spelt, or the file it leads to, looks like a secret."""
    try:
        return spelt_secret(path) or spelt_secret(os.path.realpath(path))
    except (OSError, ValueError):
        return True


# ---- Secret values. A value becomes <h: first 8 hex digits of its SHA-256 len=N>. Names, paths, dates, email addresses
# and numbers stay as written.
SECRET_WORDS = (r"passw(?:or)?d|passphrase|pwd|secret(?:[_-]?key)?|token|api[_-]?key|access[_-]?key|private[_-]?key|"
                r"credential|authorization|cookie|session[_-]?key|signature|bearer|oauth")
SWITCH = {"true", "false", "0", "1", "on", "off", "yes", "no"}
# 24+ token characters with a letter and a digit, or 40+ with either. Slashes, dots, colons and spaces end a run.
TOKEN_RUN = re.compile(r"[A-Za-z0-9_+=-]{24,}")
TOKEN_SHAPE = re.compile(
    r"(?:(?<![A-Za-z0-9_-])|(?<=\\[nrt]))(?:ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}|gho_[A-Za-z0-9]{30,}"
    r"|sk-ant-[A-Za-z0-9_-]{20,}|sk-(?:proj-)?[A-Za-z0-9_-]{32,}|AKIA[0-9A-Z]{16}"
    r"|xox[baprs]-[A-Za-z0-9-]{10,}|sl\.[A-Za-z0-9_-]{60,}"
    r"|AIza[0-9A-Za-z_-]{35}|eyJ[A-Za-z0-9_-]{20,}\.eyJ[A-Za-z0-9_-]{10,})"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY")
# key = value and key: "value", with a secret word in the key. The key is read only from the start of its run of name
# characters, and its secret word is looked for once, so a very long run stays quick. := and =>
# count only before a quoted value.
ASSIGN = re.compile(r"(?i)(?<![\w-])(?=[\w-]*?(?:%s))([\w-]+)[\"']?(?:\s*[:=]|\]?\s*(?::=|=>|[:=])(?=\s*[\"']))"
                    r"\s*([\"']?)((?<=[\"'])(?:(?:\\[^\r\n]|(?!\2)[^\\\r\n]){6,}|[^\"'\r\n]{6,})(?=\2)|[^\s\"']{6,})"
                    % SECRET_WORDS)
BEARER = re.compile(r"(?i)(?<![\w-])(bearer\s+|[\w-]*?authorization:\s*basic +)"
                    r"((?<=basic )[a-z0-9_+/=-]{6,}|(?<!basic )[^\s\"']{6,})")
FLAG = re.compile(r"(?i)(?<![\w-])(--?[\w-]*?(?:%s)\s+)(?!-|[:=][\s\"'])(\"[^\"]*\"|'[^']*'|[^\s\"']+)" % SECRET_WORDS)
USERINFO = re.compile(r"(://(?:[^\s/:@]+|[^\s/:\"']*(?=:[^\s/\"']+@)):)([^\s/\"']+|[^\s/@]+)(@)")
MASKED = re.compile(r"<h:[0-9a-f]{8}(?: len=\d+>)?|([\"'])<h:[0-9a-f]{8} len=\d+>\1")  # masked by an earlier step


def hashed(s):
    return "<h:%s len=%d>" % (hashlib.sha256(s.encode("utf-8", "replace")).hexdigest()[:8], len(s))


def is_token(run):
    return bool(re.search(r"[A-Za-z0-9]", run)) and (len(run) >= 40 or bool(
        re.search(r"[A-Za-z]", run) and re.search(r"\d", run)))


def mask_text(s):
    """A line as it may be printed or stored: secret values only become <h:sha8 len=N>."""
    s = TOKEN_SHAPE.sub(lambda m: hashed(m.group()), s)
    s = BEARER.sub(lambda m: m.group() if MASKED.fullmatch(m.group(2)) else m.group(1) + hashed(m.group(2)), s)
    s = FLAG.sub(lambda m: m.group() if m.group(2).lower() in SWITCH or MASKED.fullmatch(m.group(2))
                 else m.group(1) + hashed(m.group(2)), s)
    s = USERINFO.sub(lambda m: m.group(1) + hashed(m.group(2)) + m.group(3), s)
    s = ASSIGN.sub(lambda m: m.group() if MASKED.fullmatch(m.group(3))
                   else m.group()[:m.start(3) - m.start()] + hashed(m.group(3)), s)
    return TOKEN_RUN.sub(lambda m: hashed(m.group()) if is_token(m.group()) else m.group(), s)


# ---- Reading
def decoded(data):
    """Text of UTF-8 bytes, or of UTF-16 ones (a byte-order mark, or a NUL in every second byte)."""
    head, encoding = data[:4096], "utf-8-sig"
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        encoding = "utf-16"
    elif len(head) >= 8:
        even, odd = head[0::2].count(0), head[1::2].count(0)
        half, few = 0.6 * (len(head) // 2), 0.1 * len(head)
        if odd > half and even < few:
            encoding = "utf-16-le"
        elif even > half and odd < few:
            encoding = "utf-16-be"
    return data.decode(encoding, "replace")


def file_bytes(path):
    """The bytes of a regular file. A pipe or a device could block for ever, so it is not opened."""
    if os.path.exists(path) and not os.path.isdir(path) and not os.path.isfile(path):
        raise OSError("not a regular file: %s" % path)
    with open(path, "rb") as fh:
        return fh.read()


def read(path, what, expected=None):
    if is_secret(path):
        raise CannotDecide("%s looks like a secret; not opened: %s" % (what, path))
    try:
        data = file_bytes(path)
    except (OSError, ValueError) as e:
        raise CannotDecide("%s cannot be read: %s" % (what, e)) from e
    if expected is not None and hashlib.sha256(data).hexdigest() != expected.lower():
        raise CannotDecide("%s has changed since its packet was built (another sha256). Rebuild the packet." % what)
    return decoded(data)


def answer_files(given):
    """The answers as given, with a folder replaced by the *.answer.md files in it."""
    files = []
    for path in given:
        if os.path.isdir(path):
            inside = [os.path.join(path, n) for n in sorted(os.listdir(path)) if n.endswith(".answer.md")]
            if not inside:
                raise CannotDecide("no *.answer.md file in %s" % path)
            files += inside
        else:
            files.append(path)
    return files


def labels(answers):
    """{answer: its file name, or its path when another answer has the same file name}"""
    names = collections.Counter(os.path.basename(a) for a in set(answers))
    return {a: a if names[os.path.basename(a)] > 1 else os.path.basename(a) for a in answers}


def read_ids(path, hashes=None):
    """{id: (document path, the path as the list writes it)} from the tab-separated list at path."""
    lines = [ln.split("\t") for ln in read(path, "the id list").replace("\r", "\n").split("\n") if ln.strip()]
    if not lines or "id" not in lines[0] or "path" not in lines[0]:
        raise CannotDecide("%s has no header with `id` and `path`" % path)
    i, p, here = lines[0].index("id"), lines[0].index("path"), os.path.dirname(os.path.abspath(path))
    ids = {}
    for ln in lines[1:]:
        if len(ln) <= max(i, p) or not ln[i] or not ln[p]:
            raise CannotDecide("%s has a line with no id or no path (cut off, or spaces for tabs): %s"
                               % (path, mask_text(" ".join(ln))[:SHOWN]))
        if ln[i] in ids:
            raise CannotDecide("%s lists %s twice" % (path, mask_text(ln[i])[:SHOWN]))
        ids[ln[i]] = (os.path.join(here, ln[p]), ln[p])
    if hashes is not None and "sha256" in lines[0]:
        col = lines[0].index("sha256")
        hashes.update((ln[i], ln[col] if len(ln) > col else "") for ln in lines[1:])
    return ids


# ---- Quotes
def straight(s):
    s = unicodedata.normalize("NFC", s).lower()
    return s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')


@functools.lru_cache(maxsize=16)  # each quote is compared with the same document, which may be long
def fold(s, tight=False):
    """Text as it is compared: lower case, curly quote marks straightened, Markdown marks and white space folded."""
    s = straight(s)
    if tight:  # a bold, italic or code mark that touches punctuation leaves no space: `**word**.` reads `word.`
        s = re.sub(r"[`*_]+(?=[.,;:!?)])|(?<=\()[`*_]+", "", s)
    return re.sub(r"\s+", " ", re.sub(r"[`*_|>#]", " ", s)).strip()


def joined(s):
    """Text with its Markdown marks taken out and no space left for them, so a mark inside a word does not split it."""
    return " ".join(re.sub(r"[*`_>#]", "", straight(s)).split())


def words(s):
    return re.findall(r"[^\W_][\w'./\\:-]*", fold(s))


@functools.lru_cache(maxsize=16)
def word_line(text):
    return " %s " % " ".join(words(text))


@functools.lru_cache(maxsize=16)
def masked_lines(text):
    return "\n".join(mask_text(ln) for ln in text.splitlines())


# A letter or digit of any script. Left out: scripts written without spaces between words (Thai to Myanmar, Khmer, kana,
# Chinese characters), where a quote may start anywhere, and raised or lowered figures, which are mostly note marks.
LETTER = (r"[^\W_\u00b2\u00b3\u00b9\u2070-\u209f\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u3040-\u30ff\u3400-\u9fff"
          r"\uf900-\ufaff\U00020000-\U0003ffff]")


def whole(said, text):
    """True when said is in text as whole words. Both are folded already."""
    # Nothing, or only dashes: no quote was given. The plain search is there because it is much the quicker one.
    if re.fullmatch(r"[-\u2010-\u2015\u2212]*", said) or said not in text:
        return False
    # Not a piece of a word, nor of a number: 0.5, -5, or 1,200. A comma counts only before 3 digits, as 1,2,3 is a list.
    return bool(re.search(r"(?<!%s)(?!(?<=\d\.)\d|(?<=[\s(][-\u2212])\d|(?<=\d,)\d{3}(?!\d))%s(?!%s)"
                          r"(?!(?<=\d)(?:\.\d|,\d{3}(?!\d)))" % (LETTER, re.escape(said), LETTER), text))


def quote_in(quote, text):
    """("exact", 1.0) when the folded quote is in the folded text; else ("near" or "", the share of the quote's 5-word
    runs that are in the text's words)."""
    for tight in (False, True):
        said = fold(quote, tight)
        # cells_of turned an escaped bar in the quote into a bare one, so the text is tried that way too
        if any(whole(said, fold(t, tight)) for t in (text, text.replace("\\|", "|"))):
            return "exact", 1.0
    w, hay = words(quote), word_line(text)
    runs = {" ".join(w[i:i + 5]) for i in range(max(1, len(w) - 4))} if w else set()
    share = sum(1 for r in runs if " %s " % r in hay) / len(runs) if runs else 0.0
    return ("near" if share >= NEAR else ""), share


def quote_cell_in(cell, text):
    """quote_in for a cell as an agent wrote it: in quotation marks or not, and perhaps copied from a masked packet."""
    said = cell.strip("\"\u201c\u201d")
    kind, share = quote_in(said, text)
    if kind != "exact" and "<h:" in said:
        kind, share = max((kind, share), quote_in(said, masked_lines(text)), key=lambda k: (k[0] == "exact", k[1]))
    return kind, share


# ---- Rows
def bare_line(line):
    """The line without a quote mark, a bullet or list number, or code marks around it."""
    return re.sub(r"^(?:>\s*)*(?:(?:[-*+]|\d{1,4}[.)])\s+)?", "", line.strip()).strip("`").strip()


def bare_table(line):
    """The line without the bars at its ends. An escaped bar at the end belongs to its cell."""
    s = line.rstrip("|")
    return (s + "|" if s.endswith("\\") and s != line else s).lstrip("|")


def cells_of(line):
    """The cells of a row line, or None for a line of prose."""
    s = bare_line(line)
    if "|" not in s:
        return None
    cells = [c.strip().strip("`").strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", bare_table(s))]
    return [cells[0].strip("*").strip("` ")] + cells[1:]  # a bold tag is still that tag, not prose to pass over


def rule(text, values=False):
    """(TAG, cell number[, allowed values]) from TAG:CELL or TAG:CELL=a,b,c."""
    m = re.fullmatch(r"(\w+):(\d{1,4})=(.+)" if values else r"(\w+):(\d{1,4})", text)
    if not m or int(m.group(2)) < 3:
        raise CannotDecide("a rule is written TAG:CELL%s, with CELL 3 or more; got %r"
                           % ("=a,b,c" if values else "", text))
    return (m.group(1).upper(), int(m.group(2))) + (([v.strip() for v in m.group(3).split(",")],) if values else ())


def check(answers, ids_path, once=(), quote=(), allow=(), near=False, timed=(), failed=None, hashes=None):
    """(summary line, problem lines, rows that hold as lists of cells). failed, when given, gets {id: document path} for
    each listed id with a failed row, or without exactly one --once row."""
    once, quote, allow = [t.upper() for t in once], [rule(q) for q in quote], [rule(a, True) for a in allow]
    timed = [rule(t) for t in timed]
    tags = set(once) | {t for t, _ in quote + timed} | {t for t, _, _ in allow}
    if not tags:
        raise CannotDecide("give at least one rule: --once, --quote, --allow or --timed")
    marks = {True: 0, False: 0}
    hashes = {} if hashes is None else hashes
    ids, listed = read_ids(ids_path, hashes), os.path.basename(ids_path)
    texts, problems, found, seen, kinds = {}, [], [], {}, {"exact": 0, "near": 0, "": 0}

    def text_of(doc_id):
        if doc_id not in texts:
            texts[doc_id] = read(ids[doc_id][0], "the document of %s" % doc_id, hashes.get(doc_id))
        return texts[doc_id]

    names = labels(answers)
    for answer in answers:
        name = names[answer]
        for n, line in enumerate(re.split(r"\r\n|\r|\n", read(answer, "an answer")), 1):
            cells = cells_of(line)
            if not cells or len(cells) < 2 or cells[0].upper() not in tags:
                continue
            tag, doc_id, bad = cells[0].upper(), cells[1], []
            if doc_id not in ids:
                bad.append("no such id in %s" % listed)
            for t, c, allowed in allow:
                if t == tag and len(cells) < c:
                    bad.append("no cell %d" % c)
                elif t == tag and cells[c - 1].lower() not in [a.lower() for a in allowed]:
                    bad.append("cell %d is %r, not one of %s" % (c, mask_text(cells[c - 1])[:SHOWN], ", ".join(allowed)))
            for t, c in timed:
                if t != tag:
                    continue
                has = len(cells) >= c and bool(TIME_MARK.search(cells[c - 1]))
                marks[has] += 1
                if not has:
                    bad.append("no cell %d" % c if len(cells) < c else "NO TIME MARK in cell %d" % c)
            for t, c in quote:
                if t != tag or doc_id not in ids:
                    continue
                if len(cells) < c:
                    bad.append("no cell %d" % c)
                    continue
                kind, share = quote_cell_in(cells[c - 1], text_of(doc_id))
                kinds[kind] += 1
                if not kind or (kind == "near" and not near):
                    bad.append("%s in %s: %s" % ("QUOTE ONLY NEAR (%d%% of its 5-word runs)" % round(share * 100)
                                                 if kind else "QUOTE NOT FOUND", ids[doc_id][1],
                                                 mask_text(cells[c - 1])[:SHOWN]))
            problems += ["%s:%d: %s %s: %s" % (name, n, tag, mask_text(doc_id), b) for b in bad]
            row = {"cells": [tag] + cells[1:], "bad": bool(bad), "at": "%s:%d" % (name, n)}
            found.append(row)
            if doc_id in ids:
                seen.setdefault((tag, doc_id), []).append(row)
    if not found:  # prose, or another format: nothing was checked, and that is not a pass
        raise CannotDecide("no row of %s was found in the %d answer(s) given (a row is `TAG | id | cell`)"
                           % (", ".join(sorted(tags)), len(answers)))
    counts = {"once": 0, "missing": 0, "doubled": 0}
    for tag in dict.fromkeys(once):
        for doc_id in ids:
            got = seen.get((tag, doc_id), [])
            counts["once" if len(got) == 1 else "doubled" if got else "missing"] += 1
            if len(got) != 1:
                problems.append("%s has %d %s rows%s" % (mask_text(doc_id), len(got), tag,
                                                         " (%s)" % ", ".join(r["at"] for r in got) if got else ""))
                for r in got:
                    r["bad"] = True
    if failed is not None:
        wrong = {d for (_, d), got in seen.items() if any(r["bad"] for r in got)}
        wrong |= {d for tag in once for d in ids if len(seen.get((tag, d), [])) != 1}
        failed.update((d, os.path.abspath(ids[d][0])) for d in ids if d in wrong)
    summary = "rows: answers %d | rows %d | ids %d" % (len(answers), len(found), len(ids))
    if once:
        summary += ": answered once %(once)d, missing %(missing)d, doubled %(doubled)d" % counts
    if quote:
        summary += " | quotes %d: exact %d, near %d, not found %d" % (sum(kinds.values()), kinds["exact"],
                                                                      kinds["near"], kinds[""])
    if timed:
        summary += " | time marks %d: missing %d" % (marks[True], marks[False])
    return summary + " | problems %d" % len(problems), problems, [r["cells"] for r in found if not r["bad"]]


# ---- Items
def below(path, root):
    path, root = os.path.normcase(path), os.path.normcase(root)
    return path == root or path.startswith(root.rstrip(os.sep) + os.sep)


def cited_lines(path, root):
    """(lines of the cited file, None) or (None, why it was not read). A path outside root is not touched."""
    full = os.path.normpath(os.path.join(root, path))
    if not below(full, root) and not below(full, os.path.realpath(root)):  # root may be spelt through a link
        return None, "outside root"
    if is_secret(full) or is_secret(os.path.realpath(full)):
        return None, "secret"
    try:
        if not below(os.path.realpath(full), os.path.realpath(root)):
            return None, "outside root"
        return decoded(file_bytes(full)).split("\n"), None  # lines end at LF alone, as an editor and a packet count them
    except (OSError, ValueError):
        return None, "no file"


def check_items(answers, root="."):
    """(confirmed items, rejected lines), each a list of dicts, from the ITEM lines of the answers."""
    root = os.path.abspath(root)
    if not os.path.isdir(root):
        raise CannotDecide("--root is not a folder: %s" % root)
    good, rejected, files = [], [], {}
    names = labels(answers)
    for answer in answers:
        name = names[answer]
        for n, raw in enumerate(re.split(r"\r\n|\r|\n", read(answer, "an answer")), 1):
            line = bare_line(raw)
            if line.startswith("|"):  # a table row: the bar at each end parts no cells
                line = bare_table(line).strip()
            line, tagged = re.subn(r"^[*`]*ITEM[*`]*(?=\s*\|)", "ITEM", line, flags=re.I)
            if not tagged:
                continue
            # Only a bar with a space on each side parts two cells here, so a|b in a quote stays whole.
            f = [c.strip().replace("\\|", "|") for c in re.split(r"\s\|(?:\s|$)", line)]
            why = None if len(f) >= 3 and f[0].upper() == "ITEM" else "fields"
            if not why:
                m = re.fullmatch(r"(.+?)(?: \(lines [^)]*\))?:(\d{1,9})", f[1].strip("`"))
                why = None if m and int(m.group(2)) else "loc"
            if not why:
                path, at, cell = m.group(1).strip().strip("`"), int(m.group(2)), f[2]
                if path not in files:
                    files[path] = cited_lines(path, root)
                lines, why = files[path]
            if not why:
                near = "\n".join(lines[max(0, at - 1 - AROUND):at + AROUND])
                if not (quote_cell_in(cell, near)[0] == "exact" or whole(joined(cell.strip("\"\u201c\u201d")), joined(near))):
                    why = "quote"
            if why:
                rejected.append({"why": why, "src": name, "raw": raw.strip(), "at": "%s:%d" % (name, n)})
            else:
                state, output, summary = (f[3:5] + ["", ""])[:2] + [" | ".join(f[5:])]
                good.append({"path": path, "line": at, "state": state, "output": output, "summary": summary,
                             "quote": cell, "src": name})
    if not good and not rejected:
        raise CannotDecide("no ITEM line was found in the %d answer(s) given (`ITEM | path:line | exact words`)"
                           % len(answers))
    return good, rejected


def tally(rows, key):
    counts = collections.Counter(mask_text(r[key]) or "(none)" for r in rows)
    return ", ".join("%s %d" % pair for pair in sorted(counts.items())) or "none"


# ---- Command line
def write_new(path, text):
    with open(path, "x", encoding="utf-8", errors="replace", newline="\n") as fh:
        fh.write(text)


def write_table(path, fields, rows):
    with open(path, "x", encoding="utf-8", errors="replace", newline="") as fh:
        table = csv.DictWriter(fh, fields, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        table.writeheader()
        # A long path can look like a token, and a masked one leads nowhere, so path and src stay as cited.
        table.writerows({k: v if k in ("path", "line", "src", "why") else mask_text(v) for k, v in r.items()}
                        for r in rows)


def run_rows(a):
    failed, hashes = {}, {}
    summary, problems, good = check(answer_files(a.answers), a.ids, a.once, a.quote, a.allow, a.near, a.timed, failed,
                                    hashes)
    if a.retry:
        write_new(a.retry, ("id\tpath\tsha256\n" if hashes else "id\tpath\n") + "".join(
            "\t".join([d, path] + ([hashes[d]] if hashes else [])) + "\n" for d, path in failed.items()))
    if a.out:
        write_new(a.out, "".join("\t".join(mask_text(c.replace("\t", " ")) for c in cells) + "\n" for cells in good))
    print(summary)
    for p in problems:
        print("    PROBLEM: " + p)
    if a.out:
        print("rows: %d rows that hold -> %s" % (len(good), a.out))
    if a.retry:
        print("rows: %d ids to retry -> %s" % (len(failed), a.retry))
    return 1 if problems else 0


def run_items(a):
    good, rejected = check_items(answer_files(a.answers), a.root or ".")
    if a.out:
        write_table(a.out, ITEM_FIELDS, good)
    if a.rejects:
        write_table(a.rejects, REJECT_FIELDS, rejected)
    print("items: confirmed %d, rejected %d" % (len(good), len(rejected)))
    print("rejected by reason: " + tally(rejected, "why"))
    print("confirmed by state: " + tally(good, "state"))
    for r in rejected:
        print("    PROBLEM: %s: %s: %s" % (r["at"], r["why"], mask_text(r["raw"])[:2 * SHOWN]))
    if a.out:
        print("items: %d confirmed -> %s" % (len(good), a.out))
    if a.rejects:
        print("items: %d rejected -> %s" % (len(rejected), a.rejects))
    return 1 if rejected else 0


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):  # a character outside a Windows code page must not stop a report half-way
        sys.stdout.reconfigure(errors="backslashreplace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("answers", nargs="+", metavar="ANSWER", help="an answer file, or a folder of *.answer.md files")
    ap.add_argument("--ids", metavar="IDS.tsv", help="tab-separated, with a header holding id and path")
    ap.add_argument("--once", action="append", default=[], metavar="TAG", help="every id has exactly one TAG row")
    ap.add_argument("--quote", action="append", default=[], metavar="TAG:CELL", help="that cell is in the id's document")
    ap.add_argument("--allow", action="append", default=[], metavar="TAG:CELL=a,b,c", help="that cell is one of these")
    ap.add_argument("--timed", action="append", default=[], metavar="TAG:CELL", help="that cell holds a time mark")
    ap.add_argument("--near", action="store_true", help="a quote that is only near (80%% of its 5-word runs) holds")
    ap.add_argument("--retry", metavar="IDS.tsv", help="write the ids that failed to this new id list")
    ap.add_argument("--items", action="store_true", help="check ITEM lines (path:line and quote) instead of id rows")
    ap.add_argument("--root", metavar="DIR", help="with --items: the folder cited paths are in (default: this folder)")
    ap.add_argument("--rejects", metavar="REJECTS.tsv", help="with --items: write the rejected lines to this new file")
    ap.add_argument("--out", metavar="GOOD.tsv", help="write the rows or items that hold to this new file")
    a = ap.parse_args(argv)
    if a.items and (a.ids or a.once or a.quote or a.allow or a.timed or a.near or a.retry):
        ap.error("--items goes only with --root, --out and --rejects")
    if not a.items and (a.root is not None or a.rejects):
        ap.error("--root and --rejects go only with --items")
    if not a.items and not a.ids:
        ap.error("give --ids IDS.tsv, or --items")
    try:
        outputs = [(option, path) for option, path in
                   (("--out", a.out), ("--retry", a.retry), ("--rejects", a.rejects)) if path]
        for option, path in outputs:
            if os.path.lexists(path):
                raise CannotDecide("%s exists already, nothing written: %s" % (option, path))
            if not os.path.isdir(os.path.dirname(os.path.abspath(path))):  # found now, not after the other is written
                raise CannotDecide("%s is in a folder that does not exist, nothing written: %s" % (option, path))
        if len({os.path.normcase(os.path.realpath(p)) for _, p in outputs}) < len(outputs):
            raise CannotDecide("two outputs name one file, nothing written")
        return run_items(a) if a.items else run_rows(a)
    except (CannotDecide, OSError) as e:
        print("rows_check: cannot decide: %s" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main())
