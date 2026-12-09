# Agent Skills — Spec-Driven & UI/UX Architecture Suite

A modular collection of interactive **Agent Skills** designed for AI coding agents (**Claude Code**, **Google Antigravity**, **Codex**, and any [skills.sh](https://skills.sh)-compatible harness).

These skills enforce a disciplined **"No Code Before Spec"** engineering workflow—guiding you step-by-step through system architecture, agentic AI workflows, threat modeling, testing strategies, and UI/UX design systems before writing a single line of implementation code.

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
An interactive, multi-stage **Software & Agentic Systems Architect** that interviews you stage-by-stage and produces validated blueprints inside `docs/sdd/`:
1. **`constitution.md`** — Core architectural principles, macro-topology, approved tech stack, and strict exclusions.
2. **`spec.md`** — Functional requirements with `Given/When/Then` Acceptance Criteria, data models, API contracts, and edge cases.
3. **`agent-arch.md`** — *(Conditional — AI/Agentic projects)* Multi-agent topology, MCP tools, Human-in-the-Loop (HITL) gates, memory/RAG, and eval metrics.
4. **`security-test.md`** — Threat modeling (STRIDE / OWASP Top 10 for Web & LLMs), abuse-case mitigations, and multi-layer testing pyramid.
5. **`plan.md`** — Phased delivery milestones, directory structure, and TDD verification matrix.
6. **`AGENTS.md`** — Lightweight (<120 lines) operational guardrails and CLI commands for autonomous coding agents.

### 2. `ui-ux-architect`
An interactive **Product Design & Frontend UI/UX Architect** that locks down visual systems and interaction states inside `docs/sdd/ui-spec.md`:
- **Design Tokens & Theming:** Semantic color tokens, typography scales, Light/Dark modes, and native **RTL / Bidirectional** layout readiness.
- **Information Architecture & Wireframes:** Route maps, responsive breakpoints, and structural ASCII wireframes.
- **Mandatory 4-State Coverage:** Explicit `Loading`, `Empty`, `Error`, and `Offline` definitions for every screen.
- **Accessibility (WCAG 2.1 AA):** Contrast ratios, minimum touch targets (`44x44px`), keyboard navigation, and reduced-motion rules.

## License
Apache-2.0
