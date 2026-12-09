# Agent Skills — Spec-Driven & UI/UX Architecture Suite

A modular collection of interactive **Agent Skills** designed for AI coding agents (**Claude Code**, **Google Antigravity**, **Codex**, and any [skills.sh](https://skills.sh)-compatible harness).

These skills enforce a disciplined **"No Code Before Spec"** engineering workflow—supporting both **Greenfield (new projects)** and **Brownfield (existing codebases & feature additions)**—guiding you step-by-step through system architecture, agentic AI workflows, threat modeling, testing strategies, and UI/UX design systems before writing implementation code.

```mermaid
flowchart TD
    Idea(["💡 Idea or Feature Request"]) --> Discovery{"Stage 0: Codebase Discovery"}

    Discovery -->|Greenfield: New Project| TargetRoot["Target: docs/sdd/"]
    Discovery -->|Brownfield: Existing Repo| TargetFeat["Target: docs/sdd/features/feature-slug/"]

    TargetRoot --> SDD
    TargetFeat --> SDD

    subgraph SDD ["1. spec-driven-architect (No Code Before Spec)"]
        direction TB
        S1["constitution.md — Stack & Principles"] --> S2["spec.md — Requirements, Data & APIs"]
        S2 --> S3{"AI / Agents in Scope?"}
        S3 -->|Yes| S3A["agent-arch.md — Topology, MCP & Evals"]
        S3 -->|No| S4["security-test.md — Threats & Test Strategy"]
        S3A --> S4
        S4 --> S5["plan.md — Milestones & TDD Matrix"]
        S5 --> S6["AGENTS.md — Coding Agent Guardrails"]
        S6 --> ValSDD["Validate: validate_sdd.py"]
    end

    ValSDD --> UICheck{"Graphical UI in Scope?"}
    UICheck -->|Yes| UIArch

    subgraph UIArch ["2. ui-ux-architect (No UI Code Before UI Spec)"]
        direction TB
        U1["ui-spec.md — Tokens, Wireframes & 4 States"] --> ValUI["Validate: validate_ui_spec.py"]
    end

    UICheck -->|No| Code(["🚀 Implementation Code (TDD & Guardrails)"])
    ValUI --> Code
```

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

## License
Apache-2.0
