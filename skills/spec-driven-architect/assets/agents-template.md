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

## Spec-Driven Workflow
- Do not write implementation code for a requirement until its `FR-`/`NFR-` entry exists in the relevant `spec.md`.
- Work milestone by milestone following `plan.md`; write the failing test first, then the code.
- If code and spec disagree, stop and ask — do not silently change either.

## Guardrails
- **Read-only / do-not-touch:** [paths, e.g. `legacy/`, generated code]
- **Forbidden:** [e.g. new dependencies without approval, network calls with user data]
- **Conventions:** [naming, error handling, CSS logical properties, etc.]
- **Secrets:** never hardcode or commit secrets; use environment bindings.

## Definition of Done
- All commands above pass locally.
- Every touched requirement has a passing test listed in the TDD Verification Matrix.
- No new lint warnings; docs in `docs/sdd/` updated if behavior changed.
