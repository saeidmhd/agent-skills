# Security & Testing Reference Matrix
1. **Software Security (STRIDE & OWASP):** OAuth2/OIDC, RBAC/ABAC at data layer (RLS/Firestore Rules), TLS 1.3, AES-256, zero hardcoded secrets, rate limiting, idempotency.
2. **Agentic AI Security (OWASP Top 10 for LLMs):** Prompt injection delimiting, least-privilege tool permissions, PII redaction, tenant-isolated vector namespaces.
3. **Testing Pyramid:** Unit tests (>85% core logic), Integration/Contract tests, Regression tests (Brownfield), Security Rules/IDOR tests, and Agentic Red-Team Evals.
