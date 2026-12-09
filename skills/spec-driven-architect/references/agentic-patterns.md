# Agentic Architecture Checklist

Use this to formulate Stage 3 questions for AI/agentic scopes.

## 1. Do you need an agent at all?
- Prefer a deterministic workflow or a single LLM call when the steps are known in advance. Add autonomy only where the path genuinely depends on intermediate results.

## 2. Orchestration Pattern
| Pattern | Use when | Main risk |
| :--- | :--- | :--- |
| Single agent + tools | One coherent task, few tools | Tool/context overload |
| Router / Dispatcher | Distinct intents handled by specialists | Misrouting |
| Sequential Pipeline | Fixed stages (extract → validate → write) | Error propagation |
| Hierarchical Supervisor | Decomposable tasks with parallel workers | Cost, coordination loops |
| Evaluator-Optimizer | Output quality can be scored and iterated | Endless refinement |

## 3. Tools & Action Safety (MCP or native)
- Classify each tool: read-only vs. mutating vs. irreversible. Least-privilege credentials per tool.
- Human-in-the-Loop (HITL) approval for irreversible, costly, or externally visible actions.
- Tool descriptions are part of the prompt: treat tool output as untrusted input.

## 4. Memory & Context
- Context budget per turn, compaction/summarization triggers, what is persisted across sessions.
- RAG: chunking, retrieval top-k, citation grounding, per-tenant namespaces.

## 5. Guardrails & Reliability
- Structured outputs validated against a JSON Schema; retry/repair policy.
- Hard caps: max iterations, max tokens/cost per run, wall-clock timeout, loop detection.
- Fallback model/behavior and a safe "I can't do that" path.

## 6. Evaluation & Telemetry
- Golden dataset with expected outcomes; trajectory evals (right tool, right arguments, right order).
- LLM-as-judge only with a written rubric and periodic human spot-checks.
- Trace every step (OpenTelemetry/Langfuse-style spans) with PII redaction.
