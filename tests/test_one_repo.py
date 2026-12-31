"""One repository holds both plugins: the provenance record adds up, the handover contract is the same in its three
places, versions agree, no page holds an address of the earlier repositories and the hand-over manifest keeps every field. No network and no earlier clone needed."""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PLUGINS = ["prefetch", "bare-agents"]
CONTRACT = (
    "Prefetch writes files and starts no agents. Bare Agents reads those files and reaches Prefetch only by the path it is given. "
    "A packet goes in through `--packet`, `--packets-dir` or a job's `context` key. "
    "A checked workflow's `prefetch` key holds the path to Prefetch's `scripts/job_packet.py`, best given as an absolute path. "
    "An answer comes back with its receipt, a row in `results.jsonl`. "
    "A `needs_context` answer whose receipt passed can ask Prefetch for one wider packet with `--missing-from`. "
    "Either plugin can be developed and tested without the other.")
OLD = re.compile(r"Achillesfeel/Datasets-Frontier-(?:Prefetch|Bare-Agents)\b")


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def flat(words):
    return " ".join(words.split())


def record(name):
    return json.loads(text(f"docs/provenance/{name}.json"))


def section(title, start="## ", stop="## "):
    """The lines of provenance.md under one heading."""
    body = text("docs/provenance.md")
    found = re.search(rf"^{re.escape(start + title)}\n(.*?)(?=^{re.escape(stop)}|\Z)", body, re.M | re.S)
    assert found, title
    return found[1]


@pytest.mark.parametrize("name", PLUGINS)
def test_counts_equal_the_lists(name):
    data = record(name)
    counts, pulls, files = data["counts"], data["pull_requests"], data["files"]
    for key in ("commits", "pull_requests", "branches", "tags", "versions", "files"):
        assert counts[key] == len(data[key]), key
    assert counts["commits_in_combined_history"] == sum(c["in_combined_history"] for c in data["commits"])
    for state in ("open", "merged"):
        assert counts["pull_requests_" + state] == sum(p["state"] == state for p in pulls)
    for status in ("identical", "adapted", "brought", "missing"):
        assert counts["files_" + status] == sum(f["status"].lower() == status for f in files), status
    assert counts["files_missing"] == 0
    for key, field in (("commits", "sha"), ("pull_requests", "number"), ("branches", "name"), ("versions", "version"), ("files", "path")):
        assert len({row[field] for row in data[key]}) == len(data[key]), key


@pytest.mark.parametrize("name", PLUGINS)
def test_every_part_says_where_it_is(name):
    data = record(name)
    for row in data["files"]:
        assert row["status"] in {"identical", "adapted", "brought"}, row["path"]
        assert row["status"] == "identical" or row["reason"].strip(), row["path"]
        assert (ROOT / row["combined_path"]).is_file(), row["combined_path"]
    for row in data["pull_requests"] + data["versions"] + data["branches"]:
        assert row["represented_in"], row
    for row in data["pull_requests"]:
        for place in row["represented_in"]:
            assert place.startswith("git history of") or (ROOT / place.split(", version")[0]).is_file(), place


@pytest.mark.parametrize("name", PLUGINS)
def test_every_version_is_in_the_changelog(name):
    log = text(f"plugins/{name}/CHANGELOG.md")
    headings = set(re.findall(r"^## (\d+\.\d+\.\d+)(?! to)\b", log, re.M))
    for row in record(name)["versions"]:
        if row["own_heading"]:
            assert row["version"] in headings, row["version"]
        else:
            first, last = re.search(r"section (\S+) to (\S+)$", row["represented_in"]).groups()
            assert re.search(rf"^## {re.escape(first)} to {re.escape(last)}\b", log, re.M), row["version"]
            number = [tuple(int(n) for n in v.split(".")) for v in (first, row["version"], last)]
            assert number == sorted(number), row["version"]
    for row in record(name)["pull_requests"]:
        assert row["version"] in headings, row["number"]


def test_the_page_matches_the_json():
    data = [record(name) for name in PLUGINS]
    table = {line.split("|")[1].strip(): [int(n) for n in re.findall(r"\| (\d+) (?=\|)", line)]
             for line in text("docs/provenance.md").splitlines() if re.fullmatch(r"\| [A-Z][^|]* \| \d+ \| \d+ \|", line)}
    labels = {"Commits": "commits", "Commits also in this repository's history": "commits_in_combined_history",
              "Pull requests": "pull_requests", "Pull requests merged": "pull_requests_merged",
              "Pull requests open as a draft": "pull_requests_open", "Branches": "branches", "Tags": "tags",
              "Changelog versions": "versions", "Files": "files", "Files identical": "files_identical",
              "Files adapted": "files_adapted", "Files brought": "files_brought",
              "Files missing": "files_missing"}
    for label, key in labels.items():
        assert table[label] == [d["counts"][key] for d in data], label
    absent = [d["counts"]["commits"] - d["counts"]["commits_in_combined_history"] for d in data]
    assert table["Commits only in the earlier repository"] == absent
    assert f"**{sum(absent)} of the {sum(d['counts']['commits'] for d in data)} earlier commits are not in" in text("docs/provenance.md")


@pytest.mark.parametrize("name,title", [("prefetch", "Prefetch"), ("bare-agents", "Bare Agents")])
def test_the_page_names_every_part(name, title):
    data = record(name)
    files, pulls, branches = (section(f"{title} {part}", "### ", "##") for part in ("files", "pull requests", "branches"))
    for row in data["files"]:
        if row["status"] != "identical":
            assert f"| [{row['path']}](../{row['combined_path']}) | {row['status']} |" in files, row["path"]
    grouped = sum(int(n) for n in re.findall(r"^\| [^|]* \| (\d+) \|$", files, re.M))
    assert grouped == data["counts"]["files_identical"]
    assert [int(n) for n in re.findall(r"^\| (\d+) \|", pulls, re.M)] == [p["number"] for p in data["pull_requests"]]
    versions = section("Changelog versions").split(f"**{title}, ")[1].split("\n**")[0]
    assert {v["version"] for v in data["versions"]} <= set(re.findall(r"\d+\.\d+\.\d+", versions))
    for row in data["branches"]:
        assert f"| `{row['name']}` |" in branches
        assert all(f"`{c['sha'][:7]}`" in branches for c in row["commits_not_on_main"]), row["name"]


@pytest.mark.parametrize("path", ["docs/architecture.md",
                                  "plugins/prefetch/skills/datasets-frontier-prefetch/SKILL.md",
                                  "plugins/bare-agents/skills/datasets-frontier-bare-agents/SKILL.md"])
def test_the_handover_contract_is_word_for_word(path):
    assert CONTRACT in flat(text(path))


@pytest.mark.parametrize("name", PLUGINS)
def test_versions_agree(name):
    skill = f"datasets-frontier-{name}"

    def listed(path, key):
        rows = [row for row in json.loads(text(path))[key] if row["name"] == skill]
        assert len(rows) == 1, path
        return rows[0]["version"]

    found = {
        "manifest": json.loads(text(f"plugins/{name}/.claude-plugin/plugin.json"))["version"],
        "root marketplace": listed(".claude-plugin/marketplace.json", "plugins"),
        "plugin marketplace": listed(f"plugins/{name}/.claude-plugin/marketplace.json", "plugins"),
        "catalogue": listed("catalog.json", "skills"),
        "changelog": re.search(r"^## (\d+\.\d+\.\d+)", text(f"plugins/{name}/CHANGELOG.md"), re.M)[1],
        "provenance": record(name)["versions"][-1]["version"]}
    assert len(set(found.values())) == 1, found
    front = text(f"plugins/{name}/skills/{skill}/SKILL.md").split("---")[1]
    assert re.search(rf"^name: {skill}$", front, re.M)
    stated = re.search(r"^version: (\S+)$", front, re.M)
    assert stated is None or stated[1] == found["manifest"]


def test_no_page_holds_an_address_of_the_earlier_repositories():
    """Those addresses stop working once the earlier repositories are absorbed. Only the JSON manifests keep them, as
    recorded facts. The provenance page's fetch commands read the address from there."""
    pages = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts and "node_modules" not in p.parts]
    assert len(pages) > 40
    data = [ROOT / "catalog.json", *ROOT.rglob("plugin.json"), *ROOT.rglob("marketplace.json")]
    assert len(data) == 6, data
    held = []
    for path in pages + data:
        name = path.relative_to(ROOT).as_posix()
        if name.startswith("benchmarks/trials/"):
            continue  # Raw trial records, kept as they were run. One input file there quotes an address.
        words = path.read_text(encoding="utf-8")
        held += [f"{name}:{n}" for n, line in enumerate(words.splitlines(), 1) if OLD.search(line)]
    assert held == []


@pytest.mark.parametrize("name", PLUGINS)
def test_the_manifest_can_rebuild_the_record(name):
    """The JSON is the hand-over manifest for the absorption, so no field it needs may go missing."""
    data = record(name)
    for key in ("repository", "github", "counts", "commits", "pull_requests", "branches", "versions", "files",
                "files_at_other_tips", "sources", "absorption"):
        assert data[key], key
    assert "tags" in data
    sha, digest, day = re.compile(r"[0-9a-f]{40}"), re.compile(r"[0-9a-f]{64}"), re.compile(r"\d{4}-\d\d-\d\d")
    known = {c["sha"] for c in data["commits"]}
    for row in data["commits"]:
        assert sha.fullmatch(row["sha"]) and sha.fullmatch(row["tree"]) and row["subject"] and day.match(row["date"]), row
        assert set(row["parents"]) <= known, row["sha"]
        assert isinstance(row["in_combined_history"], bool) and isinstance(row["on_main"], bool), row["sha"]
    for row in data["pull_requests"]:
        assert isinstance(row["number"], int) and row["title"].strip() and row["state"] in {"merged", "open"}, row
        assert row["head_commit"] in known, row["number"]
        if row["state"] == "merged":
            assert day.match(row["merged_at"]) and row["merge_commit"] in known, row["number"]
        else:
            assert row["merged_at"] is None and row["merge_commit"] is None, row["number"]
    for row in data["branches"]:
        assert row["name"] and row["tip"] in known, row
        assert all(c["sha"] in known for c in row["commits_not_on_main"]), row["name"]
    assert sum(b["name"].startswith("publish/") and len(b["commits_not_on_main"]) for b in data["branches"]) >= 1
    tips = {b["tip"] for b in data["branches"]}
    assert data["repository"]["tip"] in tips
    assert {t["tip"] for t in data["files_at_other_tips"]} == tips - {data["repository"]["tip"]}
    for rows in [data["files"], *(t["files"] for t in data["files_at_other_tips"])]:
        assert rows
        for row in rows:
            assert row["path"] and digest.fullmatch(row["sha256"]) and sha.fullmatch(row["git_blob"]), row
    github = data["github"]
    for key in ("description", "topics", "default_branch", "visibility", "license", "created_at", "has_issues", "has_wiki",
                "issues", "pull_requests", "releases", "tags", "branch_protection"):
        assert key in github, key
    assert github["pull_requests"]["total"] == len(data["pull_requests"])
    sources = data["sources"]
    assert day.fullmatch(sources["read_on"]) and day.fullmatch(data["repository"]["recorded_on"])
    for key in ("git", "github_api", "owner_report", "not_read"):
        assert sources[key].strip(), key
    assert "owner's private archive" in data["absorption"]


def test_the_earlier_repositories_are_absorbed_not_shelved():
    """The pages say what becomes of the earlier repositories in the owner's words, and name no archive repository."""
    for path in ["docs/architecture.md", "docs/provenance.md", "plugins/prefetch/docs/HISTORY.md", "plugins/bare-agents/docs/HISTORY.md"]:
        assert "absorbed into the owner's private archive" in text(path), path
    where = text("docs/architecture.md").split("## Where the earlier repositories went")[1].split("\n## ")[0]
    for words in (where, text("docs/provenance.md"), *(json.dumps(record(n)["sources"]) + record(n)["about"] + record(n)["absorption"] for n in PLUGINS)):
        assert not re.search(r"\b(?:archived|read-only|retired|database repo|sqlite)", words, re.I)
    assert "| Follow-on step | Who starts it | Evidence it needs |" in where
