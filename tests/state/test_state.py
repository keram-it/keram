"""Behaviour tests for plugins/keram/scripts/keram-state (ADR-0014).

Run: python3 -I tests/state/test_state.py   (stdlib only; needs git on PATH)

Each test runs the real script in a throwaway git repo, the way a workflow does.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SCRIPT = os.path.join(ROOT, "plugins", "keram", "scripts", "keram-state")
ANSWERS_HOOK = os.path.join(ROOT, "plugins", "keram", "hooks", "answers.py")
RESUME_HOOK = os.path.join(ROOT, "plugins", "keram", "hooks", "resume.py")
PASS, FAIL, HUMAN = 0, 1, 2


class Repo:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.state_home = os.path.join(self.dir, ".state-home")  # the hooks' per-user state, kept in the test dir
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.write("app.txt", "v1\n")
        self.git("add", ".")
        self.git("commit", "-qm", "init")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.dir, check=True, capture_output=True)

    def write(self, rel, text):
        path = os.path.join(self.dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def run(self, *args, strict=False):
        env = dict(os.environ)
        env.pop("KERAM_APPROVALS", None)
        env["XDG_STATE_HOME"] = self.state_home
        if not strict:  # most tests exercise other behaviour; Approvals tests run strict
            env["KERAM_APPROVALS"] = "trust"
        p = subprocess.run([sys.executable, "-I", SCRIPT, "--cwd", self.dir, *args],
                           capture_output=True, text=True, env=env)
        return p.returncode, p.stdout, p.stderr

    def ok(self, *args):
        code, out, err = self.run(*args)
        assert code == 0, f"{args} -> {code}\n{out}\n{err}"
        return out

    def check(self, run, *extra):
        code, out, err = self.run("check", run, *extra)
        try:
            return code, json.loads(out)
        except json.JSONDecodeError:
            return code, {"stderr": err, "stdout": out}

    def state(self, run_dir):
        with open(os.path.join(run_dir, "state.json")) as f:
            return json.load(f)


class RootResolution(unittest.TestCase):
    def test_defaults_to_agents(self):
        r = Repo()
        self.assertEqual(r.ok("root").strip(), os.path.join(r.dir, ".agents"))

    def test_maister_compat_mode(self):
        r = Repo()
        r.write(".maister/docs/INDEX.md", "# index\n")
        self.assertEqual(r.ok("root").strip(), os.path.join(r.dir, ".maister"))

    def test_agents_docs_beats_maister(self):
        r = Repo()
        r.write(".maister/docs/INDEX.md", "# index\n")
        r.write(".agents/docs/INDEX.md", "# index\n")
        self.assertEqual(r.ok("root").strip(), os.path.join(r.dir, ".agents"))

    def test_config_override(self):
        r = Repo()
        r.write(".agents/config.yml", "root: build/keram  # comment\n")
        self.assertEqual(r.ok("root").strip(), os.path.join(r.dir, "build", "keram"))


class InitAndFind(unittest.TestCase):
    def test_init_layout(self):
        r = Repo()
        code, out, err = r.run("init", "--workflow", "develop", "--slug", "login-fix", "--depth", "lightweight",
                               "--date", "2026-12-20")
        self.assertEqual(code, 0)
        # stdout is exactly the run dir, so `run=$(keram-state init ...)` works
        run_dir = out.strip()
        self.assertEqual(run_dir, os.path.join(r.dir, ".agents", "tasks", "development", "2026-12-20-login-fix"))
        self.assertEqual(err, "")  # run folders are meant to be committed (ADR-0015): nothing to warn about
        s = r.state(run_dir)
        self.assertEqual(s["stage"], "discover")
        self.assertTrue(os.path.isfile(os.path.join(run_dir, "work.md")))

    def test_warns_when_runs_are_ignored(self):
        r = Repo()
        r.write(".gitignore", ".agents/tasks/\n")
        code, _, err = r.run("init", "--workflow", "develop", "--slug", "x", "--depth", "standard")
        self.assertEqual(code, 0)
        self.assertIn("won't be kept as an audit trail", err)

    def test_init_refuses_duplicate_and_bad_input(self):
        r = Repo()
        r.ok("init", "--workflow", "develop", "--slug", "x", "--depth", "standard", "--date", "2026-12-20")
        self.assertEqual(r.run("init", "--workflow", "develop", "--slug", "x", "--depth", "standard", "--date", "2026-12-20")[0], FAIL)
        self.assertEqual(r.run("init", "--workflow", "nope", "--slug", "y", "--depth", "standard")[0], FAIL)
        self.assertEqual(r.run("init", "--workflow", "develop", "--slug", "Bad Slug", "--depth", "standard")[0], FAIL)

    def test_find_by_handle(self):
        r = Repo()
        r.ok("init", "--workflow", "create-epic", "--slug", "social-login", "--depth", "standard",
             "--source", "jira:PROJ-12=2026-12-01T10:00")
        r.ok("init", "--workflow", "develop", "--slug", "other", "--depth", "standard")
        found = json.loads(r.ok("find", "PROJ-12"))
        self.assertEqual([f["workflow"] for f in found], ["create-epic"])
        self.assertEqual(len(json.loads(r.ok("find"))), 2)

    def test_find_matches_whole_keys_only(self):
        r = Repo()
        r.ok("init", "--workflow", "develop", "--slug", "a", "--depth", "standard", "--source", "jira:PROJ-456=1")
        self.assertEqual(json.loads(r.ok("find", "PROJ-45")), [])
        self.assertEqual(len(json.loads(r.ok("find", "proj-456"))), 1)

    def test_run_ids_unique_across_types(self):
        r = Repo()
        r.ok("init", "--workflow", "create-epic", "--slug", "login", "--depth", "standard", "--date", "2026-12-20")
        code, _, err = r.run("init", "--workflow", "develop", "--slug", "login", "--depth", "standard", "--date", "2026-12-20")
        self.assertEqual(code, FAIL)
        self.assertIn("already exists", err)

    def test_relative_run_path_uses_cwd(self):
        r = Repo()
        r.ok("init", "--workflow", "develop", "--slug", "rel", "--depth", "standard", "--date", "2026-12-20")
        out = r.ok("gate", ".agents/tasks/development/2026-12-20-rel", "discover", "requirements-understood", "passed")
        self.assertIn("passed", out)

    def test_url_source_with_query_string(self):
        r = Repo()
        run_dir = r.ok("init", "--workflow", "develop", "--slug", "u", "--depth", "standard",
                       "--source", "url:https://x/doc?id=5=etag1").strip()
        src = r.state(run_dir)["sources"][0]
        self.assertEqual((src["ref"], src["fingerprint"]), ("https://x/doc?id=5", "etag1"))


_SCRATCH_STATE = tempfile.TemporaryDirectory()


def hook(script, payload, state_home=None):
    env = dict(os.environ)
    env["XDG_STATE_HOME"] = state_home or _SCRATCH_STATE.name  # never the real ~/.local/state
    return subprocess.run([sys.executable, "-I", script], input=json.dumps(payload), capture_output=True, text=True,
                          env=env)


G2 = "gate:decide.blocking-questions-resolved"
PRE_CHOICE = "If blocking questions come up, proceed with them marked"


class RequestPreChoice(unittest.TestCase):
    """ADR-0019: a G2 'proceed marked' choice written in the request that started the run counts once."""

    def setUp(self):
        self.r = Repo()

    def request(self, text):
        hook(ANSWERS_HOOK, {"hook_event_name": "UserPromptSubmit", "cwd": self.r.dir, "prompt": text}, self.r.state_home)

    def start(self):
        return self.r.ok("init", "--workflow", "create-epic", "--slug", "e", "--depth", "standard").strip()

    def from_request(self, run, quote, action=G2):
        return self.r.run("approve", run, action, "--from-request", quote, strict=True)

    def test_pre_choice_in_request_approves_g2(self):
        self.request(f"/keram:create-epic Pause subscriptions. {PRE_CHOICE} (as at G2) and show me the draft.")
        run = self.start()
        self.assertEqual(self.from_request(run, "proceed with them  MARKED")[0], PASS)
        a = self.r.state(run)["approvals"][-1]
        self.assertEqual((a["action"], a["source"], a["answer"]), (G2, "request", "proceed with them  MARKED"))

    def test_pre_choice_at_the_end_of_a_long_request(self):
        self.request("Context. " * 120 + PRE_CHOICE + ".")
        run = self.start()
        self.assertEqual(self.from_request(run, PRE_CHOICE)[0], PASS)

    def test_other_action_refused(self):
        self.request(f"Write the epic. {PRE_CHOICE}. Approve the draft and publish it.")
        run = self.start()
        code, _, err = self.from_request(run, "Approve the draft and publish it", action="approve-draft")
        self.assertEqual(code, HUMAN)
        self.assertIn("only for", err)

    def test_quote_not_in_request_refused(self):
        self.request("Write the epic for pausing subscriptions.")
        run = self.start()
        code, _, err = self.from_request(run, PRE_CHOICE)
        self.assertEqual(code, HUMAN)
        self.assertIn("not in the request", err)

    def test_unrelated_quote_refused(self):
        self.request(f"Build pause subscriptions with login. {PRE_CHOICE}.")
        run = self.start()
        self.assertEqual(self.from_request(run, "Build pause subscriptions")[0], HUMAN)

    def test_negated_pre_choice_refused(self):
        self.request("Write the epic. If blocking questions come up, don't proceed with them marked; ask me.")
        run = self.start()
        self.assertEqual(self.from_request(run, "proceed with them marked")[0], HUMAN)

    def test_broken_store_doesnt_break_init(self):
        self.request(f"Write the epic. {PRE_CHOICE}.")
        folder = os.path.join(self.r.state_home, "keram", "last-request")
        for name in os.listdir(folder):
            with open(os.path.join(folder, name), "w") as f:
                f.write("{not json")
        run = self.start()
        self.assertFalse(os.path.exists(os.path.join(run, "request.json")))

    def test_hook_keeps_the_request_silently(self):
        p = hook(ANSWERS_HOOK, {"hook_event_name": "UserPromptSubmit", "cwd": self.r.dir, "prompt": PRE_CHOICE},
                 self.r.state_home)
        self.assertEqual((p.returncode, p.stdout, p.stderr), (0, "", ""))
        self.assertEqual(len(os.listdir(os.path.join(self.r.state_home, "keram", "last-request"))), 1)
        self.assertFalse(os.path.exists(os.path.join(self.r.dir, ".agents")))

    def test_reopen_doesnt_allow_a_second_use(self):
        self.request(f"Write the epic. {PRE_CHOICE}.")
        run = self.start()
        self.assertEqual(self.from_request(run, PRE_CHOICE)[0], PASS)
        self.r.ok("reopen", run, "intake", "--reason", "scope changed")
        self.assertEqual(self.from_request(run, PRE_CHOICE)[0], HUMAN)

    def test_short_quote_refused(self):
        self.request(f"Write the epic. {PRE_CHOICE}.")
        run = self.start()
        self.assertEqual(self.from_request(run, "proceed")[0], HUMAN)

    def test_no_request_refused(self):
        run = self.start()
        code, _, err = self.from_request(run, PRE_CHOICE)
        self.assertEqual(code, HUMAN)
        self.assertIn("no request", err)

    def test_stale_request_not_copied(self):
        self.request(f"Write the epic. {PRE_CHOICE}.")
        folder = os.path.join(self.r.state_home, "keram", "last-request")
        for name in os.listdir(folder):
            path = os.path.join(folder, name)
            rec = json.load(open(path))
            rec["at"] = "2000-01-01T00:00:00.000000+00:00"
            json.dump(rec, open(path, "w"))
        run = self.start()
        self.assertFalse(os.path.exists(os.path.join(run, "request.json")))
        self.assertEqual(self.from_request(run, PRE_CHOICE)[0], HUMAN)

    def test_second_use_refused(self):
        self.request(f"Write the epic. {PRE_CHOICE}.")
        run = self.start()
        self.assertEqual(self.from_request(run, PRE_CHOICE)[0], PASS)
        code, _, err = self.from_request(run, PRE_CHOICE)
        self.assertEqual(code, HUMAN)
        self.assertIn("already", err)

    def test_request_is_not_a_plain_answer(self):
        self.request(f"Write the epic. {PRE_CHOICE}. Approve it when done.")
        run = self.start()
        self.assertEqual(self.r.run("approve", run, "approve-draft", strict=True)[0], HUMAN)
        self.assertEqual(self.r.run("approve", run, G2, strict=True)[0], HUMAN)


class Approvals(unittest.TestCase):
    """ADR-0017: an approval needs an answer the hooks recorded from the user."""

    def setUp(self):
        self.r = Repo()
        self.run = self.r.ok("init", "--workflow", "create-epic", "--slug", "e", "--depth", "standard").strip()

    def say(self, text):
        hook(ANSWERS_HOOK, {"hook_event_name": "UserPromptSubmit", "cwd": self.r.dir, "prompt": text}, self.r.state_home)

    def test_no_answer_no_approval(self):
        code, _, err = self.r.run("approve", self.run, "approve-draft", strict=True)
        self.assertEqual(code, HUMAN)
        self.assertIn("no answer from the user", err)

    def test_one_answer_authorises_one_approval(self):
        self.say("Approve, looks good")
        self.assertEqual(self.r.run("approve", self.run, "approve-draft", strict=True)[0], PASS)
        self.assertEqual(self.r.run("approve", self.run, "publish", strict=True)[0], HUMAN)
        st = self.r.state(self.run)
        self.assertEqual(st["approvals"][0]["answer"], "Approve, looks good")

    def test_refusal_is_respected(self):
        self.say("No, change the title first")
        code, _, err = self.r.run("approve", self.run, "approve-draft", strict=True)
        self.assertEqual(code, HUMAN)
        self.assertIn("refusal", err)

    def test_question_answers_count_declines_dont(self):
        hook(ANSWERS_HOOK, {"hook_event_name": "PostToolUse", "tool_name": "AskUserQuestion", "cwd": self.r.dir,
                            "tool_response": "User declined to answer questions"})
        self.assertEqual(self.r.run("approve", self.run, "approve-draft", strict=True)[0], HUMAN)
        hook(ANSWERS_HOOK, {"hook_event_name": "PostToolUse", "tool_name": "AskUserQuestion", "cwd": self.r.dir,
                            "tool_response": {"answers": {"Approve the draft?": "Approve (Recommended)"}}})
        self.assertEqual(self.r.run("approve", self.run, "approve-draft", strict=True)[0], PASS)

    def test_grant_needs_an_answer_too(self):
        self.assertEqual(self.r.run("retry", self.run, "draft-review", "--grant", strict=True)[0], HUMAN)
        self.say("yes, one more round")
        self.assertEqual(self.r.run("retry", self.run, "draft-review", "--grant", strict=True)[0], PASS)

    def test_answers_go_only_to_active_runs(self):
        self.r.ok("finish", self.run, "paused")
        self.say("approve")
        self.assertFalse(os.path.exists(os.path.join(self.run, "answers.jsonl")))

    def test_dashboard_shows_approvals_with_the_users_words(self):
        self.say("Approve, ship it")
        self.assertEqual(self.r.run("approve", self.run, "approve-draft", strict=True)[0], PASS)
        page = open(os.path.join(self.run, "dashboard.html"), encoding="utf-8").read()
        self.assertIn("Approve, ship it", page)
        self.assertIn("intake.scope-confirmed", page)

    def test_resume_hook_reports_the_stage(self):
        out = hook(RESUME_HOOK, {"hook_event_name": "SessionStart", "source": "compact", "cwd": self.r.dir}).stdout
        self.assertIn("stage intake", out)
        self.assertIn("intake.scope-confirmed: not recorded", out)


class Recall(unittest.TestCase):
    def test_recall_across_runs_and_sections(self):
        r = Repo()
        a = r.ok("init", "--workflow", "create-epic", "--slug", "pause", "--depth", "standard", "--date", "2026-12-01").strip()
        b = r.ok("init", "--workflow", "develop", "--slug", "refunds", "--depth", "standard", "--date", "2026-12-10").strip()
        with open(os.path.join(a, "work.md")) as f:
            text = f.read()
        text = text.replace("|---|---|---|---|\n", "|---|---|---|---|\n| D-1 | Partly paused periods are charged in full | no proration | user, 2026-12-01 |\n", 1)
        with open(os.path.join(a, "work.md"), "w") as f:
            f.write(text)
        with open(os.path.join(b, "work.md")) as f:
            text = f.read()
        text = text.replace("## Open questions", "## Open questions\n\n| Q-1 | NON-BLOCKING | Refund proration for annual plans? | AC-3 | open |")
        with open(os.path.join(b, "work.md"), "w") as f:
            f.write(text)
        with open(os.path.join(b, "summary.md"), "w") as f:
            f.write("# Refunds\nSupport can refund a charged period; proration is out of scope.\n")
        hits = json.loads(r.ok("recall", "proration"))
        self.assertEqual({(h["run"], h["section"]) for h in hits},
                         {("2026-12-01-pause", "Decisions"), ("2026-12-10-refunds", "Open questions"), ("2026-12-10-refunds", "Summary")})
        only = json.loads(r.ok("recall", "proration", "--section", "Decisions"))
        self.assertEqual([h["run"] for h in only], ["2026-12-01-pause"])
        self.assertEqual(json.loads(r.ok("recall", "paused", "refund")), [])  # every term must match one row

    def test_recall_skips_table_headers(self):
        r = Repo()
        run = r.ok("init", "--workflow", "create-epic", "--slug", "x", "--depth", "standard").strip()
        with open(os.path.join(run, "work.md"), "a") as f:
            f.write("\n## Epic context\n\n| System | Owner | Notes |\n|---|---|---|\n| billing | web team | one charge per period |\n")
        self.assertEqual(json.loads(r.ok("recall", "Decision")), [])
        hits = json.loads(r.ok("recall", "owner"))
        self.assertEqual(hits, [])  # the header row isn't a memory
        self.assertEqual(len(json.loads(r.ok("recall", "web team"))), 1)
        self.assertEqual(r.run("recall", "x", "--limit", "0")[0], FAIL)


class Gates(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.run_dir = self.r.ok("init", "--workflow", "develop", "--slug", "f", "--depth", "lightweight").splitlines()[0]

    def test_unrecorded_gate_fails(self):
        code, rep = self.r.check(self.run_dir)
        self.assertEqual(code, FAIL)
        self.assertIn("not recorded", " ".join(rep["gates"]))

    def test_advance_moves_on_only_after_pass(self):
        self.assertEqual(self.r.run("advance", self.run_dir)[0], FAIL)
        self.r.ok("gate", self.run_dir, "discover", "requirements-understood", "passed")
        self.r.ok("gate", self.run_dir, "discover", "blocking-questions-resolved", "passed")
        out = json.loads(self.r.ok("advance", self.run_dir))
        # lightweight skips the plan stage
        self.assertEqual(out["stage"], "implement")

    def test_reason_required(self):
        code, _, err = self.r.run("gate", self.run_dir, "implement", "lint", "not_applicable")
        self.assertEqual(code, FAIL)
        self.assertIn("needs --reason", err)

    def test_evidence_gate_needs_command_and_zero_exit(self):
        self.r.ok("gate", self.run_dir, "implement", "build", "passed")
        self.r.ok("gate", self.run_dir, "implement", "tests", "passed", "--command", "make test", "--exit-code", "1")
        self.r.ok("gate", self.run_dir, "implement", "lint", "not_applicable", "--reason", "no linter configured")
        code, rep = self.r.check(self.run_dir, "implement")
        text = " ".join(rep["gates"])
        self.assertEqual(code, FAIL)
        self.assertIn("implement.build: recorded passed, but no evidence recorded", text)
        self.assertIn("command exited 1", text)
        self.assertIn("not applicable (no linter configured)", text)

    def test_evidence_goes_stale_when_code_changes(self):
        for g in ("build", "tests", "lint"):
            self.r.ok("gate", self.run_dir, "implement", g, "passed", "--command", g, "--exit-code", "0")
        self.assertEqual(self.r.check(self.run_dir, "implement")[0], PASS)
        self.r.write("app.txt", "v2\n")
        code, rep = self.r.check(self.run_dir, "implement")
        self.assertEqual(code, FAIL)
        self.assertIn("stale", " ".join(rep["gates"]))

    def test_state_writes_do_not_make_evidence_stale(self):
        for g in ("build", "tests", "lint"):
            self.r.ok("gate", self.run_dir, "implement", g, "passed", "--command", g, "--exit-code", "0")
        self.r.ok("approve", self.run_dir, "something")  # writes state.json inside the repo
        self.assertEqual(self.r.check(self.run_dir, "implement")[0], PASS)

    def test_not_executed_needs_user_until_approved(self):
        self.r.ok("gate", self.run_dir, "implement", "build", "passed", "--command", "b", "--exit-code", "0")
        self.r.ok("gate", self.run_dir, "implement", "tests", "not_executed", "--reason", "no emulator")
        self.r.ok("gate", self.run_dir, "implement", "lint", "passed", "--command", "l", "--exit-code", "0")
        code, rep = self.r.check(self.run_dir, "implement")
        self.assertEqual(code, HUMAN)
        self.assertEqual(rep["result"], "requires_human_approval")
        self.r.ok("approve", self.run_dir, "gate:implement.tests")
        self.assertEqual(self.r.check(self.run_dir, "implement")[0], PASS)

    def test_fail_outranks_needs_user(self):
        self.r.ok("gate", self.run_dir, "implement", "build", "failed", "--reason", "compile error")
        self.r.ok("gate", self.run_dir, "implement", "tests", "blocked", "--reason", "build broken")
        self.r.ok("gate", self.run_dir, "implement", "lint", "passed", "--command", "l", "--exit-code", "0")
        self.assertEqual(self.r.check(self.run_dir, "implement")[0], FAIL)

    def test_artifact_must_exist(self):
        code, _, err = self.r.run("gate", self.run_dir, "implement", "tests", "passed", "--artifact", "missing.log")
        self.assertEqual(code, FAIL)
        self.assertIn("artifact not found", err)
        self.r.write("evidence/tests.log", "ok\n")
        self.r.ok("gate", self.run_dir, "implement", "tests", "passed", "--artifact", "evidence/tests.log")
        os.remove(os.path.join(self.r.dir, "evidence/tests.log"))
        code, rep = self.r.check(self.run_dir, "implement")
        self.assertIn("artifact not found: evidence/tests.log", " ".join(rep["gates"]))

    def test_finish_done_checks_everything(self):
        code, _, _ = self.r.run("finish", self.run_dir, "done")
        self.assertEqual(code, FAIL)
        self.assertEqual(self.r.state(self.run_dir)["status"], "active")


class AcceptanceCriteria(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.run_dir = self.r.ok("init", "--workflow", "develop", "--slug", "f", "--depth", "standard").splitlines()[0]
        self.r.ok("gate", self.run_dir, "verify", "regression", "passed", "--command", "make test", "--exit-code", "0")
        self.r.ok("gate", self.run_dir, "verify", "must-not-break", "passed", "--command", "pytest -k checkout", "--exit-code", "0")

    def test_no_criteria_fails(self):
        code, rep = self.r.check(self.run_dir, "verify")
        self.assertEqual(code, FAIL)
        self.assertIn("no acceptance criteria", " ".join(rep["gates"]))

    def test_passed_without_evidence_fails(self):
        self.r.ok("ac", self.run_dir, "add", "AC-1", "--text", "user sees error")
        self.r.ok("ac", self.run_dir, "set", "AC-1", "--status", "passed")
        code, rep = self.r.check(self.run_dir, "verify")
        self.assertEqual(code, FAIL)
        self.assertIn("AC-1 passed, but no evidence", " ".join(rep["gates"]))

    def test_gaps_need_user_then_pass(self):
        self.r.ok("ac", self.run_dir, "add", "AC-1")
        self.r.ok("ac", self.run_dir, "add", "AC-2")
        self.r.ok("ac", self.run_dir, "set", "AC-1", "--status", "passed", "--command", "pytest -k login", "--exit-code", "0")
        self.r.ok("ac", self.run_dir, "set", "AC-2", "--status", "not_executed", "--reason", "needs a real device")
        code, rep = self.r.check(self.run_dir, "verify")
        self.assertEqual(code, HUMAN)
        self.assertIn("AC-2 not_executed (needs a real device)", " ".join(rep["gates"]))
        self.r.ok("approve", self.run_dir, "ac-gaps")
        self.assertEqual(self.r.check(self.run_dir, "verify")[0], PASS)

    def test_unverified_criterion_fails(self):
        self.r.ok("ac", self.run_dir, "add", "AC-1")
        self.assertEqual(self.r.check(self.run_dir, "verify")[0], FAIL)

    def test_artifact_counts_as_evidence(self):
        # evidence files live in the run folder, which the tree fingerprint excludes
        rel = os.path.relpath(os.path.join(self.run_dir, "evidence", "login.png"), self.r.dir)
        self.r.write(rel, "png")
        self.r.ok("ac", self.run_dir, "add", "AC-1")
        self.r.ok("ac", self.run_dir, "set", "AC-1", "--status", "passed", "--artifact", rel)
        self.assertEqual(self.r.check(self.run_dir, "verify")[0], PASS)

    def test_add_records_status_and_evidence(self):
        self.r.ok("ac", self.run_dir, "add", "AC-1", "--status", "passed", "--command", "pytest", "--exit-code", "0")
        self.assertEqual(self.r.check(self.run_dir, "verify")[0], PASS)


class Coverage(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.run_dir = self.r.ok("init", "--workflow", "split-epic", "--slug", "e", "--depth", "standard").splitlines()[0]
        for p in ("E-AC-1", "E-AC-2", "E-AC-3"):
            self.r.ok("ac", self.run_dir, "add", p, "--level", "parent")
        self.r.ok("ac", self.run_dir, "add", "S1-AC-1", "--level", "child", "--parent", "E-AC-1")
        self.r.ok("approve", self.run_dir, "approve-split")
        self.r.ok("gate", self.run_dir, "split", "split-approved", "passed")

    def test_gap_detected(self):
        code, rep = self.r.check(self.run_dir, "split")
        self.assertEqual(code, FAIL)
        self.assertIn("not covered: E-AC-2, E-AC-3", " ".join(rep["gates"]))

    def test_cross_story_verification_counts(self):
        self.r.ok("ac", self.run_dir, "add", "S2-AC-1", "--level", "child", "--parent", "E-AC-2")
        self.r.ok("ac", self.run_dir, "set", "E-AC-3", "--covered-by", "cross-story:XV-1")
        self.assertEqual(self.r.check(self.run_dir, "split")[0], PASS)

    def test_approval_gate_needs_real_approval(self):
        r = Repo()
        run_dir = r.ok("init", "--workflow", "create-epic", "--slug", "e", "--depth", "standard").splitlines()[0]
        r.ok("gate", run_dir, "approve", "user-approved", "passed")
        code, rep = r.check(run_dir, "approve")
        self.assertEqual(code, FAIL)
        self.assertIn("without a user approval", " ".join(rep["gates"]))


class Ledger(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.run = self.r.ok("init", "--workflow", "address-pr-feedback", "--slug", "pr-42", "--depth", "standard").strip()

    def test_no_threads_fails(self):
        code, rep = self.r.check(self.run, "decide")
        self.assertEqual(code, FAIL)
        self.assertIn("no review threads", " ".join(rep["gates"]))

    def test_decide_needs_reasons_reply_stage_needs_changes(self):
        self.r.ok("item", self.run, "add", "T-1", "--ref", "PRRT_1", "--text", "null check")
        self.r.ok("item", self.run, "add", "T-2", "--ref", "PRRT_2", "--text", "rename")
        self.r.ok("item", self.run, "set", "T-1", "--decision", "ACCEPT", "--reason", "real NPE")
        self.r.ok("item", self.run, "set", "T-2", "--decision", "REJECT")
        code, rep = self.r.check(self.run, "decide")
        self.assertEqual(code, FAIL)
        self.assertIn("T-2 REJECT without a reason", " ".join(rep["gates"]))
        self.r.ok("item", self.run, "set", "T-2", "--reason", "name matches the domain term")
        self.assertEqual(self.r.check(self.run, "decide")[0], PASS)  # changes come later, in apply
        code, rep = self.r.check(self.run, "reply")
        self.assertIn("T-1 ACCEPT without the change", " ".join(rep["gates"]))

    def test_changed_decision_drops_approval_and_stale_fields(self):
        self.r.ok("item", self.run, "add", "T-1", "--decision", "DISCUSS", "--reason", "contract", "--escalate", "API change")
        self.r.ok("approve", self.run, "item:T-1")
        self.assertEqual(self.r.check(self.run, "decide")[0], PASS)
        self.r.ok("item", self.run, "set", "T-1", "--decision", "ACCEPT", "--escalate", "conflicts with reviewer B")
        self.assertEqual(self.r.check(self.run, "decide")[0], HUMAN)  # the new escalation needs a new approval
        self.r.ok("item", self.run, "set", "T-1", "--change", "a.py:3")
        self.r.ok("item", self.run, "set", "T-1", "--decision", "REJECT", "--reason", "not needed")
        st = self.r.state(self.run)
        self.assertNotIn("change", st["items"][0])
        self.assertNotIn("escalate", st["items"][0])

    def test_escalation_needs_user(self):
        self.r.ok("item", self.run, "add", "T-1", "--decision", "DISCUSS", "--reason", "changes the API contract",
                  "--escalate", "architecture change")
        self.assertEqual(self.r.check(self.run, "decide")[0], HUMAN)
        self.r.ok("approve", self.run, "item:T-1")
        self.assertEqual(self.r.check(self.run, "decide")[0], PASS)

    def test_replies_required_at_reply_stage(self):
        self.r.ok("item", self.run, "add", "T-1", "--decision", "ALREADY_RESOLVED", "--reason", "fixed in abc123")
        code, rep = self.r.check(self.run, "reply")
        self.assertIn("T-1 has no drafted reply", " ".join(rep["gates"]))
        rel = os.path.relpath(os.path.join(self.run, "replies", "T-1.md"), self.r.dir)
        self.r.write(rel, "Fixed in abc123.\n")
        self.r.ok("item", self.run, "set", "T-1", "--reply-file", rel)
        self.assertEqual(self.r.check(self.run, "reply")[0], PASS)

    def test_bad_decision_rejected(self):
        self.r.ok("item", self.run, "add", "T-1")
        self.assertNotEqual(self.r.run("item", self.run, "set", "T-1", "--decision", "MAYBE")[0], 0)


class BuildFlow(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.b = self.r.ok("init", "--workflow", "build", "--slug", "app", "--depth", "complex").strip()

    def confirm(self, stage, gate, action):
        self.r.ok("approve", self.b, action)
        self.r.ok("gate", self.b, stage, gate, "passed")
        self.r.ok("advance", self.b)

    def test_each_summary_needs_the_users_confirmation(self):
        self.r.ok("gate", self.b, "analyse", "product-confirmed", "passed")
        code, rep = self.r.check(self.b, "analyse")
        self.assertEqual(code, FAIL)
        self.assertIn("without a user approval for 'confirm-product'", " ".join(rep["gates"]))
        self.confirm("analyse", "product-confirmed", "confirm-product")
        self.assertEqual(self.r.state(self.b)["stage"], "scope")

    def test_reopen_supersedes_later_results_and_approvals(self):
        self.confirm("analyse", "product-confirmed", "confirm-product")
        self.confirm("scope", "scope-confirmed", "confirm-scope")
        self.r.ok("approve", self.b, "confirm-decisions")
        self.r.ok("gate", self.b, "architecture", "decisions-confirmed", "passed")
        self.confirm("architecture", "architecture-confirmed", "confirm-architecture")
        out = json.loads(self.r.ok("reopen", self.b, "architecture", "--reason", "user wants a backend after all"))
        self.assertEqual(out["superseded_stages"][0], "architecture")
        st = self.r.state(self.b)
        self.assertEqual(st["stage"], "architecture")
        self.assertEqual([a["action"] for a in st["approvals"]], ["confirm-product", "confirm-scope"])  # earlier approvals kept
        self.assertNotIn("architecture", st["gates"])
        self.assertEqual(self.r.run("advance", self.b)[0], FAIL)  # must be confirmed again

    def test_review_findings_need_decisions_then_changes(self):
        self.r.ok("item", self.b, "add", "F-1", "--text", "SQL built by string concatenation")
        self.r.ok("item", self.b, "add", "F-2", "--text", "rename helper")
        self.r.ok("item", self.b, "set", "F-1", "--decision", "FIX", "--reason", "blocker: injection")
        self.r.ok("item", self.b, "set", "F-2", "--decision", "DEFER", "--reason", "nice to have; user deferred")
        self.r.ok("gate", self.b, "review", "reviewers-ran", "passed")
        self.assertEqual(self.r.check(self.b, "review")[0], PASS)
        code, rep = self.r.check(self.b, "fix")
        self.assertIn("F-1 FIX without the change", " ".join(rep["gates"]))

    def test_design_stage_can_be_not_applicable(self):
        for g in ("direction-confirmed", "mockups-confirmed"):
            self.r.ok("gate", self.b, "design", g, "not_applicable", "--reason", "CLI tool, no UI")
        self.assertEqual(self.r.check(self.b, "design")[0], PASS)

    def test_every_slice_needs_its_own_approval(self):
        self.r.ok("ac", self.b, "add", "R-1", "--level", "parent")
        for s in ("S0", "S1", "S2"):
            self.r.ok("ac", self.b, "add", f"{s}-AC-1", "--level", "child", "--parent", "R-1")
        self.r.ok("gate", self.b, "implement", "slices-approved", "passed")
        self.r.ok("approve", self.b, "approve-slice:S0")
        self.r.ok("approve", self.b, "approve-slice:S1")
        code, rep = self.r.check(self.b, "implement")
        self.assertIn("no user approval for approve-slice:S2", " ".join(rep["gates"]))
        self.r.ok("approve", self.b, "approve-slice:S2")
        code, rep = self.r.check(self.b, "implement")
        self.assertIn("implement.slices-approved: passed (3 slices approved)", rep["gates"])

    def test_reopen_drops_slice_approvals(self):
        self.r.ok("approve", self.b, "confirm-product")
        self.r.ok("approve", self.b, "approve-slice:S1")
        self.r.ok("reopen", self.b, "implement", "--reason", "redo slice 1")
        self.assertEqual([a["action"] for a in self.r.state(self.b)["approvals"]], ["confirm-product"])

    def test_reopen_rejects_unknown_stage(self):
        self.assertEqual(self.r.run("reopen", self.b, "nope", "--reason", "x")[0], FAIL)


class RetriesAndResume(unittest.TestCase):
    def test_retry_limit_escalates(self):
        r = Repo()
        run_dir = r.ok("init", "--workflow", "develop", "--slug", "f", "--depth", "standard").splitlines()[0]
        self.assertEqual(r.run("retry", run_dir, "repair")[0], PASS)
        self.assertEqual(r.run("retry", run_dir, "repair")[0], PASS)
        self.assertEqual(r.run("retry", run_dir, "repair")[0], HUMAN)
        r.ok("gate", run_dir, "discover", "requirements-understood", "passed")
        r.ok("gate", run_dir, "discover", "blocking-questions-resolved", "passed")
        r.ok("approve", run_dir, "confirm-acs")
        r.ok("gate", run_dir, "discover", "acs-confirmed", "passed")
        code, rep = r.check(run_dir, "discover")
        self.assertEqual(code, HUMAN)
        self.assertIn("repair: 3 rounds, limit 2", " ".join(rep["gates"]))
        # the user allows one more round: the limit rises by exactly one
        r.ok("retry", run_dir, "repair", "--grant", "--note", "user: one more round")
        self.assertEqual(r.check(run_dir, "discover")[0], PASS)
        self.assertIn("extra:repair", [a["action"] for a in r.state(run_dir)["approvals"]])
        self.assertEqual(r.run("retry", run_dir, "repair")[0], HUMAN)  # round 4 > 2 + 1

    def test_review_limit_depends_on_depth(self):
        r = Repo()
        light = r.ok("init", "--workflow", "create-epic", "--slug", "l", "--depth", "lightweight").strip()
        cplx = r.ok("init", "--workflow", "create-epic", "--slug", "c", "--depth", "complex").strip()
        self.assertEqual(r.run("retry", light, "draft-review")[0], PASS)
        self.assertEqual(r.run("retry", light, "draft-review")[0], HUMAN)
        for _ in range(3):
            self.assertEqual(r.run("retry", cplx, "draft-review")[0], PASS)
        self.assertEqual(r.run("retry", cplx, "draft-review")[0], HUMAN)

    def test_g4_revise_round_is_outside_the_cap(self):
        r = Repo()
        run = r.ok("init", "--workflow", "create-issue", "--slug", "b", "--depth", "lightweight").strip()
        self.assertEqual(r.run("retry", run, "draft-review")[0], PASS)       # round 1 of 1
        r.ok("retry", run, "draft-review", "--grant", "--note", "G4 revise")  # user asked for a revision
        self.assertEqual(r.run("retry", run, "draft-review")[0], PASS)       # the revision's round
        r.ok("gate", run, "intake", "scope-confirmed", "passed")
        self.assertEqual(r.check(run, "intake")[0], PASS)                    # nothing left over the limit

    def test_develop_review_limit_is_separate(self):
        r = Repo()
        run = r.ok("init", "--workflow", "develop", "--slug", "d", "--depth", "lightweight").strip()
        self.assertEqual(r.run("retry", run, "review")[0], PASS)
        self.assertEqual(r.run("retry", run, "review")[0], PASS)  # develop keeps 2 at every depth
        self.assertEqual(r.run("retry", run, "review")[0], HUMAN)

    def test_every_depth_limit_is_complete(self):
        with open(os.path.join(ROOT, "plugins", "keram", "gates.json")) as f:
            gates = json.load(f)
        for loop, limit in gates["limits"].items():
            if isinstance(limit, dict):
                self.assertEqual(set(limit), {"lightweight", "standard", "complex"}, loop)

    def test_requirement_change_reopens_discovery(self):
        r = Repo()
        r.write("req.md", "Users can log in.\n")
        run_dir = r.ok("init", "--workflow", "develop", "--slug", "f", "--depth", "standard",
                       "--source", "text:req.md", "--source", "jira:PROJ-1=2026-12-01").splitlines()[0]
        r.ok("gate", run_dir, "discover", "requirements-understood", "passed")
        r.ok("gate", run_dir, "discover", "blocking-questions-resolved", "passed")
        r.ok("approve", run_dir, "confirm-acs")
        r.ok("gate", run_dir, "discover", "acs-confirmed", "passed")
        r.ok("advance", run_dir)
        r.ok("finish", run_dir, "paused")
        r.write("req.md", "Users can log in with Google.\n")
        out = json.loads(r.ok("resume", run_dir, "--source", "jira:PROJ-1=2026-12-01"))
        self.assertEqual(out["stage"], "discover")
        self.assertEqual([c["source"] for c in out["source_changes"]], ["text:req.md"])
        self.assertEqual(r.state(run_dir)["status"], "active")

    def test_requirement_change_supersedes_results_and_approvals(self):
        r = Repo()
        r.write("req.md", "v1\n")
        run_dir = r.ok("init", "--workflow", "create-epic", "--slug", "e", "--depth", "standard",
                       "--source", "text:req.md").strip()
        r.ok("gate", run_dir, "intake", "scope-confirmed", "passed")
        r.ok("approve", run_dir, "approve-draft")
        r.ok("ac", run_dir, "add", "AC-1", "--status", "passed", "--command", "x", "--exit-code", "0")
        r.ok("advance", run_dir)
        r.write("req.md", "v2\n")
        r.ok("resume", run_dir)
        s = r.state(run_dir)
        self.assertEqual((s["stage"], s["gates"], s["approvals"]), ("intake", {}, []))
        self.assertNotIn("status", s["acceptance_criteria"][0])
        self.assertEqual(s["superseded"][0]["approvals"][0]["action"], "approve-draft")
        self.assertEqual(r.run("advance", run_dir)[0], FAIL)  # can't walk back through on old results

    def test_source_added_after_init_detects_change(self):
        r = Repo()
        run_dir = r.ok("init", "--workflow", "develop", "--slug", "s", "--depth", "standard").strip()
        rel = os.path.relpath(os.path.join(run_dir, "input.md"), r.dir)
        r.write(rel, "v1\n")
        r.ok("source", run_dir, f"text:{rel}")
        r.ok("gate", run_dir, "discover", "requirements-understood", "passed")
        r.ok("gate", run_dir, "discover", "blocking-questions-resolved", "passed")
        r.ok("approve", run_dir, "confirm-acs")
        r.ok("gate", run_dir, "discover", "acs-confirmed", "passed")
        r.ok("advance", run_dir)
        r.write(rel, "v2\n")
        out = json.loads(r.ok("resume", run_dir))
        self.assertEqual(out["stage"], "discover")

    def test_unchecked_jira_source_is_reported(self):
        r = Repo()
        run_dir = r.ok("init", "--workflow", "develop", "--slug", "f", "--depth", "standard",
                       "--source", "jira:PROJ-1=2026-12-01").splitlines()[0]
        out = json.loads(r.ok("resume", run_dir))
        self.assertIn("not re-checked", out["source_changes"][0]["change"])

    def test_code_change_reports_stale_evidence(self):
        r = Repo()
        run_dir = r.ok("init", "--workflow", "develop", "--slug", "f", "--depth", "standard").splitlines()[0]
        r.ok("gate", run_dir, "implement", "tests", "passed", "--command", "make test", "--exit-code", "0")
        r.write("app.txt", "v2\n")
        out = json.loads(r.ok("resume", run_dir))
        self.assertEqual(out["stale_evidence"], ["implement.tests"])


class Fingerprint(unittest.TestCase):
    def test_staged_change_without_commits_makes_evidence_stale(self):
        tmp = tempfile.TemporaryDirectory()
        d = tmp.name
        subprocess.run(["git", "init", "-q"], cwd=d, check=True)
        with open(os.path.join(d, "a.txt"), "w") as f:
            f.write("1\n")
        subprocess.run(["git", "add", "a.txt"], cwd=d, check=True)

        def run(*a):
            return subprocess.run([sys.executable, "-I", SCRIPT, "--cwd", d, *a], capture_output=True, text=True)
        run_dir = run("init", "--workflow", "develop", "--slug", "f", "--depth", "lightweight").stdout.strip()
        for g in ("build", "tests", "lint"):
            run("gate", run_dir, "implement", g, "passed", "--command", g, "--exit-code", "0")
        self.assertEqual(run("check", run_dir, "implement").returncode, PASS)
        with open(os.path.join(d, "a.txt"), "w") as f:
            f.write("2\n")
        subprocess.run(["git", "add", "a.txt"], cwd=d, check=True)
        self.assertEqual(run("check", run_dir, "implement").returncode, FAIL)

    def test_outside_git_no_staleness_tracking(self):
        tmp = tempfile.TemporaryDirectory()
        p = subprocess.run([sys.executable, "-I", SCRIPT, "--cwd", tmp.name, "init", "--workflow", "develop",
                            "--slug", "f", "--depth", "standard"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=1)
