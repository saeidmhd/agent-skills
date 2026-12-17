# Agent Skills — Spec-Driven & UI/UX Architecture Suite

A modular collection of interactive **Agent Skills** designed for AI coding agents (**Claude Code**, **Google Antigravity**, **Codex**, and any [skills.sh](https://skills.sh)-compatible harness).

These skills enforce a disciplined **"No Code Before Spec"** engineering workflow—supporting both **Greenfield (new projects)** and **Brownfield (existing codebases & feature additions)**—guiding you step-by-step through system architecture, agentic AI workflows, threat modeling, testing strategies, and UI/UX design systems before writing implementation code.

```mermaid
flowchart LR
    Idea(["💡 Idea"]) --> Spec["📐 Spec Files"]
    Spec -->|If UI| UI["🎨 ui-spec.md"]
    Spec -->|Validated| Code(["🚀 Code"])
    UI -->|Validated| Code
```

## Demo

![Interactive SDD Interview Demo](./assets/demo.gif)

## Quick Installation

Install all skills in your current project:
```bash
npx skills add saeidmhd/agent-skills
```

Or install globally across all repositories:
```bash
npx skills add saeidmhd/agent-skills -g
```

Install an individual skill:
```bash
npx skills add saeidmhd/agent-skills --skill spec-driven-architect
npx skills add saeidmhd/agent-skills --skill ui-ux-architect
```

## Available Skills

### 1. `spec-driven-architect`
An interactive, multi-stage **Software & Agentic Systems Architect** with automatic **Greenfield / Brownfield detection**:
- **Greenfield Mode (New Projects):** Generates validated blueprints in `docs/sdd/`.
- **Brownfield Mode (Existing Codebases):** Auto-scans manifests (`package.json`, `pubspec.yaml`, `build.gradle`, `pyproject.toml`, etc.) to infer the stack without redundant questions, drafts baseline `constitution.md` if missing, and isolates new feature specs under `docs/sdd/features/<feature-slug>/`.

Blueprints produced:
1. **`constitution.md`** — Core architectural principles, macro-topology, approved tech stack, and strict exclusions.
2. **`spec.md`** — Functional requirements with `Given/When/Then` Acceptance Criteria, data models, API contracts, and edge cases.
3. **`agent-arch.md`** — *(Conditional — AI/Agentic projects)* Multi-agent topology, MCP tools, Human-in-the-Loop (HITL) gates, memory/RAG, and eval metrics.
4. **`security-test.md`** — Threat modeling (STRIDE / OWASP Top 10 for Web & LLMs), abuse-case mitigations, and multi-layer testing pyramid.
5. **`plan.md`** — Phased delivery milestones, directory structure, and TDD verification matrix.
6. **`AGENTS.md`** — Lightweight (<120 lines) operational guardrails and CLI commands for autonomous coding agents. Written to the **repository root**, where Codex and other harnesses load it automatically. Claude Code does too when there is no `CLAUDE.md`; otherwise the skill adds an `@AGENTS.md` import. An existing `AGENTS.md` is updated (a `Spec-Driven Workflow` section between `<!-- sdd:start -->` / `<!-- sdd:end -->`), never overwritten.

### 2. `ui-ux-architect`
An interactive **Product Design & Frontend UI/UX Architect** that locks down visual systems and interaction states inside `docs/sdd/ui-spec.md` (or `docs/sdd/features/<feature-slug>/ui-spec.md` for brownfield features):
- **Brownfield Theme Awareness:** Scans existing design tokens, CSS/SCSS variables, or theme configs before asking questions.
- **Design Tokens & Theming:** Semantic color tokens, typography scales, Light/Dark modes, and native **RTL / Bidirectional** layout readiness.
- **Information Architecture & Wireframes:** Route maps, responsive breakpoints, and structural ASCII wireframes.
- **Mandatory 4-State Coverage:** Explicit `Loading`, `Empty`, `Error`, and `Offline` definitions for every screen.
- **Accessibility (WCAG 2.1 AA):** Contrast ratios, minimum touch targets (`44x44px`), keyboard navigation, and reduced-motion rules.

## Example Output

See [`examples/`](./examples/) for a real-world blueprint suite generated for **Quick Notes** (a local-only, offline-first Persian RTL/LTR PWA built with React, TypeScript, Vite, and IndexedDB):
- [`examples/constitution.md`](./examples/constitution.md) — Core architectural principles, client-only stack, privacy rules, and forbidden patterns.
- [`examples/spec.md`](./examples/spec.md) — IndexedDB data models (`Note`, `BackupEnvelopeV1`), `NotesRepository` & `BroadcastChannel` contracts, `Given/When/Then` acceptance criteria (`FR-01`–`FR-08`, `NFR-01`), and failure modes.
- [`examples/security-test.md`](./examples/security-test.md) — STRIDE-style abuse cases `SEC-01`–`SEC-06` (Markdown XSS, hostile backup files, CSP, cross-tab messages, SW cache) mapped to concrete tests and CI gates.
- [`examples/plan.md`](./examples/plan.md) — Four vertical-slice milestones and a TDD matrix that traces every `FR-xx`/`NFR-01` to a test file.
- [`examples/AGENTS.md`](./examples/AGENTS.md) — Root-level agent guardrails for the project (commands, forbidden patterns, definition of done).
- [`examples/ui-spec.md`](./examples/ui-spec.md) — Warm Paper/Charcoal Light & Dark tokens, Persian RTL & `dir="auto"` typography (`Vazirmatn`), Desktop/Mobile ASCII wireframes, all 4 UI states, and WCAG 2.1 AA specs.

## Validation & Development
Each skill ships a validator. Run it with a path relative to the **skill directory** (the folder containing `SKILL.md`), from your project root:
```bash
python3 <skill-dir>/scripts/validate_sdd.py docs/sdd            # or docs/sdd/features/<slug>
python3 <skill-dir>/scripts/validate_ui_spec.py docs/sdd/ui-spec.md
```
What the validators enforce:
- **SDD:** no unfilled `[placeholders]` or TODO/TBD; a valid `System Type:` (constitution) and `AI / Agentic Scope:` (spec), which decide whether `agent-arch.md` is required; **every** `FR-`/`NFR-` has its own Given/When/Then and appears in the TDD Verification Matrix of `plan.md`; required section headings; `AGENTS.md` at the repo root and under 120 lines (only the delimited section for a pre-existing file). Warns about unapproved `Draft` blueprints and a `CLAUDE.md` that does not import `AGENTS.md`.
- **UI:** no placeholders; required section headings; each screen has a labelled, non-empty Loading / Empty / Error / Offline definition; warnings for low contrast against `surface-canvas` (4.5:1 for `text-*` and `status-*`, 3:1 for other tokens), unreadable token tables, missing wireframes and `Draft` status.

Section headings, field labels and state names must stay in English; body text can be in any language.

Run the validator test-suite (no dependencies):
```bash
python3 -m unittest discover -s tests -v
```

## License
Apache-2.0
