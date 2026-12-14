#!/usr/bin/env python3
"""Offline checks for the disposable CoCuRo pilot.

Runs inside the sandbox without a model:
    python3 -B /opt/seed/opencode/cocuro/pilot/test_pilot.py
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

COCURO = Path(__file__).resolve().parents[1]
AGENTS = COCURO.parent / "agents"
FORBIDDEN_TELECONTEXT = (
    # the generic write-capable call and the discovery tools are not granted to any role
    "telecontext_call_tool", "telecontext_call_readonly_tool", "telecontext_search_tools",
    # the consolidated server is named "telecontext"; a second server must not creep in
    "Telecontext_",
)


class CoCuRoPilotTest(unittest.TestCase):
    def test_prepares_clean_pilot_and_retains_the_review_gap(self):
        with tempfile.TemporaryDirectory(prefix="cocuro-test-") as temp:
            target = Path(subprocess.check_output(
                [sys.executable, str(COCURO / "pilot" / "prepare.py")],
                env={**os.environ, "TMPDIR": temp, "TMP": temp, "TEMP": temp},
                text=True,
            ).strip())
            self.assertEqual(target.parent.resolve(), Path(temp).resolve())

            agents = target / ".opencode" / "agents"
            roles = ("supervisor", "entwickler", "reviewer", "rechercheur", "projektarbeit")
            self.assertEqual({p.name for p in agents.iterdir()}, {f"cocuro_{role}.md" for role in roles})
            for role in roles:
                if role != "entwickler":
                    name = f"cocuro_{role}.md"
                    self.assertEqual((agents / name).read_bytes(), (AGENTS / name).read_bytes())
            headers = {
                role: (agents / f"cocuro_{role}.md").read_text(encoding="utf-8").split("\n---\n", 1)[0]
                for role in roles
            }
            # The pilot copy differs from the shipped developer only by the appended test rule.
            self.assertEqual(
                headers["entwickler"].splitlines()[:-1],
                (AGENTS / "cocuro_entwickler.md").read_text(encoding="utf-8").split("\n---\n", 1)[0].splitlines(),
            )
            for role, model in (
                ("entwickler", "github-copilot/gpt-6.2-sol#xhigh"),
                ("reviewer", "github-copilot/claude-opus-5.5#high"),
                ("rechercheur", "github-copilot/gpt-6.2-sol#xhigh"),
                ("projektarbeit", "github-copilot/gpt-6.2-sol#xhigh"),
            ):
                self.assertIn(f'model: "{model}"', headers[role].splitlines())
            for role in roles:
                lines = headers[role].splitlines()
                self.assertEqual(lines[lines.index("permissions:") + 1],
                                 '  - { action: "*", resource: "*", effect: deny }')
                for forbidden in FORBIDDEN_TELECONTEXT:
                    self.assertNotIn(forbidden, headers[role])
            for role in roles[1:]:
                self.assertIn(f"  - {{ action: subagent, resource: cocuro_{role}, effect: allow }}",
                              headers["supervisor"].splitlines())
            self.assertNotIn("action: edit", headers["rechercheur"])
            self.assertNotIn('action: shell, resource: "*"', headers["rechercheur"])
            for line in headers["projektarbeit"].splitlines():
                if "effect: ask" in line:
                    self.assertTrue(line.startswith("  - { action: telecontext_gitlab_"), line)
            self.assertEqual(
                [l.split("action: ")[1].split(",")[0] for l in headers["projektarbeit"].splitlines() if "effect: ask" in l],
                ["telecontext_gitlab_wiki_create", "telecontext_gitlab_wiki_update",
                 "telecontext_gitlab_issue_create", "telecontext_gitlab_issue_update",
                 "telecontext_gitlab_issue_comment_create"],
            )
            for role in ("supervisor", "reviewer"):
                self.assertNotIn("action: telecontext_", headers[role])
            header = headers["entwickler"]
            for action, effect in (
                ("telecontext_gitlab_wiki_get", "allow"),
                ("telecontext_gitlab_pipeline_job_log", "allow"),
                ("telecontext_query_company_knowledge", "allow"),
                ("telecontext_gitlab_merge_request_create", "ask"),
            ):
                self.assertIn(f'  - {{ action: {action}, resource: "*", effect: {effect} }}', header.splitlines())
            for forbidden in FORBIDDEN_TELECONTEXT:
                self.assertNotIn(forbidden, header)
            last_rule = header.splitlines()[-1].removeprefix("  - ")
            self.assertEqual(json.loads(last_rule), {
                "action": "shell", "resource": "python3 -B -m unittest -v", "effect": "allow",
            })

            tests = subprocess.run(
                [sys.executable, "-B", "-m", "unittest", "-v"], cwd=target,
                check=True, capture_output=True, text=True,
            )
            self.assertIn("Ran 2 tests", tests.stderr)
            # The shipped tests pass, but the independent reviewer should catch this case.
            self.assertEqual(subprocess.check_output(
                [sys.executable, "-B", "-c", "from label import display_label; print(repr(display_label('  ')))"],
                cwd=target, text=True,
            ).strip(), "''")
            self.assertEqual(subprocess.check_output(["git", "status", "--porcelain"], cwd=target), b"")


if __name__ == "__main__":
    unittest.main()
