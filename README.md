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
6. **`AGENTS.md`** — Lightweight (<120 lines) operational guardrails and CLI commands for autonomous coding agents.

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
- [`examples/ui-spec.md`](./examples/ui-spec.md) — Warm Paper/Charcoal Light & Dark tokens, Persian RTL & `dir="auto"` typography (`Vazirmatn`), Desktop/Mobile ASCII wireframes, all 4 UI states, and WCAG 2.1 AA specs.

## License
Apache-2.0
