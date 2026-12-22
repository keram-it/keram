#!/usr/bin/env python3
"""keram resume hook (SessionStart, after compaction): say where active Keram runs stand.

Prints a few lines per active run (workflow, stage, what the stage still needs) so a session that
just lost its context can carry on from the run state instead of guessing. Plain facts, no rules.
"""
import importlib.machinery
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(os.path.dirname(HERE), "scripts", "keram-state")


def main():
    data = json.load(sys.stdin)
    loader = importlib.machinery.SourceFileLoader("keram_state", STATE)
    spec = importlib.util.spec_from_loader("keram_state", loader)
    ks = importlib.util.module_from_spec(spec)
    loader.exec_module(ks)
    cwd = os.path.abspath(data.get("cwd") or os.getcwd())
    root = ks.resolve_root(cwd)
    gates = ks.load_gates()
    lines = []
    for run_dir in ks.all_runs(root):
        s = ks.load(run_dir)
        if s.get("status") != "active":
            continue
        open_gates = []
        for st in ks.stage_defs(s, gates):
            if st["id"] != s["stage"]:
                continue
            for g in st["exit"]:
                if ks.applies(g, s["depth"]):
                    code, msg = ks.eval_gate(s, st["id"], g, {"cwd": cwd, "tree": None})
                    if code != ks.PASS:
                        open_gates.append(msg)
        lines.append(f"- {s['run_id']} ({s['workflow']}, {s['depth']}): stage {s['stage']}"
                     + (f"; still open: {' | '.join(open_gates[:3])}" if open_gates else "; its gates are met, advance next"))
    if lines:
        print("Keram runs in progress (from run state, after compaction). Re-read the workflow's reference for the "
              "current stage before continuing; run folders are under " + os.path.relpath(os.path.join(root, "tasks"), cwd) + ":")
        print("\n".join(lines[:5]))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
