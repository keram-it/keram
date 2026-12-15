"""Test a regex grader against runs that already happened, without new eval runs.

Rebuilds the final content of one file in every run of a case: runs the case's
scaffold in a temp dir for the starting content, then replays the agent's Write
and Edit calls from the trace stored in the result JSON. The regex is evaluated
by Node, the same JavaScript engine `claude plugin eval` uses.

Usage:
  python3 -I tools/grader-check.py RESULT.json CASE FILE PATTERN [FLAGS] [contains|not_contains]

Example:
  python3 -I tools/grader-check.py plugins/keram/evals/results/onboard-v0.json \
      onboard-maister-refresh .maister/docs/project/overview.md '^.*gradlew.*$' im not_contains
"""

import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EVALS = os.path.join(ROOT, "plugins", "keram", "evals")


def initial_content(case, rel_path):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["bash", os.path.join(EVALS, case, "scaffold.sh")], cwd=tmp, check=True,
                       capture_output=True)
        path = os.path.join(tmp, rel_path)
        return open(path).read() if os.path.exists(path) else None


def trace_of(run):
    return max((g.get("evidence", "") for g in run["graders"]), key=len)


def replay(trace, rel_path, content):
    for line in trace.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") != "assistant":
            continue
        for block in event["message"]["content"]:
            if block.get("type") != "tool_use" or block["name"] not in ("Write", "Edit"):
                continue
            args = block["input"]
            if not args.get("file_path", "").endswith("/" + rel_path):
                continue
            if block["name"] == "Write":
                content = args["content"]
            elif content is not None and args["old_string"] in content:
                count = -1 if args.get("replace_all") else 1
                content = content.replace(args["old_string"], args["new_string"], count)
    return content


def js_search(pattern, flags, text):
    script = "const [p,f,t]=JSON.parse(require('fs').readFileSync(0,'utf8'));" \
             "const m=new RegExp(p,f).exec(t);console.log(JSON.stringify(m?m[0]:null))"
    out = subprocess.run(["node", "-e", script], input=json.dumps([pattern, flags, text]),
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def main(result, case, rel_path, pattern, flags="", match="contains"):
    data = json.load(open(result))
    case_data = next(c for c in data["cases"] if c["name"] == case)
    start = initial_content(case, rel_path)
    for arm, runs in case_data["arms"].items():
        for i, run in enumerate(runs):
            label = f"{arm[0].upper() if arm == 'with' else 'O'}{i + 1}"
            if run.get("error"):
                print(f"{label}: skipped (run error)")
                continue
            trace = trace_of(run)
            if not trace:  # no trace kept (e.g. judges crashed): replaying would grade the untouched fixture
                print(f"{label}: skipped (no trace in result)")
                continue
            content = replay(trace, rel_path, start)
            if content is None:
                print(f"{label}: file absent")
                continue
            hit = js_search(pattern, flags, content)
            passed = (hit is None) if match == "not_contains" else (hit is not None)
            judges = {g["name"]: g["passed"] for g in run["graders"] if g["type"] == "llm"} if "type" in run["graders"][0] else \
                {g["name"]: g["passed"] for g in run["graders"] if g.get("judgeVotes")}
            print(f"{label}: {'PASS' if passed else 'FAIL'}  match={hit!r}  llm={judges}")


if __name__ == "__main__":
    main(*sys.argv[1:])
