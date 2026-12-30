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


def check_distribution(catalog):
    """Validate what survives when Claude receives one plugin or a copied skill."""
    import re
    from urllib.parse import unquote

    for skill in catalog["skills"]:
        plug = (ROOT / skill["manifest"]).parent.parent
        directory = (ROOT / skill["path"]).parent
        listing = read(plug / ".claude-plugin/marketplace.json")
        entry, = listing["plugins"]
        name = skill["name"]
        entrypoint = skill["claude_code"]
        require((entry["name"], entry["version"]) == (name, skill["version"]), name)
        require((plug / entry["source"]).resolve() == plug.resolve(), "Plugin-local root")
        require(entrypoint["command"] == f"/{name}:{name}", "Claude Code command")
        require(entrypoint["base"] in (directory / "SKILL.md").read_text(encoding="utf-8"),
                "Skill path substitution")
        require((plug / read(skill["manifest"])["icon"]).is_file(), "Plugin icon")
        for page in plug.rglob("*.md"):
            bound = directory if page.is_relative_to(directory) else plug
            for ref in re.findall(r"\]\(([^ )]+)\)", page.read_text(encoding="utf-8")):
                if ref.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                linked = (page.parent / unquote(ref.split("#")[0])).resolve()
                require(linked.is_relative_to(bound.resolve()) and linked.exists(),
                        f"{page.name} links outside the distributed files or to a missing file: {ref}")
        for item in skill["tools"] + skill["helpers"]:
            require((ROOT / item["path"]).resolve().is_relative_to(directory.resolve()), item["name"])
    print("Claude Code  Plugin roots, skill directories, tools and local links agree.")


def check_comparisons(studies):
    """Tie published comparisons to their denominators and to the right view."""
    g = studies["graded"]
    for row in g["methods"]:
        part = [r for r in g["groups"] if (r["study"], r["method"]) ==
                (row["study"], row["method"])]
        for key in ("attempts", "passed", "wrong", "other_nonpass"):
            if row[key] is not None:
                require(sum(r[key] for r in part) == row[key], (row["method"], key))
    jobs = g["paired_jobs"]
    require(len({j["case_rank"] for j in jobs}) == len(jobs) == 12, "Paired jobs")
    require(Counter(j["goal"] for j in jobs) == {"fix":10, "insufficient":1, "unchanged":1}, "Controls")
    for j in jobs:
        require(j["each_n"] == 60 and j["extra_passes"] == j["precise_pass"] - j["vague_pass"],
                "Matched comparison")
    require(sum(j["extra_passes"] > 0 for j in jobs) == 11, "Direction by task")
    for wording, passes in (("precise", 595), ("vague", 312)):
        require(sum(j[wording + "_pass"] for j in jobs) == passes, wording)
        for goal in ("fix", "insufficient", "unchanged"):
            part = [j for j in jobs if j["goal"] == goal]
            result, = [r for r in g["goals"] if (r["study"], r["wording"], r["goal"])
                       == ("repair", wording, goal)]
            for field, col in (("passed",wording+"_pass"), ("wrong",wording+"_wrong"), ("attempts","each_n")):
                require(result[field] == sum(j[col] for j in part), (wording, goal, field))
    for row in g["repeatability"]:
        part = [r for r in g["groups"] if r["study"] == row["study"]
                and row["method"] in ("all",r["method"]) and row["wording"] in ("both",r["wording"])]
        require(row["trials"] == sum(r["attempts"] for r in part) and
                row["passed"] == sum(r["passed"] for r in part), "Repeatability roll-up")
    for r in g["methods"]:
        if r["study"] != "recipe":
            continue
        for grading in ("recorded", "behaviour"):
            v, = [x for x in g["scoring_sensitivity"] if
                  (x["method"],x["grading"]) == (r["method"],grading)]
            delta = int(grading == "behaviour" and r["method"] in ("quick","contest"))
            require((v["passed"],v["wrong"],v["stopped"],v["attempts"]) ==
                    (r["passed"]+delta,r["wrong"]-delta,r["other_nonpass"],r["attempts"]), "Recipe score")
    for stage, invalid, wrong in (("challenge",3,1),("review",4,0)):
        records = [r for r in studies["reviews"]["outcomes"] if r["stage"] == stage]
        rejects = [r for r in records if r["label"] == "bad" and r["correct"]]
        require(len(rejects) == 68 and sum(not r["valid"] for r in records) == invalid and
                sum(r["label"] == "bad" and r["valid"] and r["alive"] for r in records) == wrong, stage)
        if stage == "challenge":
            require(all(r["trace"] and r["exact_proof"] for r in rejects), "Proof per rejection")
    trial = studies["reader-trial"]
    setup, = trial["setup"]
    require((setup["build_s"],round(setup["reopen_s"],3),setup["source_bytes"],setup["vectors"]) ==
            (382.420,2.837,100000000,90991), "Shared preparation")
    for method, clocks, calls, reads, summed in (
            ("fresh", [75.989,42.950,60.364],27,34753,17.5983575),
            ("warm", [40.418,40.419,45.732],21,4142,2.2575006)):
        group = sorted((r for r in trial["readers"] if r["method"] == method), key=lambda r:r["task"])
        require([r["wall_s"] for r in group] == clocks, "Individual clocks")
        require(sum(r["commands"] for r in group) == calls and sum(r["files_read"] for r in group) == reads,
                "Commands and logical reads")
        require(math.isclose(sum(r["helper_s"] for r in group), summed, abs_tol=1e-6), "Helper clocks")
    print("Comparisons  Task counts, scores, model verdicts and timing denominators agree.")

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
    require((len(studies), sum(len(t) for t in studies.values()),
             sum(len(rows) for t in studies.values() for rows in t.values())) ==
            (data["study_count"], data["table_count"], data["row_count"]), "Dataset size")
    require({k for q in catalog["research"] for k in q["studies"]} == set(studies), "Unmapped study")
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
    check_comparisons(studies)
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
    check_archive(studies)
    check_history(studies)
    print("Recorded values checked. No models, remote calls or new performance measurements.")


def check_history(studies):
    """Keep secondary analyses attached to the population they describe."""
    result = studies["archive-coverage"]["stage_links"][0]
    require(result["flows"] == result["flows_with_stage_receipts"] +
            result["already_passing_without_stage"] == 3917, "Receipt linkage")
    grouped = studies["outcome-cost"]
    first = grouped["agent_outcome_cost"]
    waves = grouped["wave_cost"]
    require(sum(x["runs"] for x in first) == sum(x["starts"] for x in waves) == 20019,
            "Earlier starts")
    difference = sum(x["estimated_usd"] for x in waves) - sum(x["estimated_usd"] for x in first)
    require(math.isclose(difference, .0459, abs_tol=.00001), "Review the cost discrepancy before updating")
    base = studies["graded"]
    for x in studies["repair-robustness"]["leave_one_job_out"]:
        subset = [j for j in base["paired_jobs"] if x["jobs_included"] in ("all", j["goal"])]
        delta = [j["extra_passes"] for j in subset]
        require(x["pass_difference"] == sum(delta) and len(delta) == x["jobs"] and
                x["min_remaining_pass_difference"] == sum(delta)-max(delta) and
                x["max_remaining_pass_difference"] == sum(delta)-min(delta), "Omission sensitivity")
    trade = studies["recipe-tradeoffs"]
    require(len(trade["review_cost"]) == 84 and len(trade["grade_omissions"]) == 126, "Scenario counts")
    for c in trade["review_cost"]:
        require(c["passed"] + c["wrong"] + c["stopped"] == c["attempts"] and
                c["wrong_plus_stopped"] == c["wrong"] + c["stopped"] and
                c["twice_wrong_plus_stopped"] == 2*c["wrong"] + c["stopped"], "Loss calculation")
        if c["sample"] == "all" and c["wording"] == "combined":
            original, = [r for r in base["methods"] if r["study"] == "recipe" and
                         r["method"] == c["method"]]
            require(all(c[key] == original[key] for key in ("attempts", "passed", "wrong", "reported_usd")),
                    "Original recipe")
    for x in studies["skill-sample"]["judged_loads"]:
        require(x["matched"] + x["mismatch"] + x["unclear"] == x["sampled"], "Skill sample")


def check_archive(studies):
    """Reconcile the expanded data against the existing evidence and its limits."""
    require(sum(r["attempts"] for r in studies["graded"]["methods"]) == 2376, "Graded views")
    case = studies["study"]
    for author, count in (("Sonnet", 91), ("Opus", 92)):
        pair = [r for r in case["briefs"] if r["model_or_check_drafter"] == author and
                r["method"] == "gated" and r["brief"] in ("corrected", "precise")]
        require(sum(r["correct"] for r in pair) == count and sum(r["attempts"] for r in pair) == 96
                and all(r["wrong"] == 0 for r in pair), author)
    for row in case["briefs"]:
        if row["wrong"] is not None and row["stopped"] is not None:
            require(row["correct"] + row["wrong"] + row["stopped"] == row["attempts"],
                    "Brief outcome denominator")
    paired = studies["graded"]["paired_jobs"]
    require(sum(r["extra_passes"] for r in paired) == 283, "Wording difference")
    require(sum(r["runs"] for r in studies["receipts"]["returns"] if r["outcome"] != "answered")
            == 563, "Missing replies")
    require(sum(r["flows"] for r in studies["workflows"]["workflow_groups"]) == 3917, "Workflow count")
    require(sum(r["calls"] for r in studies["operations"]["script_calls"]) == 1251, "Script mentions")
    for item in studies["workflows"]["selection"]:
        parts = [r for r in studies["workflows"]["selection_subsets"] if r["arm"] == item["arm"]]
        for field in ("attempts", "passed", "tasks"):
            require(sum(r[field] for r in parts) == item[field], "Skill selection")
    packet = studies["packet-fill"]["coverage"]
    require([(r["packet_bytes"], r["questions"], r["before_hits"], r["after_hits"]) for r in packet] ==
            [(4000, 24, 12, 13), (8000, 24, 18, 19), (24000, 24, 22, 22)], "Packet fill")
    original = read("plugins/prefetch/benchmarks/observations.json")
    for r in studies["retrieval"]["repeats"]:
        require(original[r["mode"]]["device"] == r["device"], "Device")
    require(studies["retrieval"]["setup"][0]["stopped"] == original["stopped"], "Stop status")


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--list", action="store_true", help="List study.table keys and row counts")
    modes.add_argument("--table", metavar="STUDY.TABLE", help="Print one table as JSON with its evidence scope")
    args = parser.parse_args()
    if args.list or args.table:
        data = read("benchmarks/results.json")
        for item in data["studies"]:
            for name, rows in item["tables"].items():
                key = item["id"] + "." + name
                if args.list:
                    print(f"{key}\t{len(rows)}")
                elif args.table == key:
                    result = {k: v for k, v in item.items() if k != "tables"}
                    result.update(table=name, rows=rows, overlap=data["overlap"], units=data["unit_notes"])
                    print(json.dumps(result, indent=2, allow_nan=False))
                    return
        if args.table:
            parser.error("No matching study.table. Use --list to see valid keys.")
        return
    catalog = check_catalog()
    check_distribution(catalog)
    check_results(catalog)


if __name__ == "__main__":
    main()
