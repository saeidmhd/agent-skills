# Security & Testing Reference Matrix

Use this to formulate Stage 4 questions and to sanity-check `security-test.md`.

## 1. STRIDE Prompts (apply per trust boundary)
| Letter | Ask |
| :--- | :--- |
| **S**poofing | Who/what can pretend to be a user, tab, service or file source? |
| **T**ampering | What stored or in-transit data can be modified (backup files, cache, local storage)? |
| **R**epudiation | Which actions need an audit trail? |
| **I**nformation disclosure | Where could secrets/PII leak (logs, URLs, third-party scripts, backups)? |
| **D**enial of service | What input sizes, loops or quotas can exhaust the system? |
| **E**levation of privilege | Can any role/tool/agent do more than intended (IDOR, missing authZ at the data layer)? |

## 2. Web / Client Baseline (OWASP Top 10 mindset)
- AuthN/AuthZ enforced server-side or at the data layer (RBAC/ABAC, Postgres RLS, storage security rules). Client-only apps: state clearly that same-origin policy and device access are the only controls.
- Input validation at every boundary (API payloads, imported files, rendered Markdown/HTML → sanitize, no raw HTML).
- Transport & storage: TLS, encryption at rest where applicable, no hardcoded secrets, dependency/supply-chain scanning.
- Browser hardening: Content-Security-Policy, no third-party scripts/fonts unless justified, SRI for any CDN asset.
- Rate limiting and idempotency for state-changing endpoints.

## 3. Agentic AI (OWASP Top 10 for LLM Applications, 2025)
LLM01 Prompt Injection · LLM02 Sensitive Information Disclosure · LLM03 Supply Chain · LLM04 Data & Model Poisoning · LLM05 Improper Output Handling · LLM06 Excessive Agency · LLM07 System Prompt Leakage · LLM08 Vector & Embedding Weaknesses · LLM09 Misinformation · LLM10 Unbounded Consumption.
- Delimit and label untrusted content; never let retrieved text or tool output change policy.
- Least-privilege tools, HITL on mutating actions, per-tenant vector namespaces, PII redaction, cost/iteration caps.

## 4. Testing Pyramid
| Layer | Typical scope | Gate to define |
| :--- | :--- | :--- |
| Unit | Pure logic, validators, repositories | Coverage target for core logic (e.g. >= 85%) |
| Integration / Contract | DB, APIs, offline sync, message contracts | All contracts have a test |
| End-to-end | Critical user journeys, offline/multi-tab, a11y checks | Journeys listed explicitly |
| Regression (Brownfield) | Existing flows touched by the change | Named suites must stay green |
| Security | Negative authZ tests, XSS/injection corpora, malformed-input fixtures | Every abuse case has a test ID |
| Agentic evals (if AI) | Golden set, trajectory evals, red-team prompts | Pass threshold + owner |

Always define: which command runs each layer in CI and what the minimum passing bar is.
