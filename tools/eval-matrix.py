"""Print a grader × run pass matrix from a `claude plugin eval --json` result.

Usage: python3 -I tools/eval-matrix.py plugins/keram/evals/results/<file>.json

W = with plugin, O = without. ✓ passed, ✗ failed, · indicator only (not scored), - grader absent in that arm,
E infrastructure error (run or judge crashed; the tool scores it as a fail, so exclude it when reading results).
"""

import json
import sys


def main(path):
    data = json.load(open(path))
    print(f"cost ${data['costUsd']:.2f} · {data['durationSeconds']}s · claude {data['claudeVersion']}\n")
    for case in data["cases"]:
        arms = case["arms"]
        agg = case["aggregates"]
        print(f"## {case['name']}  with {agg.get('score', 0):.2f}"
              + (f"  without {agg['scoreWithout']:.2f}  Δ {agg['delta']:+.2f}" if "scoreWithout" in agg else ""))
        names = []
        for runs in arms.values():
            for run in runs:
                for g in run["graders"]:
                    if g["name"] not in names:
                        names.append(g["name"])
        label = {"with": "W", "without": "O"}  # O = without (plugin off)
        header = "  ".join(f"{label.get(arm, arm[0])}{i + 1}" for arm, runs in arms.items() for i in range(len(runs)))
        print(f"{'grader':28}{header}")
        for name in names:
            cells = []
            for runs in arms.values():
                for run in runs:
                    g = next((x for x in run["graders"] if x["name"] == name), None)
                    mark = "-" if g is None else ("✓" if g["passed"] else "✗")
                    if g is not None and not g.get("scored", True):
                        mark = "·" if g["passed"] else "✗·"
                    if g is not None and g.get("explanation", "").startswith("grader threw"):
                        mark = "E"  # infrastructure failure (e.g. judge hit a limit), scored as a fail by the tool
                    if run.get("error"):
                        mark = "E"
                    cells.append(f"{mark:3}")
            print(f"{name:28}" + " ".join(cells))
        for arm, runs in arms.items():
            stats = ", ".join(f"{r['turns']}t ${r['costUsd']:.2f}" + (f" ERR {r['error']}" if r.get("error") else "") for r in runs)
            print(f"  {arm}: {stats}")
        print()


if __name__ == "__main__":
    main(sys.argv[1])
