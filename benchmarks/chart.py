"""Render the reader comparison into a static GitHub chart, without external packages."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "benchmarks/results.json").read_bytes())
trial = next(s["tables"] for s in data["studies"] if s["id"] == "reader-trial")
arms = ["fresh", "warm"]
colours = ["#ffaf70", "#72e6ca"]
out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 532" role="img">',
       '<title>Time and blind grades for three code reading tasks</title>',
       '<rect width="960" height="532" rx="24" fill="#0a192c"/>',
       '<g font-family="Segoe UI,Helvetica,Arial,sans-serif" fill="#f1f7ff">']


def label(x, y, s, size=19, colour="#ecf4ff", weight=500, anchor="start"):
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" '
               f'font-weight="{weight}" text-anchor="{anchor}">{s}</text>')


label(38, 45, "100 MB   /   8,665 files   /   Three paired tasks", 20, "#8cdbff", 600)
label(38, 91, "Reader time and blind review", 36, weight=700)
for i, s in enumerate(["Fresh index per reader", "Shared warm index"]):
    x = 40 + 282*i
    out.append(f'<rect x="{x}" y="121" width="17" height="17" rx="4" fill="{colours[i]}"/>')
    label(x+27, 136, s, colour=colours[i])
label(908, 136, "Two grades, each /8", 18, "#bdcfe3", anchor="end")
for task, title in enumerate(["Audio playback", "Frequency bands", "Frame timing"], 1):
    y = 196 + (task - 1)*96
    out.append(f'<path d="M38 {y-35}H922" stroke="#283f58"/>')
    label(38, y+19, title, 21, weight=600)
    for i, mode in enumerate(arms):
        row, = [r for r in trial["readers"] if r["task"] == task and r["method"] == mode]
        at = y + i*34
        seconds = row["wall_s"]
        out.append(f'<rect x="242" y="{at-15}" width="{seconds*5:.2f}" height="16" rx="4" fill="{colours[i]}"/>')
        label(253+seconds*5, at, f"{seconds:.2f} s", 18, colours[i], 600)
        for j in (1, 2):
            label(773 + j*52, at, sum(row[f"reviewer_{j}"]), 21, colours[i], 700, "middle")
setup = trial["setup"][0]
label(38, 473, f'Warm setup is separate. Build {setup["build_s"]:.2f} s once, then open in {setup["reopen_s"]:.2f} s.', 19, "#c7d9ec")
label(38, 505, "Each reader chose its own queries. One run per task and method.", 18, "#a3bdd8")
out.append("</g></svg>")
svg = "\n".join(out)+"\n"
target = ROOT / "docs/assets/reader-results.svg"
if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        target.write_text(svg, encoding="utf-8", newline="\n")
    elif target.read_text(encoding="utf-8") != svg:
        raise SystemExit("Chart differs. Review results and regenerate with --write.")
    else:
        print("Chart matches reader observations and grades.")
