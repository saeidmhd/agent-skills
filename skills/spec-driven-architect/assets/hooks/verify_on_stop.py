#!/usr/bin/env python3
"""Stop hook: do not let the agent declare "done" while the fast verification gate fails.

The gate is ONE shell command (e.g. `npm run lint && npm run typecheck && npm test`) stored in
`.sdd-verify-command` at the project root (first non-empty, non-# line). If the file is missing
the hook does nothing. Exit code 2 + stderr makes Claude Code keep working and see the output tail.

Safety
  * Loop guard: if the hook input has `stop_hook_active: true` (the agent already retried once
    after a block) the stop is allowed, so a broken gate can never trap a session.
  * The command lives in a file, not in the agent's control: protect_tests.py locks
    `.sdd-verify-command` once it is committed.
  * Timeout: SDD_VERIFY_TIMEOUT seconds (default 600). Only the last ~40 lines of output are shown.

Install (Claude Code): copy to .claude/hooks/verify_on_stop.py and add to .claude/settings.json:

  {
    "hooks": {
      "Stop": [
        { "hooks": [{ "type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/verify_on_stop.py" }] }
      ]
    }
  }
"""
import json
import os
import subprocess
import sys

TAIL_LINES = 40
MAX_CHARS = 4000


def read_command(root):
    path = os.path.join(root, ".sdd-verify-command")
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                return line
    return None


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    if data.get("stop_hook_active"):
        return 0
    root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()
    cmd = read_command(root)
    if not cmd:
        return 0
    try:
        timeout = int(os.environ.get("SDD_VERIFY_TIMEOUT", "600"))
    except ValueError:
        timeout = 600
    try:
        r = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        sys.stderr.write(f"Verification timed out after {timeout}s: `{cmd}`\n"
                         "Do not claim the work is done. Find out why it hangs and fix the real cause.\n")
        return 2
    if r.returncode == 0:
        return 0
    tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-TAIL_LINES:])[-MAX_CHARS:]
    sys.stderr.write(f"Verification FAILED (exit {r.returncode}): `{cmd}`\n{tail}\n\n"
                     "Fix the real cause before finishing. Do not edit tests, snapshots or thresholds to pass.\n")
    return 2


if __name__ == "__main__":
    sys.exit(main())
