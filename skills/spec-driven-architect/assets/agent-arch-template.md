# Agentic Architecture Specification: [Project or Feature Name]

> **Status:** Draft

## 1. Agent Topology & Roles
- **Pattern:** [e.g., Hierarchical Supervisor / Sequential Pipeline]
- **Agents Roster:**
  | Agent Name | Responsibility | Model Tier | Max Iterations |
  | :--- | :--- | :--- | :--- |
  | `orchestrator` | Intent routing & synthesis | High-reasoning | 5 |

## 2. Tools & MCP Integrations
- `tool_name`: [Purpose] | **Risk Level:** [Read-Only / Mutating] | **HITL Required:** [Yes/No]

## 3. Memory & Context Management
- **Short-Term State:** [Session state schema & pruning strategy]
- **Long-Term / RAG:** [Vector store, chunking, retrieval top-k]

## 4. Guardrails & Failure Fallbacks
- **Output Validation:** Strict JSON Schema enforcement.
- **Safety Boundaries:** [Prompt injection defenses, token/cost cap]

## 5. Evaluation (Evals) & Telemetry
- **Success Metrics:** [Tool selection accuracy, P95 latency]
- **Traceability:** [OpenTelemetry / Langfuse span logging]
