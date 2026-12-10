# AGENTS.md — Quick Notes

> Example: place this file at the **repository root** of the project.
> Design source of truth: `docs/sdd/` (constitution, spec, ui-spec, security-test, plan).

## Project Snapshot
- **Stack:** React, TypeScript, Vite, Dexie (IndexedDB), Service Worker PWA, Vitest, Playwright.
- **Architecture:** Local-only, offline-first, zero backend, Persian RTL + LTR.

## Commands
| Purpose | Command |
| :--- | :--- |
| Install | `npm ci` |
| Dev server | `npm run dev` |
| Build | `npm run build` |
| Lint / typecheck | `npm run lint && npm run typecheck` |
| Unit + integration tests | `npm test` |
| E2E | `npm run test:e2e` |

## Spec-Driven Workflow
- Implement only what exists as an `FR-`/`NFR-` entry in `docs/sdd/spec.md`; follow `docs/sdd/plan.md` milestone by milestone.
- Write the failing test first (see the TDD matrix in `plan.md`), then the code.
- If code and spec disagree, stop and ask.

## Guardrails
- Never send note content over the network; no analytics, no third-party scripts or fonts.
- No new dependencies without approval; no heavy ORMs (Dexie only).
- Use CSS Logical Properties only (`inline-start`/`inline-end`); never `left`/`right` for layout.
- Render Markdown only through the sanitizer in `src/core`; never use `dangerouslySetInnerHTML` elsewhere.
- Do not store notes in `localStorage`; `sessionStorage` is allowed only for the crash-recovery draft key.
- **Tests are locked:** never edit, delete, skip or weaken an existing test, snapshot, tolerance or coverage threshold (e.g. the 85% `src/core` gate, the axe 0-violations gate) to get green. If a test looks wrong, stop and report why; changes need explicit human approval. New tests for the current requirement are fine.
- **No fake success:** no hardcoded expected outputs, no stubbing the code under test, no disabling lint/typecheck/coverage.
- **Protected paths:** `tests/`, `**/*.spec.*`, `vitest.config.ts`, `playwright.config.ts`.

## Enforcement
- Commit failing tests first; `.claude/hooks/protect_tests.py` (PreToolUse hook) then blocks edits to committed tests. Override: `SDD_ALLOW_TEST_EDITS=1`.
- The hook covers file-edit tools only; review diffs of protected paths in CI.

## Definition of Done
- Lint, typecheck, unit/integration and e2e all pass; axe reports 0 serious/critical issues.
- Every touched requirement has a passing test listed in `plan.md`.
