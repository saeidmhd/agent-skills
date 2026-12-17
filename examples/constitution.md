# Project Constitution: Quick Notes

> **Status:** Approved

## 1. Core Architectural Principles
- **Project Mode:** Greenfield | **System Type:** Pure Software (Deterministic Web App) | **Graphical UI:** Yes (Progressive Web App / PWA)
- **Architecture Style:** Local-Only, Offline-First PWA (Zero Backend, No Sign-Up)
- **Performance & Cost Limits:** 100% free with zero external API or cloud fees; sub-100ms app launch and note-capture latency; lightweight bundle footprint.

## 2. Approved Technology Stack
- **Frontend / Client:** React, TypeScript, Vite, IndexedDB (e.g., Dexie.js), Service Worker + Web App Manifest
- **Backend / Edge:** None (100% client-side execution and local persistence)
- **Forbidden Patterns:** No network transmission of user notes, no third-party telemetry or tracking, no heavy ORMs, no unnecessary dependencies, no hardcoded secrets.

## 3. Non-Negotiables
- Strict local privacy: all note content stays exclusively inside the user's browser.
- All state-mutating operations must be idempotent and resilient to unexpected tab closure.
- No implementation code without validated SDD blueprints.
