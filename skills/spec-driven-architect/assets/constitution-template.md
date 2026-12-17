# Project Constitution: [Project Name]

> **Status:** Draft

## 1. Core Architectural Principles
- **Project Mode:** [Greenfield / Brownfield] | **System Type:** [Pure Software / Agentic AI / Hybrid] | **Graphical UI:** [Yes / No]
- **Architecture Style:** [e.g., Offline-First / Serverless / Modular Monolith / Multi-Agent]
- **Performance & Cost Constraints:** [e.g., Free tier limits; latency < 500ms]

## 2. Approved Technology Stack
- **Frontend / Client:** [Framework, State Management, Local DB]
- **Backend / Edge:** [Workers, Cloud Functions, Primary DB]
- **AI / Agentic Runtime (if applicable):** [LLM Providers, Agent Framework, MCP Servers]
- **Forbidden Patterns & Legacy Boundaries:** [e.g., No heavy ORMs, do not break legacy v1 endpoints]

## 3. Non-Negotiables
- All state-mutating operations must be idempotent.
- No implementation code without validated SDD blueprints.
