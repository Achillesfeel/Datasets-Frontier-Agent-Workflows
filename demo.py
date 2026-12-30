"""Prepare a local example and print a plan. No agent launch, network or installation."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
BARE = ROOT / "plugins/bare-agents/skills/datasets-frontier-bare-agents"
PREFETCH = ROOT / "plugins/prefetch/skills/datasets-frontier-prefetch/scripts"


def call(script, *args):
    proc = subprocess.run(
        [sys.executable, "-I", "-B", str(script), *map(str, args)],
        capture_output=True,
        timeout=60,
        check=False,
    )
    if proc.returncode:
        raise SystemExit((proc.stderr or proc.stdout).decode(errors="replace").strip()
                         or f"{script.name} failed with exit {proc.returncode}")
    return proc.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="A new job folder outside this checkout")
    args = parser.parse_args()
    job = args.folder.resolve()
    if args.folder.is_symlink() or job.exists() or job.is_relative_to(ROOT):
        parser.error("Choose a new directory outside this checkout. Existing jobs stay intact.")
    call(BARE / "examples/prepare.py", "paging", job, "--contest", "--adversarial",
         "--prefetch", PREFETCH / "job_packet.py")

    # Both entries in the example have real faults. Keep the prompt and cited code inspectable.
    brief = job / "brief.md"
    packet = job / "evidence.md"
    brief.write_text("Explain the missing final page in pages.py:1 and skipped rows in rows.py:1.\n",
                     encoding="utf-8")
    rows = json.loads(call(PREFETCH / "packet.py", "--root", job / "src", "--brief", brief,
                           "--out", packet, "--for", "slice", "--keywords-only"))
    evidence = packet.read_text(encoding="utf-8")
    if len(rows) != 1 or rows[0].get("ok") is not True or not all(
        name in evidence for name in ("def page_count(", "def first_row(")
    ):
        raise SystemExit("Missing evidence. Inspect the job before continuing.")

    path = job / "JOB.json"
    config = json.loads(path.read_bytes())
    config["context"] = packet.name
    path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    plan = json.loads(call(BARE / "scripts/workflow.py", "plan", path))
    if plan.get("context") is not True or not plan.get("witness_check"):
        raise SystemExit("The plan did not include the evidence and the challenge check.")
    with (job / "plan.json").open("x", encoding="utf-8") as f:
        json.dump(plan, f, indent=2)
        f.write("\n")
    print("Prefetch     evidence.md includes page_count and first_row")
    print(f"Bare Agents  {plan['recipe']} with challenges | up to {plan['agents']} agents and {plan['probes']} probes")
    print(f"Plan         US${plan['ceiling_usd']:.2f} planning ceiling | no model calls made")
    print("Inspect      JOB.json and plan.json in the new folder")


if __name__ == "__main__":
    main()
