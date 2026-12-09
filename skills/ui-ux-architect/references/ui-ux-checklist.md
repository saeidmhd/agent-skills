# UI/UX Architecture Checklist
1. **Layout & RTL Readiness:** Enforce CSS Logical Properties (`inline-start`, `inline-end`) instead of physical `left`/`right` when RTL is enabled.
2. **State Completeness:** Every data-driven view must define Loading, Empty, Error, and Offline states.
3. **Ergonomics & Touch Targets:** Interactive elements on mobile must be at least 44x44px with >= 8px spacing.
4. **Feedback Loops:** Optimistic UI updates for local-first actions; clear latency indicators for AI/streaming responses.
5. **Brownfield Consistency:** Reuse existing design tokens and shared UI components before introducing new primitives.
