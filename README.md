# Agent Skills — Spec-Driven & UI/UX Architecture Suite

[![tests](https://github.com/saeidmhd/agent-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/saeidmhd/agent-skills/actions/workflows/tests.yml)
[![skills.sh](https://skills.sh/b/saeidmhd/agent-skills)](https://skills.sh/saeidmhd/agent-skills)

**AI coding agents don't fail because they can't write code. They fail because they start too early.**

A modular collection of interactive **Agent Skills** designed for AI coding agents (**Claude Code**, **Google Antigravity**, **Codex**, and any [skills.sh](https://skills.sh)-compatible harness).

These skills guide your agent through a **"No Code Before Spec"** engineering workflow—supporting both **Greenfield (new projects)** and **Brownfield (existing codebases & feature additions)**, step by step through system architecture, agentic AI workflows, threat modeling, testing strategies, and UI/UX design systems before writing implementation code.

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

## Usage

**Requirements:** Node.js (for `npx`) and Python 3 (for the validators).

After installing, open your agent in your project and ask, for example:

- *"Use spec-driven-architect to plan a habit tracker app."*
- *"Use spec-driven-architect to add CSV export to this project."*
- *"Use ui-ux-architect to design the settings screen."*

The agent asks a few questions, writes one document at a time, and waits for your approval.

## When to use it

**A good fit**
- A new project or a sizeable feature where requirements are still fuzzy. The interview forces decisions about error states, offline behavior and security early.
- Work shared between several agents or people. `spec.md` and `AGENTS.md` become shared memory, so the next agent does not have to guess.
- Existing codebases where you want new work to follow documented constraints instead of whatever the agent infers.

**Probably not worth it**
- Small changes and bug fixes. Six documents and step-by-step approval are overkill for a ten-line change.
- Throwaway prototypes, or projects whose requirements change daily. The documents go stale quickly.

**Know the limits**
- The skills are instructions. An agent can still ignore them; nothing physically blocks it from writing code early.
- The validators check document structure, not whether your decisions are good. A vague requirement can still pass.
- Tests are traced to requirements, but the skills do not run a test-first (TDD) loop or execute the Given/When/Then scenarios.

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
6. **`AGENTS.md`** — Short (<120 lines) guardrails and CLI commands for coding agents, written to the repository root.

**How `AGENTS.md` is loaded:**
- Codex and other compatible harnesses load it automatically. So does Claude Code when there is no `CLAUDE.md`.
- If a `CLAUDE.md` exists, the skill asks to add an `@AGENTS.md` import to it.
- An existing `AGENTS.md` is never overwritten. The skill only adds or updates a section between `<!-- sdd:start -->` and `<!-- sdd:end -->`.

### 2. `ui-ux-architect`
An interactive **Product Design & Frontend UI/UX Architect** that locks down visual systems and interaction states inside `docs/sdd/ui-spec.md` (or `docs/sdd/features/<feature-slug>/ui-spec.md` for brownfield features):
- **Brownfield Theme Awareness:** Scans existing design tokens, CSS/SCSS variables, or theme configs before asking questions.
- **Design Tokens & Theming:** Semantic color tokens, typography scales, Light/Dark modes, and native **RTL / Bidirectional** layout readiness.
- **Information Architecture & Wireframes:** Route maps, responsive breakpoints, and structural ASCII wireframes.
- **Mandatory 4-State Coverage:** Explicit `Loading`, `Empty`, `Error`, and `Offline` definitions for every screen.
- **Accessibility (WCAG 2.1 AA):** Contrast ratios, minimum touch targets (`44x44px`), keyboard navigation, and reduced-motion rules.

## Example Output

See [`examples/`](./examples/) for a complete sample blueprint suite for **Quick Notes** (a local-only, offline-first Persian RTL/LTR PWA built with React, TypeScript, Vite, and IndexedDB):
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
### What the validators check

**SDD (`validate_sdd.py`)**
- No unfilled `[placeholders]` or TODO/TBD.
- Valid `System Type:` and `AI / Agentic Scope:` values, which decide whether `agent-arch.md` is required.
- Every `FR-`/`NFR-` has its own Given/When/Then and a row in the TDD Verification Matrix.
- Required section headings.
- `AGENTS.md` at the repository root, under 120 lines (for an existing file, only the marked section counts).
- Warnings for `Draft` blueprints and a `CLAUDE.md` that does not import `AGENTS.md`.

**UI (`validate_ui_spec.py`)**
- No placeholders, and all required section headings.
- A non-empty Loading / Empty / Error / Offline definition for every screen.
- Warnings for low color contrast, unreadable token tables, missing wireframes and `Draft` status.

Section headings, field labels and state names must stay in English; body text can be in any language.

> The validators check document structure, not the quality of your decisions. Review each blueprint yourself.

Run the validator test-suite (no dependencies):
```bash
python3 -m unittest discover -s tests -v
```

## License
Apache-2.0
