"""Tests for plugins/keram/scripts/keram-help.

Run: python3 -I tests/help/test_help.py   (stdlib only)
"""

import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PLUGIN = os.path.join(ROOT, "plugins", "keram")
SCRIPT = os.path.join(PLUGIN, "scripts", "keram-help")


def run(*args):
    return subprocess.run([sys.executable, "-I", SCRIPT, *args], capture_output=True, text=True)


def user_facing_skills():
    out = []
    for name in sorted(os.listdir(os.path.join(PLUGIN, "skills"))):
        card = os.path.join(PLUGIN, "skills", name, "card.yaml")
        text = ""
        if os.path.isfile(card):
            with open(card) as f:
                text = f.read()
        role = re.search(r"^role:\s*(\S+)", text, re.M)
        if not role or role.group(1) != "hub":
            out.append(name)
    return out


class Help(unittest.TestCase):
    def test_brief_lists_every_command_once_in_a_named_group(self):
        p = run()
        self.assertEqual(p.returncode, 0, p.stderr)
        for name in user_facing_skills():
            self.assertEqual(p.stdout.count(f"- /keram:{name}:"), 1, name)
        self.assertNotIn("## Other", p.stdout, "every command should belong to a named group")

    def test_hubs_are_hidden(self):
        p = run()
        self.assertNotIn("/keram:product:", p.stdout)
        self.assertNotIn("/keram:delivery:", p.stdout)

    def test_every_detail_page_renders(self):
        for name in user_facing_skills():
            p = run("--detail", f"keram:{name}")
            self.assertEqual(p.returncode, 0, (name, p.stderr))
            self.assertIn(f"## /keram:{name}", p.stdout)
            self.assertIn("Call: `/keram:", p.stdout)
            self.assertIn("Example: `/keram:", p.stdout, f"{name} has no example")
            self.assertIn("What it does:", p.stdout, f"{name}'s card has no purpose")

    def test_unknown_name_fails_with_the_known_list(self):
        p = run("--detail", "nope")
        self.assertEqual(p.returncode, 1)
        self.assertIn("Known:", p.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=1)
