"""The Codex files beside the Claude ones: the same plugin facts, and every path they name exists.

Nothing here starts Codex. docs/CODEX.md says what that leaves untested."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "datasets-frontier-bare-agents"
CARD = SKILL / "agents" / "openai.yaml"
SHARED = ("name", "version", "description", "author", "license", "homepage", "repository", "keywords")
CARD_KEYS = {"display_name", "short_description", "default_prompt", "icon_small", "icon_large", "brand_color"}
PANEL_KEYS = {"displayName", "shortDescription", "developerName", "category", "defaultPrompt"}


def manifest(folder):
    return json.loads((ROOT / folder / "plugin.json").read_text(encoding="utf-8"))


def card(words):
    """The one shape these cards use: top-level sections, each holding two-space indented `key: "value"` lines.
    Anything else is refused, so a card this reader passes is plain enough for any YAML reader."""
    out, section = {}, None
    for n, line in enumerate(words.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        top, item = re.fullmatch(r"([a-z_]+):", line), re.fullmatch(r'  ([a-z_]+): ("(?:[^"\\]|\\.)*"|true|false)', line)
        if top:
            section = out.setdefault(top[1], {})
        elif item and section is not None:
            assert item[1] not in section, f"line {n}: {item[1]} twice"
            section[item[1]] = json.loads(item[2])
        else:
            raise ValueError(f"line {n}: not a section or a quoted value: {line!r}")
    return out


def front(page):
    """The name and description a SKILL.md opens with."""
    block = page.read_text(encoding="utf-8").split("---")[1]
    return {key: re.search(rf"^{key}: (.+)$", block, re.M)[1].strip() for key in ("name", "description")}


def inside(base, ref):
    """A path one of the Codex files names, which must start at ./ and stay under its own folder."""
    assert ref.startswith("./") and "\\" not in ref, ref
    target = (base / ref).resolve()
    assert target.is_relative_to(base.resolve()), ref
    return target


def test_the_codex_manifest_agrees_with_the_claude_one():
    claude, codex = manifest(".claude-plugin"), manifest(".codex-plugin")
    for key in SHARED:
        assert codex[key] == claude[key], key
    assert codex["interface"]["displayName"] == claude["displayName"]
    assert codex["interface"]["developerName"] == claude["author"]["name"]
    assert set(codex) == set(SHARED) | {"skills", "interface"}, "a new field needs a check here"
    assert set(codex["interface"]) == PANEL_KEYS, "a new field needs a check here"


def test_every_path_the_codex_manifest_names_exists():
    codex = manifest(".codex-plugin")
    skills = inside(ROOT, codex["skills"])
    assert skills.is_dir() and codex["skills"].endswith("/")
    found = sorted(p.parent.name for p in skills.glob("*/SKILL.md"))
    assert found == [SKILL.name]
    assert front(SKILL / "SKILL.md")["name"] == SKILL.name == codex["name"]

    def strings(obj):
        if isinstance(obj, dict):
            for value in obj.values():
                yield from strings(value)
        elif isinstance(obj, list):
            for value in obj:
                yield from strings(value)
        elif isinstance(obj, str):
            yield obj
    named = [s for s in strings(codex) if s.startswith((".", "/")) or re.match(r"[A-Za-z]:[\\/]", s)]
    assert named == [codex["skills"]], "each path gets a check that it exists"
    for ref in named:
        assert inside(ROOT, ref).exists(), ref


def test_the_manifest_text_fits_a_list_entry():
    panel = manifest(".codex-plugin")["interface"]
    assert 20 <= len(panel["shortDescription"]) <= 64 and not panel["shortDescription"].endswith(".")
    assert panel["category"] == "Developer Tools"
    prompts = panel["defaultPrompt"]
    assert isinstance(prompts, list) and 1 <= len(prompts) <= 3
    assert all(isinstance(p, str) and 20 <= len(p) <= 128 for p in prompts), prompts


def test_the_skill_card_names_this_skill_and_only_files_that_exist():
    data = card(CARD.read_text(encoding="utf-8"))
    assert set(data) == {"interface"} and set(data["interface"]) <= CARD_KEYS, data
    face = data["interface"]
    for key in ("display_name", "short_description", "default_prompt"):
        assert isinstance(face[key], str) and face[key].strip() == face[key] != "", key
    assert face["display_name"] == "Bare Agents"
    assert 20 <= len(face["short_description"]) <= 64 and not face["short_description"].endswith(".")
    assert re.findall(r"\$([a-z0-9-]+)", face["default_prompt"]) == [front(SKILL / "SKILL.md")["name"]]
    for key in ("icon_small", "icon_large"):
        if key in face:
            assert inside(SKILL, face[key]).is_file(), key
    if "brand_color" in face:
        assert re.fullmatch(r"#[0-9A-F]{6}", face["brand_color"])


def test_the_card_reader_refuses_what_it_cannot_read():
    assert card('interface:\n  display_name: "A \\"b\\""\n') == {"interface": {"display_name": 'A "b"'}}
    for bad in ('interface:\n  display_name: bare words\n', '  display_name: "no section"\n',
                'interface:\n  icons:\n    - "a list"\n', 'interface:\n  a: "1"\n  a: "2"\n'):
        try:
            card(bad)
        except (ValueError, AssertionError):
            continue
        raise AssertionError(bad)


def test_the_codex_files_are_plain_utf8_without_private_or_odd_text():
    for path in (ROOT / ".codex-plugin/plugin.json", CARD, ROOT / "docs/CODEX.md"):
        raw = path.read_bytes()
        assert not raw.startswith(b"\xef\xbb\xbf") and b"\r" not in raw and raw.endswith(b"\n"), path.name
        words = raw.decode("utf-8")
        assert "\u2014" not in words and "\t" not in words, path.name
        assert not re.search(r"/home/|/Users/|[A-Za-z]:\\\\", words), path.name


def test_the_page_says_plainly_that_codex_was_not_run():
    page = (ROOT / "docs/CODEX.md").read_text(encoding="utf-8")
    flat = " ".join(page.split())
    assert "Nobody has loaded this plugin in Codex." in flat
    assert "tests/test_codex_files.py" in flat
    version = manifest(".claude-plugin")["version"]
    assert re.findall(r"\b\d+\.\d+\.\d+\b", page) in ([], [version]), "the page names no version but the current one"
    for ref in re.findall(r"`((?:\.[a-z-]+|skills|tests|docs)/[^`\s]*)`", page):
        assert (ROOT / ref).exists(), ref


def test_the_page_says_the_workers_are_still_claude_code():
    flat = " ".join((ROOT / "docs/CODEX.md").read_text(encoding="utf-8").split())
    assert "The workers are still Claude Code." in flat and "`claude`" in flat
