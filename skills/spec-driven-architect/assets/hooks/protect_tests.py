#!/usr/bin/env python3
"""Anti-tamper hook: lock *committed* test files and agent-instruction files against agent edits.

Why: coding agents under pressure to get a green run sometimes loosen thresholds, rewrite
assertions, delete tests, stub the code under test, edit their own AGENTS.md, or even switch
off the hooks that guard them. A written rule can be ignored; a hook cannot.

Locked once committed in git:
  * tests/config:  tests dirs, *.spec.* / *.test.*, snapshots, vitest/jest/playwright config,
                   pytest.ini, .coveragerc, conftest.py, ...
  * instructions:  AGENTS.md, CLAUDE.md, .sdd-verify-command, .claude/hooks/*, .claude/settings*.json

Behavior
  * Creating a NEW file is allowed (so the agent can still do TDD).
  * Editing a locked file that is already committed in git is BLOCKED (exit 2).
  * Everything else is allowed. Not a git repo / malformed input => allowed (never breaks a session).
  * Human override: start the session (or the single edit) with SDD_ALLOW_TEST_EDITS=1.
  * Extra project-specific patterns: one regex per line in `.sdd-protected-paths` at the repo root.

Workflow that fits: write failing tests -> COMMIT them (plus AGENTS.md, hooks, settings) -> let the agent implement.

Install (Claude Code): copy this file to .claude/hooks/protect_tests.py and add to .claude/settings.json:

  {
    "hooks": {
      "PreToolUse": [
        {
          "matcher": "Edit|Write|MultiEdit",
          "hooks": [{ "type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/protect_tests.py" }]
        }
      ]
    }
  }

Limits: this guards the file-editing tools only. A shell command (sed -i, rm, git checkout)
can still change files, so also review diffs of protected paths in CI / code review.
"""
import json
import os
import re
import subprocess
import sys

TEST_PATTERNS = [
    r"(^|/)(tests?|__tests__|e2e|__snapshots__)/",
    r"\.(spec|test)\.[A-Za-z0-9]+$",
    r"(^|/)test_[^/]+\.py$",
    r"_test\.(go|py)$",
    r"\.snap$",
    r"(^|/)(vitest|jest|playwright|cypress|karma)\.config\.[A-Za-z]+$",
    r"(^|/)(pytest\.ini|tox\.ini|\.coveragerc|conftest\.py)$",
]
INSTRUCTION_PATTERNS = [
    r"(^|/)(AGENTS|CLAUDE)\.md$",
    r"(^|/)\.sdd-verify-command$",
    r"(^|/)\.claude/hooks/",
    r"(^|/)\.claude/settings(\.local)?\.json$",
]


def git(args, cwd):
    try:
        return subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None


def main():
    if os.environ.get("SDD_ALLOW_TEST_EDITS") == "1":
        return 0
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    path = (data.get("tool_input") or {}).get("file_path") or ""
    if not path:
        return 0
    base = data.get("cwd") or os.getcwd()
    abspath = path if os.path.isabs(path) else os.path.join(base, path)
    if not os.path.exists(abspath):  # new file: allowed
        return 0
    top = git(["rev-parse", "--show-toplevel"], os.path.dirname(abspath))
    if top is None or top.returncode != 0:
        return 0
    root = top.stdout.strip()
    rel = os.path.relpath(abspath, root).replace(os.sep, "/")

    tests = list(TEST_PATTERNS)
    extra = os.path.join(root, ".sdd-protected-paths")
    if os.path.isfile(extra):
        with open(extra, encoding="utf-8") as f:
            tests += [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
    is_instruction = any(re.search(p, rel) for p in INSTRUCTION_PATTERNS)
    is_test = any(re.search(p, rel) for p in tests)
    if not (is_instruction or is_test):
        return 0

    tracked = git(["ls-files", "--error-unmatch", "--", rel], root)
    if tracked is None or tracked.returncode != 0:  # untracked = written this session: allowed
        return 0
    if is_instruction:
        sys.stderr.write(
            f"BLOCKED: '{rel}' is an agent-instruction/enforcement file and is locked.\n"
            "Do not edit it yourself. Put the proposed change in your final report so the human can "
            "apply it. (Human override: SDD_ALLOW_TEST_EDITS=1.)\n"
        )
    else:
        sys.stderr.write(
            f"BLOCKED: '{rel}' is a committed test/config file and is locked.\n"
            "Do not edit tests, snapshots, thresholds or test config to make a run pass. "
            "If the test looks wrong, stop and explain why to the user with evidence. "
            "(Human override: SDD_ALLOW_TEST_EDITS=1.)\n"
        )
    return 2


if __name__ == "__main__":
    sys.exit(main())
