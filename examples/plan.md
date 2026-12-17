# Implementation Plan: Quick Notes

> **Status:** Approved

## 1. Directory Structure / Affected Modules
```text
src/
├── core/            # NotesRepository, backup validator, sanitizer, sync channel
├── features/
│   ├── notes/       # list, editor, search/tags, pinning
│   ├── trash/
│   └── backup/
├── shared/          # AppButton, OfflineStatusBadge, tokens.css
└── sw/              # Service Worker + precache manifest
tests/
├── unit/
├── integration/
└── e2e/
```

## 2. Phased Milestones & Rollout
### Milestone 1: Foundation & Security Baseline
- [ ] Scaffold Vite + React + TypeScript; configure Vitest, Playwright, lint and typecheck in CI.
- [ ] Add CSP, self-hosted Vazirmatn, design tokens (Light/Dark) and RTL logical-property conventions.
- [ ] Implement Dexie schema `v1` and `NotesRepository` (`upsert`, `softDelete`, `restore`, `hardDelete`) with tests first.

### Milestone 2: Core Note Experience
- [ ] FR-01 capture + debounced auto-save with flush on `visibilitychange`/`pagehide`.
- [ ] FR-02 search and tag filtering; FR-03 pinning with stable sort.
- [ ] FR-04 sanitized Markdown + interactive checklists, including the SEC-01 XSS corpus.

### Milestone 3: Trash, Backup & Multi-Tab
- [ ] FR-05 Trash, restore and "Delete Forever" confirmation.
- [ ] FR-06 export + validated import (merge/replace), including SEC-02 negative fixtures.
- [ ] FR-07 `BroadcastChannel` sync with LWW conflict handling and SEC-04 tests.

### Milestone 4: PWA, Performance & Accessibility Hardening
- [ ] FR-08 Service Worker precache, install manifest, offline badge (SEC-05).
- [ ] NFR-01 performance budget with a 2,000-note fixture; bundle < 200KB gzipped.
- [ ] axe-core pass, keyboard-only walkthrough, RTL/LTR visual QA.

## 3. TDD Verification Matrix
| Requirement ID | Test Type | Test File Path | Status |
| :--- | :--- | :--- | :--- |
| FR-01 | Unit + E2E | `tests/unit/autosave.spec.ts`, `tests/e2e/capture-offline.spec.ts` | Pending |
| FR-02 | Unit | `tests/unit/search-filter.spec.ts` | Pending |
| FR-03 | Unit + Integration | `tests/integration/pinning.spec.ts` | Pending |
| FR-04 | Unit + Security | `tests/unit/markdown-sanitizer.spec.ts` | Pending |
| FR-05 | Integration | `tests/integration/trash-lifecycle.spec.ts` | Pending |
| FR-06 | Integration + Security | `tests/integration/backup-roundtrip.spec.ts`, `tests/integration/backup-negative.spec.ts` | Pending |
| FR-07 | Integration + E2E | `tests/integration/broadcast-contract.spec.ts`, `tests/e2e/multi-tab.spec.ts` | Pending |
| FR-08 | E2E | `tests/e2e/offline-boot.spec.ts` | Pending |
| NFR-01 | E2E (perf) | `tests/e2e/perf-budget.spec.ts` | Pending |
