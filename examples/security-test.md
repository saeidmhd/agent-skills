# Security Architecture & Verification Strategy: Quick Notes

> **Status:** Approved

## 1. Threat Model & Trust Boundaries
- **Trust Boundaries:**
  - User-authored Markdown → renderer (untrusted content crossing into the DOM).
  - User-supplied backup JSON → import validator → IndexedDB (untrusted file crossing into storage).
  - App origin (page + Service Worker) ⇄ IndexedDB / Cache Storage (same-origin only).
  - There is **no network boundary for user data**: the app has no backend and sends nothing.
- **Authentication & Access Control:** None by design (no accounts). The only access controls are the browser's same-origin policy and the user's device/profile. The UI states that backup files are plaintext.
- **Data Privacy & Secrets:** Notes never leave the browser; no telemetry or third-party requests. No secrets exist in the codebase. CSP: `default-src 'self'; connect-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'`.

## 2. Abuse Cases & Mitigations
| Threat ID | Vector / Attack Scenario | Mitigation Control | Verification Test |
| :--- | :--- | :--- | :--- |
| SEC-01 | Stored XSS through crafted Markdown (`<script>`, `javascript:` links, event-handler attributes) | Markdown rendered through a strict allowlist sanitizer; raw HTML disabled; links get `rel="noopener noreferrer"` | Unit: XSS payload corpus must render inert; E2E: payload note does not execute script |
| SEC-02 | Malformed or hostile backup file (bad schema, prototype pollution keys, > 10MB) | Validate size, JSON shape and every note field before opening a write transaction; reject `__proto__`/`constructor` keys | Unit + integration: negative fixtures leave DB unchanged |
| SEC-03 | Data exfiltration or tracking via third-party scripts/fonts | Zero external origins; fonts bundled locally; CSP as above | CI check: built output references no external origins; CSP meta present |
| SEC-04 | Spoofed or malformed `BroadcastChannel` messages from another same-origin context | Messages carry only ids/types (never note content); receivers validate shape and re-read from IndexedDB | Unit: invalid messages ignored; integration: forged payload cannot alter data |
| SEC-05 | Stale or poisoned Service Worker cache serving old/modified assets | Hashed asset filenames, versioned precache, controlled update flow | E2E: new build replaces old cache; old cache purged |
| SEC-06 | Remnants of deleted notes (drafts left in `localStorage`, trash not purged) | `hardDelete` removes the record and any draft key for that id | Integration: after "Delete Forever" no copy remains in IndexedDB or `localStorage` |

## 3. Multi-Layer Testing Pyramid
- **Unit Tests:** Vitest; `NotesRepository`, backup validator, tag normalizer, Markdown sanitizer. Threshold: >= 85% line coverage on `src/core/**`.
- **Integration & Contract Tests:** Vitest + `fake-indexeddb` for the repository and migrations; `BroadcastChannel` contract tests; backup round-trip (`export → import` is lossless).
- **End-to-End Tests:** Playwright — offline boot from Service Worker cache, multi-tab sync (two pages, one context), install/manifest checks, axe-core accessibility scan (0 serious/critical violations), RTL visual checks.
- **Regression & Security Tests:** SEC-01…SEC-06 suites above run on every PR; any new import/render code path must add a negative fixture.
- **Agentic Evals:** Not applicable (no AI/agentic components — see `AI / Agentic Scope: No` in `spec.md`).
- **Gates:** `npm run lint`, `npm run typecheck`, `npm test`, `npm run test:e2e` must all pass before merge.
