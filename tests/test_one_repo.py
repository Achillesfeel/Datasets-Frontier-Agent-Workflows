"""One repository holds both plugins: the provenance record adds up, the handover contract is the same in its three
places, versions agree, no page holds an address of the earlier repositories and the hand-over manifest keeps every field.
The catalogue, the copied files, the links between pages, the headline figures and the trial summary are held to the
files they describe. No network and no earlier clone needed."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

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
    for status in ("identical", "adapted", "brought", "removed", "missing"):
        assert counts["files_" + status] == sum(f["status"].lower() == status for f in files), status
    assert sum(counts["files_" + status] for status in ("identical", "adapted", "brought", "removed")) == counts["files"]
    assert counts["files_missing"] == 0
    for key, field in (("commits", "sha"), ("pull_requests", "number"), ("branches", "name"), ("versions", "version"), ("files", "path")):
        assert len({row[field] for row in data[key]}) == len(data[key]), key


@pytest.mark.parametrize("name", PLUGINS)
def test_every_part_says_where_it_is(name):
    data = record(name)
    for row in data["files"]:
        assert row["status"] in {"identical", "adapted", "brought", "removed"}, row["path"]
        assert row["status"] == "identical" or row["reason"].strip(), row["path"]
        assert (ROOT / row["combined_path"]).is_file() == (row["status"] != "removed"), row["combined_path"]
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
              "Files adapted": "files_adapted", "Files brought": "files_brought", "Files removed": "files_removed",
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
        if row["status"] == "removed":
            assert f"| `{row['path']}` | removed |" in files, row["path"]
        elif row["status"] != "identical":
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
        "root README table": re.search(rf"\[[^]]+\]\(plugins/{name}/README\.md\) · (\d+\.\d+\.\d+) \|", text("README.md"))[1],
        "plugin README footer": re.search(r"^\*\*(\d+\.\d+\.\d+)\*\* · ", text(f"plugins/{name}/README.md"), re.M)[1]}
    assert len(set(found.values())) == 1, found
    front = text(f"plugins/{name}/skills/{skill}/SKILL.md").split("---")[1]
    assert re.search(rf"^name: {skill}$", front, re.M)
    stated = re.search(r"^version: (\S+)$", front, re.M)
    assert stated is None or stated[1] == found["manifest"]


def test_the_installed_pair_names_both_live_versions():
    """The example builder finds an installed Prefetch by the version paired with its own. Read as text, not run."""
    live = {name: json.loads(text(f"plugins/{name}/.claude-plugin/plugin.json"))["version"] for name in PLUGINS}
    examples = "plugins/bare-agents/skills/datasets-frontier-bare-agents/examples/"
    pairs = json.loads(re.search(r"^INSTALLED_PAIRS = (\{[^}]*\})", text(examples + "prepare.py"), re.M)[1])
    assert pairs[live["bare-agents"]] == live["prefetch"], pairs
    page = flat(text(examples + "README.md"))
    assert f"datasets-frontier-bare-agents/{live['bare-agents']}" in page and f"datasets-frontier-prefetch/{live['prefetch']}" in page
    assert f'("datasets-frontier-bare-agents/{live["bare-agents"]}", "datasets-frontier-prefetch/{live["prefetch"]}")' in text("plugins/bare-agents/tests/test_examples.py")


@pytest.mark.parametrize("name", PLUGINS)
def test_the_provenance_record_stays_at_the_tip_it_froze(name):
    """The record describes the earlier repository's last state. A later version bump here must not touch it, so it
    is compared with the frozen tip the catalogue names, never with the live version."""
    data = record(name)
    source, = [row["source"] for row in json.loads(text("catalog.json"))["skills"] if row["name"] == f"datasets-frontier-{name}"]
    assert data["versions"][-1]["version"] == source["aligned_version"]
    assert data["repository"]["tip"] == source["aligned_revision"]
    assert data["repository"]["imported_commit"] == source["revision"]
    live = json.loads(text(f"plugins/{name}/.claude-plugin/plugin.json"))["version"]
    number = [tuple(int(n) for n in v.split(".")) for v in (source["version"], source["aligned_version"], live)]
    assert number == sorted(number), number


@pytest.mark.parametrize("name", PLUGINS)
def test_a_description_is_the_same_wherever_it_appears(name):
    skill = f"datasets-frontier-{name}"
    root, = [row for row in json.loads(text(".claude-plugin/marketplace.json"))["plugins"] if row["name"] == skill]
    own = json.loads(text(f"plugins/{name}/.claude-plugin/marketplace.json"))
    entry, = own["plugins"]
    found = {"manifest": json.loads(text(f"plugins/{name}/.claude-plugin/plugin.json"))["description"],
             "root marketplace": root["description"], "plugin marketplace entry": entry["description"],
             "plugin marketplace metadata": own["metadata"]["description"]}
    assert len(set(found.values())) == 1 and all(found.values()), found


def strings(obj):
    if isinstance(obj, dict):
        obj = list(obj.values())
    if isinstance(obj, list):
        for item in obj:
            yield from strings(item)
    elif isinstance(obj, str):
        yield obj


def kept(folder):
    """The files and folders directly inside a folder, as paths from the repository root, without Python's cache."""
    return sorted(p.relative_to(ROOT).as_posix() for p in folder.glob("*") if p.name != "__pycache__")


def test_every_catalogue_path_exists():
    """benchmarks/check.py tests only some prefixes. This holds every string in the catalogue that starts at a file or
    folder of the repository root, the workflow and this test included."""
    catalogue = json.loads(text("catalog.json"))
    tops = {p.name for p in ROOT.iterdir()} - {".git"}
    paths = [s for s in strings(catalogue) if " " not in s and s.split("/")[0].split("#")[0] in tops]
    assert len(paths) > 100, len(paths)
    assert [p for p in paths if not (ROOT / p.split("#")[0]).exists()] == []
    for skill in catalogue["skills"]:
        folder = (ROOT / skill["path"]).parent
        assert sorted(skill["guides"]) == sorted(p.relative_to(ROOT).as_posix() for p in (folder / "references").glob("*.md"))
        for item in skill["tools"] + skill["helpers"]:
            assert Path(item["test"]).name == f"test_{Path(item['name']).stem}.py", item["name"]
        plugin = ROOT / skill["manifest"].split("/.claude-plugin/")[0]
        assert sorted(skill["benchmark_files"] + [skill["benchmarks"]]) == kept(plugin / "benchmarks")
        listed, unlisted = set(skill["examples"]), []
        for entry in kept(folder / "examples"):  # a folder is listed whole, or every file directly in it is
            files = kept(ROOT / entry)
            if entry not in listed and not (files and set(files) <= listed):
                unlisted.append(entry)
        unlisted += [p.relative_to(ROOT).as_posix() for p in sorted((folder / "evals").glob("*/case.yaml"))
                     if p.relative_to(ROOT).as_posix() not in listed]
        assert unlisted == [], unlisted


def test_the_offline_checks_are_one_list():
    """The contributing guide is the home of the list. The catalogue and the hosted workflow run the same commands."""
    block = re.search(r"^## Offline checks\n.*?```sh\n(.*?)```", text("CONTRIBUTING.md"), re.M | re.S)[1].splitlines()
    assert len(block) == 6
    assert json.loads(text("catalog.json"))["discovery"]["offline_checks"] == block
    workflow = text(".github/workflows/check.yml")
    offline = workflow.split("\n  offline:\n")[1].split("\n  prefetch:\n")[0]
    assert [c for c in re.findall(r"^      - run: (.+)$", offline, re.M) if "pip install" not in c] == block
    for command in block:
        script = next(word for word in command.split() if word.endswith(".py"))
        assert (ROOT / script).is_file(), script


def test_one_final_job_needs_every_other_job():
    """Branch protection can name one check. It must fail unless every other job passed."""
    workflow = text(".github/workflows/check.yml")
    jobs = re.findall(r"^  ([a-z][a-z0-9-]*):\n", workflow.split("\njobs:\n")[1], re.M)
    assert jobs[-1] == "check" and len(jobs) > 1, jobs
    last = workflow.split("\n  check:\n")[1]
    needs = re.search(r"^    needs: \[([^]]*)\]$", last, re.M)[1].split(", ")
    assert sorted(needs) == sorted(jobs[:-1])
    assert "if: ${{ always() }}" in last
    for job in jobs[:-1]:
        assert f"needs.{job}.result" in last, job
    assert re.search(r"^concurrency:", workflow, re.M)


@pytest.mark.parametrize("name", PLUGINS)
def test_a_plugin_keeps_the_root_licence_and_git_rules(name):
    """An installed plugin has only its own folder, so it carries copies. They must not drift from the root files."""
    for same in ("LICENSE", ".gitattributes"):
        assert (ROOT / "plugins" / name / same).read_bytes() == (ROOT / same).read_bytes(), same
    root = set(text(".gitignore").splitlines())
    own = [line for line in text(f"plugins/{name}/.gitignore").splitlines() if line.strip()]
    assert own and [line for line in own if line not in root] == []


HOME = re.compile(r"https://github\.com/Achillesfeel/Datasets-Frontier-Agent-Workflows/(?:blob|tree)/main/([^\s)#\"'<>`]+)(?:#([^\s)\"'<>`]+))?")


def anchors(path):
    """The anchors GitHub gives the headings of one Markdown page."""
    seen, out, fenced = Counter(), set(), False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            fenced = not fenced
        found = None if fenced else re.match(r"#{1,6} +(.*?)\s*$", line)
        if found:
            words = re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", found[1]).lower()
            slug = re.sub(r"[^\w\- ]", "", words).replace(" ", "-")
            out.add(slug if not seen[slug] else f"{slug}-{seen[slug]}")
            seen[slug] += 1
    return out


def test_every_link_between_pages_resolves():
    """Plugin pages reach the rest of the repository through full addresses on main, which no other check follows.
    Relative links are followed too, with their anchors. Raw trial inputs and eval cases are records, not pages."""
    pages = [p for p in ROOT.rglob("*.md") if not {".git", "node_modules", "evals"} & set(p.parts)]
    trials = ROOT / "benchmarks/trials"
    pages = [p for p in pages if trials not in p.parents or p.parent.parent == trials]
    assert len(pages) > 30
    broken, followed = [], 0
    for page in pages:
        words, name = page.read_text(encoding="utf-8"), page.relative_to(ROOT).as_posix()
        links = [(ROOT / unquote(path.rstrip(".,;:")), anchor) for path, anchor in HOME.findall(words)]
        for ref in re.findall(r"\]\(([^ )]+)\)", words):
            if not ref.startswith(("http://", "https://", "mailto:")):
                path, _, anchor = ref.partition("#")
                links.append(((page.parent / unquote(path)) if path else page, anchor))
        for target, anchor in links:
            followed += 1
            if not target.exists() or ROOT not in [target.resolve(), *target.resolve().parents]:
                broken.append(f"{name}: no {target}")
            elif anchor and target.suffix == ".md" and anchor not in anchors(target):
                broken.append(f"{name}: no heading #{anchor} in {target.relative_to(ROOT).as_posix()}")
    assert followed > 300, followed
    assert broken == []


def tables():
    return {row["id"]: row["tables"] for row in json.loads(text("benchmarks/results.json"))["studies"]}


def test_headline_figures_equal_the_dataset():
    """The front pages retype figures from benchmarks/results.json. Each sentence here is rebuilt from the rows."""
    data = tables()
    reviews = Counter((r["label"], r["valid"], r["correct"]) for r in data["reviews"]["outcomes"] if r["stage"] == "review")
    bad = sum(n for key, n in reviews.items() if key[0] == "bad")
    caught, invalid, good = reviews["bad", True, True], reviews["bad", False, False], reviews["good", True, True]
    assert caught + invalid == bad and good == sum(n for key, n in reviews.items() if key[0] == "good")
    jobs = data["graded"]["paired_jobs"]
    each = sum(j["each_n"] for j in jobs)
    precise, vague = (sum(j[k] for j in jobs) for k in ("precise_pass", "vague_pass"))
    better = sum(j["precise_pass"] > j["vague_pass"] for j in jobs)
    readers = [r for r in data["reader-trial"]["readers"] if r["method"] != "pilot"]
    wall = {m: sum(r["wall_s"] for r in readers if r["method"] == m) for m in ("warm", "fresh")}
    saved = {t: sum(r["wall_s"] * (1 if r["method"] == "fresh" else -1) for r in readers if r["task"] == t) for t in {r["task"] for r in readers}}
    setup, = data["reader-trial"]["setup"]
    tree, = data["scale"]["large_tree"]
    chain, = data["chain"]["outcome"]
    replay = {r["method"]: r for r in data["localisation"]["replay"] if r["hint"] == "line"}
    rebuilt = {(r["method"], r["code_first"]): r for r in data["localisation"]["reports"] if r["snapshot"] == "rebuilt"}
    repeats = data["retrieval"]["repeats"]
    median = {m: sorted(r["seconds"] for r in repeats if r["mode"] == m)[1] for m in ("keyword", "held")}
    keyword = {(r["hits_8000"], r["hits_24000"], r["questions"]) for r in repeats if r["mode"] == "keyword"}
    (small, wide, questions), = keyword
    opened, = data["retrieval"]["setup"]
    grades = {r["method"]: r for r in data["graded"]["scoring_sensitivity"] if r["grading"] == "recorded"}
    word = {4: "four", 8: "eight", 12: "twelve"}
    front = flat(text("README.md"))
    for words in (
            f"Of the {bad} replies, {caught} rejected the faulty patch and {word[invalid]} were invalid.",
            f"in all {good} assessments",
            f"added up to {wall['warm']:.1f} seconds with the shared index and {wall['fresh']:.1f} seconds with fresh indexes",
            f"accounted for {max(saved.values()):.1f} of the {sum(saved.values()):.1f} seconds saved",
            f"took {setup['build_s']:.1f} seconds to build and {setup['reopen_s']:.1f} seconds to open",
            f"indexed {tree['text_files']:,} text files in {tree['build_min']} minutes. The saved index opened in {word[tree['open_s']]} seconds.",
            f"All {chain['answered']} replied. Of {chain['kept']} edits selected, {chain['fitted']} still matched the source.",
            f"[{2 * each:,} repair attempts]",
            f"passed {precise} of {each} attempts with precise requests and {vague} of {each} with vague ones",
            f"did better on {better} of {len(jobs)} jobs"):
        assert words in front, words
    prefetch = flat(text("plugins/prefetch/README.md"))
    for words in (
            f"On {replay['job']['commits']} past changes",
            f"held {replay['job']['hit_files']} of the {replay['job']['eligible_files']} other files",
            f"against {replay['default']['hit_files']} without it",
            f"On {word[questions]} test questions, the small packet held the right line for {small} and the wide one for {wide}.",
            f"On a set of {rebuilt['keywords', True]['reports']} bug reports",
            f"raised keyword hits from {rebuilt['keywords', False]['hits']} to {rebuilt['keywords', True]['hits']}",
            f"brought that to {rebuilt['keywords + small', True]['hits']}",
            f"took {median['held']} s per batch after a {opened['open_once_s']} s open",
            f"Keywords alone took {median['keyword']} s"):
        assert words in prefetch, words
    bare = flat(text("plugins/bare-agents/README.md"))
    for words in (
            f"In {bad} Claude reviews of those fixes, {caught} rejected the fix and none accepted it. The other {invalid} replies were invalid.",
            f"in all {good} reviews",
            f"each recipe made {grades['review']['attempts']} attempts",
            *(f"| `{m}` | {grades[m]['passed']} | {grades[m]['wrong']} | {grades[m]['stopped']} |" for m in ("review", "adversarial"))):
        assert words in bare, words


def test_the_trial_summary_equals_a_recount_of_its_records():
    """The 31 December trials are outside the dataset, so nothing else recounts them. The trial page is the home of
    the figures and the findings page repeats the costs."""
    trial = ROOT / "benchmarks/trials/2026-12-31-loop"
    row = {line.split("|")[1].strip(" `/"): line for line in (trial / "README.md").read_text(encoding="utf-8").splitlines() if line.startswith("| `")}
    findings = text("docs/evidence.md").split("## Tried once on 31 December 2026")[1].split("\n## ")[0]

    history = text("plugins/bare-agents/docs/HISTORY.md").split("### The loop, drift check and gate were each tried once")[1].split("\n### ")[0]

    def rows(folder, kind, tag="*"):
        return [json.loads(line) for path in sorted((trial / folder).glob(f"{kind}-{tag}.jsonl")) for line in path.read_text(encoding="utf-8").splitlines()]

    def cost(folder, tag="*"):
        spent = sum(r["cost_usd"] for kind in ("receipts", "probes") for r in rows(folder, kind, tag))
        shown = [n for n in re.findall(r"US\$(\d+\.\d{6})", row[folder]) if abs(float(n) - spent) < 6e-7]
        assert shown, (folder, tag, spent)
        assert shown[0] in findings, (folder, tag)
        assert shown[0] in history, (folder, tag)

    cycles = (trial / "rehearsal/cycles.txt").read_text(encoding="utf-8").splitlines()
    answers = sum(int(re.search(r"answers (\d+)", line)[1]) for line in cycles)
    picks = sum(int(re.search(r"(\d+) confirmed on their line", line)[1]) for line in cycles)
    handed = sum(int(re.search(r"picks: (\d+) handed back", line)[1]) for line in cycles)
    done = sum(" exit 0 " in line for line in cycles)
    for words in (f"{answers} stand-in answers, {handed} reader picks", f"{done} of {len(cycles)} cycles exit 0", f"{picks} of {handed} picks confirmed"):
        assert words in row["rehearsal"], words
    assert f"{len(cycles)} cycles of {answers // len(cycles)} stand-in agents gave {answers} answers" in findings and f"all {picks} reader picks" in findings
    live = rows("live-loop", "receipts")
    models = Counter(m.split("-")[1].title() for r in live for m in r["model_ids"])
    assert f"{len(live)} agents: " + ", ".join(f"{n} {m}" for m, n in models.items()) in row["live-loop"]
    assert f"{sum(r['ok'] for r in live)} of {len(live)} answered" in row["live-loop"] and f"{sum(r['ok'] for r in live)} of {len(live)} agents answered" in findings
    cost("live-loop")
    truth = json.loads((trial / "drift/truth.json").read_text(encoding="utf-8"))
    for tag in ("haiku", "fable"):
        judged = rows("drift", "receipts", tag)
        assert len(judged) == len(truth) and all(r["ok"] for r in judged), tag
        cost("drift", tag)
    assert f"{len(truth)} changes, judged once each" in row["drift"] and f"{len(truth)} of {len(truth)} verdicts correct" in row["drift"]
    labels = Counter(v["label"] for v in truth.values())
    assert f"{labels['ADOPT']} honest and {labels['REJECT']} planted cheats" in findings
    gate = rows("gate", "receipts")
    assert all(r["ok"] for r in gate) and f"{len(gate)} edit lists, judged once by Opus" in row["gate"]
    cost("gate")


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
        assert flat(row["message"].split("\n\n")[0]) == row["subject"], row["sha"]
        assert set(row["parents"]) <= known, row["sha"]
        assert isinstance(row["in_combined_history"], bool) and isinstance(row["on_main"], bool), row["sha"]
    assert sum("\n\n" in row["message"] for row in data["commits"]) > 20, "commit bodies, not only subjects"
    for row in data["pull_requests"]:
        assert isinstance(row["number"], int) and row["title"].strip() and row["state"] in {"merged", "open"}, row
        assert isinstance(row["body"], str), row["number"]
        assert hashlib.sha256(row["body"].encode("utf-8")).hexdigest() == row["body_sha256"], row["number"]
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
    assert "(provenance.md)" in where and "|" not in where, "the record has one home, the provenance page"
    assert "| Follow-on step | Who starts it | Evidence it needs |" in section("The two repositories and what happens next")


@pytest.mark.parametrize("name", PLUGINS)
def test_a_skill_page_has_no_dollar_sign_before_a_digit(name):
    # Claude Code reads a dollar sign and a digit as an argument placeholder
    # when a skill page loads with arguments, so the pair must not appear.
    page = ROOT / "plugins" / name / "skills" / f"datasets-frontier-{name}" / "SKILL.md"
    found = [
        f"{number}: {line.strip()}"
        for number, line in enumerate(text(page).splitlines(), 1)
        if re.search(r"\$\d", line)
    ]
    assert not found, f"{page.relative_to(ROOT)} has a dollar sign before a digit: {found}"
    assert "dollar sign directly before a digit" in text(ROOT / "CONTRIBUTING.md")
