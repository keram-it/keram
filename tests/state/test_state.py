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
PASS, FAIL, HUMAN = 0, 1, 2


class Repo:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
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

    def run(self, *args):
        p = subprocess.run([sys.executable, "-I", SCRIPT, "--cwd", self.dir, *args],
                           capture_output=True, text=True)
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
    def test_init_layout_and_gitignore_note(self):
        r = Repo()
        out = r.ok("init", "--workflow", "develop", "--slug", "login-fix", "--depth", "lightweight",
                   "--date", "2026-12-20")
        run_dir = out.splitlines()[0]
        self.assertEqual(run_dir, os.path.join(r.dir, ".agents", "tasks", "development", "2026-12-20-login-fix"))
        self.assertIn("not gitignored", out)
        s = r.state(run_dir)
        self.assertEqual(s["stage"], "discover")
        self.assertTrue(os.path.isfile(os.path.join(run_dir, "work.md")))

    def test_no_note_when_ignored(self):
        r = Repo()
        r.write(".gitignore", ".agents/tasks/\n")
        out = r.ok("init", "--workflow", "develop", "--slug", "x", "--depth", "standard")
        self.assertNotIn("not gitignored", out)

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

    def test_finish_done_checks_everything(self):
        code, _, _ = self.r.run("finish", self.run_dir, "done")
        self.assertEqual(code, FAIL)
        self.assertEqual(self.r.state(self.run_dir)["status"], "active")


class AcceptanceCriteria(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.run_dir = self.r.ok("init", "--workflow", "develop", "--slug", "f", "--depth", "standard").splitlines()[0]
        self.r.ok("gate", self.run_dir, "verify", "regression", "passed", "--command", "make test", "--exit-code", "0")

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
        self.r.ok("ac", self.run_dir, "add", "AC-1")
        self.r.ok("ac", self.run_dir, "set", "AC-1", "--status", "passed", "--artifact", "evidence/login.png")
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


class RetriesAndResume(unittest.TestCase):
    def test_retry_limit_escalates(self):
        r = Repo()
        run_dir = r.ok("init", "--workflow", "develop", "--slug", "f", "--depth", "standard").splitlines()[0]
        self.assertEqual(r.run("retry", run_dir, "repair")[0], PASS)
        self.assertEqual(r.run("retry", run_dir, "repair")[0], PASS)
        self.assertEqual(r.run("retry", run_dir, "repair")[0], HUMAN)
        r.ok("gate", run_dir, "discover", "requirements-understood", "passed")
        r.ok("gate", run_dir, "discover", "blocking-questions-resolved", "passed")
        code, rep = r.check(run_dir, "discover")
        self.assertEqual(code, HUMAN)
        self.assertIn("repair: 3 rounds, limit 2", " ".join(rep["gates"]))

    def test_requirement_change_reopens_discovery(self):
        r = Repo()
        r.write("req.md", "Users can log in.\n")
        run_dir = r.ok("init", "--workflow", "develop", "--slug", "f", "--depth", "standard",
                       "--source", "text:req.md", "--source", "jira:PROJ-1=2026-12-01").splitlines()[0]
        r.ok("gate", run_dir, "discover", "requirements-understood", "passed")
        r.ok("gate", run_dir, "discover", "blocking-questions-resolved", "passed")
        r.ok("advance", run_dir)
        r.ok("finish", run_dir, "paused")
        r.write("req.md", "Users can log in with Google.\n")
        out = json.loads(r.ok("resume", run_dir, "--source", "jira:PROJ-1=2026-12-01"))
        self.assertEqual(out["stage"], "discover")
        self.assertEqual([c["source"] for c in out["source_changes"]], ["text:req.md"])
        self.assertEqual(r.state(run_dir)["status"], "active")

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


if __name__ == "__main__":
    unittest.main(verbosity=1)
