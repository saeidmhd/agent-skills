# Security Architecture & Verification Strategy: [Project or Feature Name]

> **Status:** Draft

## 1. Threat Model & Trust Boundaries
- **Trust Boundaries:** [e.g., Client <-> Edge Worker <-> Database / LLM]
- **Authentication & Access Control:** [Auth mechanism & RBAC/RLS rules]
- **Data Privacy & Secrets:** [PII handling, encryption, secret bindings]

## 2. Abuse Cases & Mitigations
| Threat ID | Vector / Attack Scenario | Mitigation Control | Verification Test |
| :--- | :--- | :--- | :--- |
| SEC-01 | Unauthorized cross-tenant access (IDOR) | Row-Level Security / AuthZ rules | Automated AuthZ negative test |
| SEC-02 | Prompt injection / unauthorized tool call | Delimited context + HITL gate | Red-team adversarial eval |

## 3. Multi-Layer Testing Pyramid
- **Unit Tests:** [Framework, target modules, coverage threshold]
- **Integration & Contract Tests:** [Database/API/Offline sync test harness]
- **Regression & Security Tests:** [Existing flows to protect, security rules tests]
- **Agentic Evals (if applicable):** [Golden dataset size & pass threshold]
