#!/usr/bin/env python3
"""Rescore a stored `claude plugin eval --json` result against the case's *current* graders.

Use it after fixing a grader, instead of paying for new runs. Regex and tool_used graders are
re-evaluated in Node (the engine `claude plugin eval` uses) against each run's kept trace
(run with --keep-temp). LLM and other grader types keep their recorded verdicts. The trace target
is approximated by the raw trace.jsonl text; verify a new grader on a known run before trusting it.

Usage: python3 -I tools/rescore.py RESULT.json [CASE]
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EVALS = os.path.join(ROOT, "plugins", "keram", "evals")

NODE = r"""
const fs = require('fs');
const jobs = JSON.parse(fs.readFileSync(0, 'utf8'));
const out = jobs.map(j => {
  const re = new RegExp(j.pattern, j.flags || '');
  if (j.kind === 'regex') return re.test(j.text);
  return j.inputs.filter(s => re.test(s)).length;
});
process.stdout.write(JSON.stringify(out));
"""


def frontmatter(path):
    text = open(path).read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta = {}
    for line in (m.group(1) if m else "").splitlines():
        kv = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if kv:
            v = kv.group(2).strip()
            if len(v) >= 2 and v[0] == v[-1] == "'":
                v = v[1:-1].replace("''", "'")
            meta[kv.group(1)] = v
    return meta


def load_trace(path):
    raw = open(path).read()
    events = [json.loads(l) for l in raw.splitlines() if l.strip()]
    last = next((e.get("result", "") for e in reversed(events) if e.get("type") == "result"), "")
    calls = {}
    for e in events:
        if e.get("type") == "assistant":
            for b in e["message"]["content"]:
                if b.get("type") == "tool_use":
                    calls.setdefault(b["name"], []).append(json.dumps(b["input"], separators=(",", ":")))
    return raw, last, calls


def main(result_path, only=None):
    data = json.load(open(result_path))
    for case in data["cases"]:
        if only and case["name"] != only:
            continue
        gdir = os.path.join(EVALS, case["name"], "graders")
        graders = {f[:-3]: frontmatter(os.path.join(gdir, f)) for f in sorted(os.listdir(gdir)) if f.endswith(".md")}
        print(f"## {case['name']}")
        rows, totals = {}, {}
        for arm, runs in case["arms"].items():
            for i, run in enumerate(runs):
                col = f"{'W' if arm == 'with' else 'O'}{i + 1}"  # O = without (plugin off)
                if not run.get("tracePath") or not os.path.exists(run["tracePath"]):
                    print(f"  {col}: trace missing (run without --keep-temp?)")
                    continue
                raw, last, calls = load_trace(run["tracePath"])
                recorded = {g["name"]: g for g in run["graders"]}
                jobs, names = [], []
                for name, g in graders.items():
                    if g.get("arm") == "with-only" and arm != "with":
                        continue
                    if g.get("type") == "regex":
                        text = last if g.get("target", "last_message") == "last_message" else raw
                        jobs.append({"kind": "regex", "pattern": g["pattern"], "flags": g.get("flags", ""), "text": text})
                        names.append(name)
                    elif g.get("type") == "tool_used":
                        jobs.append({"kind": "count", "pattern": g.get("input_match", ""), "inputs": calls.get(g["tool"], [])})
                        names.append(name)
                res = json.loads(subprocess.run(["node", "-e", NODE], input=json.dumps(jobs), capture_output=True,
                                                text=True, check=True).stdout) if jobs else []
                score = weight = 0.0
                for name, g in graders.items():
                    if g.get("arm") == "with-only" and arm != "with":
                        continue
                    if name in names:
                        r = res[names.index(name)]
                        if g["type"] == "regex":
                            ok = r if g.get("match", "contains") == "contains" else not r
                        else:
                            ok = int(g.get("min", 1)) <= r <= int(g.get("max", 10**9))
                    elif name in recorded:
                        ok = recorded[name]["passed"]
                    else:
                        ok = None
                    indicator = g.get("arm") == "with-only" or (g.get("type") == "tool_used" and g.get("tool") == "Skill")
                    rows.setdefault(name, {})[col] = "-" if ok is None else ("✓" if ok else "✗") + ("·" if indicator else "")
                    if ok is not None and not indicator:
                        w = float(g.get("weight", 1))
                        weight += w
                        score += w if ok else 0
                totals[col] = score / weight if weight else 0
        cols = sorted(totals, key=lambda c: (c[0] != "W", c))
        print(f"{'grader':30}" + "  ".join(f"{c:>3}" for c in cols))
        for name, cells in rows.items():
            print(f"{name:30}" + "  ".join(f"{cells.get(c, ''):>3}" for c in cols))
        for arm in ("W", "O"):
            vals = [v for c, v in totals.items() if c.startswith(arm)]
            if vals:
                print(f"  {'with' if arm == 'W' else 'without'}: {sum(vals) / len(vals):.2f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
