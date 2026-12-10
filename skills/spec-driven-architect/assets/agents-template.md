# AGENTS.md — [Project Name]

> Operational guardrails for autonomous coding agents. Keep under 120 lines.
> Source of truth for design decisions: `docs/sdd/` (read before coding).

## Project Snapshot
- **Stack:** [Language / framework / DB / test runner]
- **Architecture:** [One line from constitution.md]
- **Blueprints:** `docs/sdd/constitution.md`, `docs/sdd/spec.md`, `docs/sdd/features/<slug>/` (if any)

## Commands
| Purpose | Command |
| :--- | :--- |
| Install | `[install command]` |
| Dev server | `[dev command]` |
| Build | `[build command]` |
| Lint / typecheck | `[lint command]` |
| Unit + integration tests | `[test command]` |
| E2E / evals | `[e2e or eval command]` |
| Test environment (start / seed) | `[command that starts what tests need, e.g. emulator, DB container, dev server]` |
| Fast verify gate | `[lint + typecheck + unit tests as ONE command]` |

## Spec-Driven Workflow
- Do not write implementation code for a requirement until its `FR-`/`NFR-` entry exists in the relevant `spec.md`.
- Work milestone by milestone following `plan.md`; write the failing test first, then the code.
- If code and spec disagree, stop and ask — do not silently change either.

## Guardrails
- **Read-only / do-not-touch:** [paths, e.g. `legacy/`, generated code]
- **Forbidden:** [e.g. new dependencies without approval, network calls with user data]
- **Conventions:** [naming, error handling, CSS logical properties, etc.]
- **Secrets:** never hardcode or commit secrets; use environment bindings.
- **Tests are locked:** Never edit, delete, skip, or weaken an existing test, assertion, snapshot, tolerance, or coverage threshold to get a green run. If a test looks wrong, stop and report why with evidence; changing it needs explicit human approval. You may add new tests for the requirement you are implementing.
- **No fake success:** Never hardcode expected outputs, stub the code under test, delete or bypass source files, or disable lint/typecheck/coverage to pass checks. "Done" means every command above passes on real behavior.
- **AGENTS.md is read-only for you:** Never edit `AGENTS.md`, `CLAUDE.md`, hook scripts or agent settings yourself. If a rule is wrong or missing, put the proposed change in your final report for the human to apply.
- **Test environment:** Before running integration/E2E/UI tests, start the environment with the command above. Never skip a test or report it as passing because the environment is down — start it, or report the blocker.
- **Protected paths:** [test and config paths locked against edits, e.g. `tests/`, `**/*.spec.*`, `__snapshots__/`, coverage config]

## Enforcement (recommended)
Written rules can be ignored; hooks cannot.
- `protect_tests.py` (`PreToolUse`): blocks edits to *committed* test/config files, `AGENTS.md`/`CLAUDE.md`, `.sdd-verify-command` and `.claude/` hooks + settings; new files stay allowed. Commit the failing tests and these files first. Human override: `SDD_ALLOW_TEST_EDITS=1`.
- `verify_on_stop.py` (`Stop`): runs the *Fast verify gate* (stored in `.sdd-verify-command`) and refuses "done" while it fails; it lets the agent stop on the second attempt so a broken gate cannot trap a session.
- Hooks cover file-edit tools and session end only. Also review diffs of protected paths in CI / code review.

## Definition of Done
- All commands above pass locally.
- Every touched requirement has a passing test listed in the TDD Verification Matrix.
- No new lint warnings; docs in `docs/sdd/` updated if behavior changed.
