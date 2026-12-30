#!/usr/bin/env python3
"""keram answers hook: record what the user said, so approvals can be bound to it (ADR-0017).

Runs on UserPromptSubmit (the user's typed message) and PostToolUse/AskUserQuestion (the user's
picked answers). Appends one line per answer to `answers.jsonl` in every active Keram run of the
project, and keeps the latest typed prompt per project for `keram-state init` (ADR-0019). Only the harness calls this hook, so the model can't forge an answer; `keram-state approve`
consumes these records. Never blocks and never prints: any problem is swallowed.
"""
import datetime
import importlib.machinery
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(os.path.dirname(HERE), "scripts", "keram-state")
MAX_TEXT = 500
MAX_REQUEST = 20000  # a pre-choice often comes at the end of a long request


def load_state_module():
    loader = importlib.machinery.SourceFileLoader("keram_state", STATE)
    spec = importlib.util.spec_from_loader("keram_state", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def answer_from(data):
    """(source, text) for a person's answer, or None when nobody answered."""
    event = data.get("hook_event_name")
    if event == "UserPromptSubmit":
        text = (data.get("prompt") or "").strip()
        return ("prompt", text) if text else None
    if event == "PostToolUse" and data.get("tool_name") == "AskUserQuestion":
        resp = data.get("tool_response")
        if isinstance(resp, dict):
            answers = resp.get("answers") or {}
            if isinstance(answers, dict) and any(str(v).strip() for v in answers.values()):
                return ("question", "; ".join(f"{k} → {v}" for k, v in answers.items()))
            text = json.dumps(resp, ensure_ascii=False)
        else:
            text = str(resp or "")
        low = text.lower()
        if not text.strip() or "declined" in low or "not available" in low or "no answer" in low:
            return None
        return ("question", text)
    return None


def main():
    data = json.load(sys.stdin)
    found = answer_from(data)
    if not found:
        return
    source, text = found
    ks = load_state_module()
    root = ks.resolve_root(os.path.abspath(data.get("cwd") or os.getcwd()))
    at = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="microseconds")
    line = json.dumps({"at": at, "source": source, "text": text[:MAX_TEXT]}, ensure_ascii=False)
    if source == "prompt":  # the request that may start a run; init copies it (ADR-0019)
        try:
            store = ks.request_store(root)
            os.makedirs(os.path.dirname(store), exist_ok=True)
            with open(store, "w", encoding="utf-8") as f:
                json.dump({"at": at, "text": text[:MAX_REQUEST]}, f, ensure_ascii=False)
        except Exception:
            pass
    for run_dir in ks.all_runs(root):
        try:
            if ks.load(run_dir).get("status") != "active":
                continue
            with open(os.path.join(run_dir, "answers.jsonl"), "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except Exception:
            continue


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
