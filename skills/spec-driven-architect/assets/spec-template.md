# Technical Specification: [Project or Feature Name]

> **Status:** Draft

## 1. Overview & Scope
- **Goal:** [One-sentence objective]
- **AI / Agentic Scope:** [Yes / No]
- **Out of Scope (Non-Goals):** [Explicit exclusions]
- **Backward Compatibility (if Brownfield):** [Affected existing modules / migration notes]

## 2. Data Models & Storage Schema
```json
{
  "entity": "ExampleModel",
  "fields": {
    "id": "UUIDv4",
    "updatedAt": "ISO8601",
    "syncStatus": "PENDING | SYNCED | CONFLICT"
  }
}
```

## 3. Interfaces & API Contracts
- **Endpoints / Events:** [REST/gRPC/Event definitions]

## 4. Functional Requirements & Acceptance Criteria
### FR-01: [Feature Name]
- **Description:** [System behavior]
- **Acceptance Criteria:**
  - **Given** [initial context]
  - **When** [trigger action]
  - **Then** [observable outcome]

## 5. Edge Cases & Failure Modes
- **Offline / Network Drop:** [Exact behavior]
- **Concurrent Conflict:** [Resolution strategy]
