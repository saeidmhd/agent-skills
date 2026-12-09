# Project Constitution: [Project Name]

## 1. Core Architectural Principles
- **System Type:** [Software / Agentic AI / Hybrid] | **Graphical UI:** [Yes / No]
- **Architecture Style:** [e.g., Offline-First / Serverless / Modular Monolith / Multi-Agent]
- **Performance & Cost Constraints:** [e.g., Free tier limits; latency < 500ms]

## 2. Approved Technology Stack
- **Frontend / Client:** [Framework, State Management, Local DB]
- **Backend / Edge:** [Workers, Cloud Functions, Primary DB]
- **AI / Agentic Runtime (if applicable):** [LLM Providers, Agent Framework, MCP Servers]
- **Forbidden Patterns:** [e.g., No heavy ORMs, no hardcoded secrets]

## 3. Non-Negotiables
- All state-mutating operations must be idempotent.
- No implementation code without validated SDD blueprints.
