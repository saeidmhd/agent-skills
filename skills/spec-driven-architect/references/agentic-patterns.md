# Agentic Architecture Checklist
1. **Orchestration Pattern:** Router/Dispatcher, Hierarchical Supervisor, Sequential Pipeline, or Evaluator-Optimizer.
2. **Tooling & Action Safety:** MCP server definitions, read-only vs. mutating tools, Human-in-the-Loop (HITL) approval gates.
3. **Memory & Context Engineering:** Context window budget, summarization/compaction triggers, hybrid RAG & citation grounding.
4. **Guardrails & Reliability:** JSON Schema structured outputs, max recursion/iteration caps, loop detection, fallback models.
5. **Evaluation (Evals):** Golden dataset test cases, trajectory evaluation (tool call accuracy), and LLM-as-a-Judge rubrics.
