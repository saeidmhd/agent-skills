# Software Architecture Checklist
1. **System Decomposition:** Boundaries, domain modules, service communication (sync vs. async).
2. **Data Architecture:** Primary storage, caching layer, indexing, migrations (expand-and-contract for Brownfield), offline-first conflict resolution (CRDTs, LWW, version vectors).
3. **API & Contract Design:** Versioning, backward compatibility, idempotency keys, pagination, error payload standards (RFC 7807).
4. **Resilience & Observability:** Timeouts, retries with exponential backoff, circuit breakers, feature flags, structured logging, OpenTelemetry tracing.
