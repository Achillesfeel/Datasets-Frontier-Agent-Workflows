"""Offline integrity and arithmetic checks for the combined study and tool map."""
import ast
from collections import Counter
import json
import math
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]


def require(test, label):
    if not test:
        raise ValueError(label)


def read(path):
    def unique(pairs):
        require(len(dict(pairs)) == len(pairs), f"Duplicate key in {path}")
        return dict(pairs)
    return json.loads((ROOT / path).read_bytes(), object_pairs_hook=unique,
                      parse_constant=lambda n: exit(f"Non-finite number {n}"))


def check_paths(obj):
    if isinstance(obj, (dict, list)):
        for v in obj.values() if isinstance(obj, dict) else obj:
            check_paths(v)
    elif isinstance(obj, str) and (
        obj.startswith(("plugins/", "benchmarks/", "docs/", ".claude-plugin/"))
        or obj in ("LICENSE", "demo.py", "CONTRIBUTING.md", "README.md", "CLAUDE.md")
    ):
        p = (ROOT / obj.split("#")[0]).resolve()
        require(p.is_relative_to(ROOT) and p.exists(), f"Missing path {obj}")


def check_catalog():
    catalog = read("catalog.json")
    check_paths(catalog)
    market = read(catalog["navigation"]["marketplace"])
    entries = {p["name"]: p for p in market["plugins"]}
    require(len(catalog["skills"]) == len(entries) == 2, "Expected the two plugins")
    tools = 0
    for s in catalog["skills"]:
        entry = entries[s["name"]]
        manifest = read(s["manifest"])
        skill = ROOT / s["path"]
        base = ROOT / entry["source"]
        require(manifest["version"] == entry["version"] == s["version"], s["name"])
        require(manifest["name"] == s["name"] and skill.is_relative_to(base), s["name"])
        require(s["name"] in skill.read_text(encoding="utf-8")[:600], s["path"])
        actual = set((skill.parent / "scripts").glob("*.py"))
        for group in ("tools", "helpers"):
            for obj in s[group]:
                path = ROOT / obj["path"]
                require(path in actual and path.name == obj["name"], obj["path"])
                actual.remove(path)
                tree = ast.parse(path.read_bytes(), str(path))
                cli = any(isinstance(n, ast.If) and "__main__" in ast.unparse(n.test)
                          for n in tree.body)
                require(cli == (group == "tools"), path.name)
                if cli:
                    require(obj["model_calls"] in catalog["discovery"]["model_calls"], path.name)
                    require(type(obj["launches_agents"]) is bool, path.name)
                    tools += 1
        require(not actual, f"Unlisted scripts {actual}")
    print(f"Catalogue   {len(entries)} skills, {tools} command-line tools")
    return catalog


def check_results(catalog):
    data = read(catalog["navigation"]["benchmarks"])
    check_paths(data)
    studies = {s["id"]: s["tables"] for s in data["studies"]}
    require(len(studies) == len(data["studies"]), "Repeated study ID")
    for s in data["studies"]:
        require(s["scope"] and s["evidence"] in data["evidence_types"], s["id"])
        for name, table in s["tables"].items():
            require(table and all(r.keys() == table[0].keys() for r in table), name)
    for question in catalog["research"]:
        require(set(question["studies"]) <= set(studies), question["id"])
    print("Dataset    ", len(studies), "studies,",
          sum(len(t) for t in studies.values()), "tables,",
          sum(len(rows) for t in studies.values() for rows in t.values()), "rows")

    reviews = studies["reviews"]["outcomes"]
    require(reviews == read("plugins/bare-agents/benchmarks/review-counts.json"), "Review data drift")
    require(len(reviews) == 288, "Missing proposal verdicts")
    orig = read("plugins/prefetch/benchmarks/observations.json")
    rows = studies["retrieval"]["repeats"]
    require(len(rows) == 9, "Retrieval repeats")
    for mode in ("keyword", "cold", "held"):
        found = [r for r in rows if r["mode"] == mode]
        for new, old in (("seconds", "seconds"), ("hits_8000", "hits_8k"), ("hits_24000", "hits_24k")):
            require([r[new] for r in found] == orig[mode][old], mode)
        require(median(r["seconds"] for r in found) == orig[mode]["median_seconds"], mode)
    require(studies["retrieval"]["setup"][0]["open_once_s"] == orig["open_seconds"], "Open time")
    graded = studies["graded"]
    for view in ("groups", "methods", "goals"):
        for r in graded[view]:
            if r["wrong"] is not None:
                require(r["passed"] + r["wrong"] + r["other_nonpass"] == r["attempts"], str(r))
        for study, runs, passed in (("blind-review", 288, 280), ("repair", 1440, 907),
                                    ("recipe", 144, 80), ("guidance", 504, 317)):
            group = [r for r in graded[view] if r["study"] == study]
            require(sum(r["passed"] for r in group) == passed and
                    sum(r["attempts"] for r in group) == runs, view + "/" + study)
    for r in graded["repeatability"]:
        require(r["trials"] == r["cells"] * 3 and
                r["passed"] == r["one"] + 2*r["two"] + 3*r["three"] and
                r["zero"] + r["mixed"] + r["three"] == r["cells"], str(r))
    for r in graded["scoring_sensitivity"]:
        require(r["passed"] + r["wrong"] == r["delivered"] == r["attempts"] - r["stopped"], str(r))
    receipts, ops = studies["receipts"], studies["operations"]
    for r in receipts["receipts"]:
        if r["population"] == "receipt":
            for key in ("rows", "failures"):
                require(r[key] == sum(x[key] for x in ops["daily_receipts"] if x["kind"] == r["kind"]), key)
    def counts(table):
        c = Counter()
        for r in table:
            c[r["outcome"]] += r["runs"]
        return c
    totals = counts(receipts["returns"])
    require(totals == counts(ops["returns_by_day"]) and sum(totals.values()) == 20019, "Return counts")
    require(sum(r["starts"] for r in ops["wave_counts"]) == 20019, "Waves")
    chain = studies["chain"]
    require(sum(r["agents"] for r in chain["tiers"]) == chain["outcome"][0]["answered"] == 54, "Chain")
    require(math.isclose(sum(r["reported_usd"] for r in chain["tiers"]), 4.92), "Chain cost")

    trial = studies["reader-trial"]
    setup = trial["setup"][0]
    require(setup["files"] == setup["source_hashes_rechecked"] == 8665, "File count")
    observations = trial["readers"]
    require(len(observations) == 7 and sum(r["method"] == "pilot" for r in observations) == 1, "Pilot")
    for method, wall, size, scores in (("fresh", 179.303, 403147499, [22, 18]),
                                       ("warm", 126.569, 59278449, [17, 16])):
        subset = [r for r in observations if r["method"] == method]
        require(sorted(r["task"] for r in subset) == [1, 2, 3], method)
        for r in subset:
            require(sum(r["operations"].values()) == r["commands"], method)
            require(all(len(r[k]) == 4 and set(r[k]) <= {0, 1, 2}
                        for k in ("reviewer_1", "reviewer_2")), "Score scale")
            if method == "fresh":
                require(r["distinct_files"] == setup["files"] and r["operations"]["build"] == 1, method)
            else:
                require(len(r["lookups"]) == r["operations"]["meaning"] and
                        all(q["vectors"] == setup["vectors"] for q in r["lookups"]), method)
        def total(key):
            return sum(r[key] for r in subset)
        grades = [sum(sum(r[k]) for r in subset) for k in ("reviewer_1", "reviewer_2")]
        require(math.isclose(total("wall_s"), wall) and total("logical_source_bytes") == size, method)
        require(grades == scores, method)
        print(f"{method:11} {wall:.3f} s   {total('helper_s'):.3f} s in helpers   {size:,} bytes   {grades}/24")
    print("Recorded values checked. No models, remote calls or new performance measurements.")


if __name__ == "__main__":
    check_results(check_catalog())
