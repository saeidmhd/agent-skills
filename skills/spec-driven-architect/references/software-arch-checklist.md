# Software Architecture Checklist

Use this to formulate Stage 1–2 questions. Skip any dimension already answered by the codebase (Brownfield) or `constitution.md`. Ask only what is still open.

## 1. System Decomposition
- Boundaries and domain modules; what is deployed together vs. separately.
- Sync vs. async communication (HTTP/gRPC vs. queues/events); who owns which data.
- *Probe:* "What is the smallest slice that must work end to end?" "What must never depend on what?"

## 2. Data Architecture
- Primary store, caching layer, indexing, retention/deletion rules (soft vs. hard delete).
- Migrations: expand-and-contract for Brownfield, rollback path, data backfills.
- Offline-first / sync: conflict resolution (LWW, CRDT, version vectors), idempotent writes, ID strategy (UUIDv4/v7).
- *Probe:* "What happens if the same record is edited in two places at once?"

## 3. API & Contract Design
- Versioning and backward compatibility (Brownfield: which existing consumers break?).
- Idempotency keys, pagination, error payloads (RFC 7807), rate limits.
- Internal module contracts (interfaces, events, message schemas) — not only HTTP.

## 4. Failure & Recovery
- Timeouts, retries with exponential backoff + jitter, circuit breakers, graceful degradation.
- Partial failure, crash mid-write, quota/storage limits, malformed input.
- Feature flags and rollback for risky changes.

## 5. Non-Functional Requirements (make each measurable)
- Performance (p95 latency, cold start, bundle size), availability, cost ceiling, privacy/compliance, accessibility, i18n.
- Observability: structured logs, metrics, tracing (OpenTelemetry) — or, for client-only apps, what is deliberately *not* collected.

## 6. Brownfield-only Questions
- Which existing modules/tests are affected? What must remain byte-for-byte compatible?
- Known tech debt or "do not touch" areas? Existing conventions the new code must follow?
