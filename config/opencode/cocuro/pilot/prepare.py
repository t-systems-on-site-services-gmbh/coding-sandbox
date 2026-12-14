#!/usr/bin/env python3
"""Create a fresh, disposable Git repo for the CoCuRo pilot (run inside the sandbox)."""

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
TEST_COMMAND = "python3 -B -m unittest -v"


def prepare(target: Path) -> None:
    config_dir = target / ".opencode"
    agents = config_dir / "agents"
    shutil.copytree(SOURCE.parents[1] / "agents", agents)
    # Put the exact test command after the shell ask rule in the pilot copy.
    # In V2, JSON config can be merged before the Markdown permission rules.
    developer = agents / "cocuro_entwickler.md"
    frontmatter, separator, prompt = developer.read_text(encoding="utf-8").partition("\n---\n")
    if not frontmatter.startswith("---\n") or not separator:
        raise ValueError(f"Expected Markdown frontmatter in {developer}")
    rule = {"action": "shell", "resource": TEST_COMMAND, "effect": "allow"}
    developer.write_text(frontmatter + "\n  - " + json.dumps(rule) + separator + prompt, encoding="utf-8")
    for name in ("label.py", "test_label.py"):
        shutil.copyfile(SOURCE / name, target / name)

    subprocess.run(["git", "init", "-q"], cwd=target, check=True)
    hooks = target / ".git" / "cocuro-empty-hooks"
    hooks.mkdir()
    subprocess.run(["git", "add", "--", ".opencode", "label.py", "test_label.py"], cwd=target, check=True)
    subprocess.run(
        [
            "git", "-c", "user.name=CoCuRo Pilot", "-c", "user.email=pilot@example.invalid",
            "-c", "commit.gpgsign=false", "-c", f"core.hooksPath={hooks}",
            "commit", "-q", "-m", "Prepare CoCuRo pilot baseline",
        ],
        cwd=target,
        check=True,
    )


if __name__ == "__main__":
    target = Path(tempfile.mkdtemp(prefix="cocuro-opencode-pilot-"))
    prepare(target)
    print(target)
