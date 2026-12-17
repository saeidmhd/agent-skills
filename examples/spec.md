# Technical Specification: Quick Notes

> **Status:** Approved

## 1. Overview & Scope
- **Goal:** Provide a fast, 100% local-only, offline-first Progressive Web App (PWA) for capturing, searching, organizing, and backing up daily quick notes with Markdown/checklist support directly in the browser.
- **AI / Agentic Scope:** No (deterministic client-side app; no LLM or agent components).
- **Out of Scope (Non-Goals):**
  - Cloud synchronization, backend servers, or user accounts/authentication.
  - Real-time multi-user collaboration or note sharing links.
  - Binary attachments (images, audio recordings, or arbitrary file uploads).
  - Scheduled push notifications or background reminder alarms.

## 2. Data Models & Storage Schema

### 2.1 Primary Entity: `Note` (IndexedDB `notes` store, DB `quick-notes-db`, v1)
```json
{
  "entity": "Note",
  "indexes": ["updatedAt", "*tags"],
  "fields": {
    "id": "UUIDv4 (primary key)",
    "title": "string (max 200 chars; auto-derived fallback if blank)",
    "body": "string (Markdown / checklist plain text, max 100000 chars)",
    "tags": "string[] (normalized lowercase unique tags, max 20 tags)",
    "isPinned": "boolean (default false)",
    "createdAt": "ISO8601 UTC timestamp",
    "updatedAt": "ISO8601 UTC timestamp",
    "deletedAt": "ISO8601 UTC timestamp | null (null = active, non-null = in Trash)",
    "version": "number (monotonic integer incremented on each local write)"
  }
}
```

### 2.2 Local Backup Payload: `BackupEnvelopeV1`
```json
{
  "schemaVersion": 1,
  "exportedAt": "ISO8601 UTC timestamp",
  "app": "quick-notes",
  "notes": ["Note[]"]
}
```

### 2.3 Storage & Consistency Rules
- Primary persistence uses IndexedDB (via Dexie.js) with schema versioning (`v1`) and indexes on `updatedAt` and multi-entry `*tags`. `isPinned` and `deletedAt` are not indexed: booleans and `null` are not valid IndexedDB keys, so these filters run in memory (fine for the 2,000-note budget).
- Active notes (`deletedAt === null`) are sorted by `isPinned` descending, then `updatedAt` descending.
- All writes are atomic IndexedDB transactions incrementing `version` and updating `updatedAt`.

## 3. Interfaces & Internal Contracts

### 3.1 `NotesRepository` Interface (Client Domain Boundary)
- `listActive(filter?: { query?: string; tag?: string }): Promise<Note[]>`
- `listTrashed(): Promise<Note[]>`
- `getById(id: string): Promise<Note | undefined>`
- `upsert(note: Pick<Note, 'id' | 'title' | 'body' | 'tags' | 'isPinned'>, expectedVersion: number): Promise<{ note: Note; conflicted: boolean }>` (idempotent by `id`; `expectedVersion` is the `version` the editor loaded, `0` for a new note; `conflicted` is true when the stored version differs and the content is not identical)
- `softDelete(id: string): Promise<void>` (sets `deletedAt = now`)
- `restore(id: string): Promise<void>` (sets `deletedAt = null`)
- `hardDelete(id: string): Promise<void>` (permanently removes record)
- `exportBackup(): Promise<BackupEnvelopeV1>`
- `importBackup(payload: unknown, mode: 'merge' | 'replace'): Promise<{ importedCount: number; skippedCount: number }>`

### 3.2 Multi-Tab Consistency Contract (`BroadcastChannel: "quick-notes-sync"`)
```json
{
  "type": "NOTE_UPSERTED | NOTE_SOFT_DELETED | NOTE_RESTORED | NOTE_HARD_DELETED | BACKUP_IMPORTED",
  "noteId": "UUIDv4 | null",
  "tabId": "UUIDv4",
  "timestamp": "ISO8601 UTC timestamp"
}
```
- Receiving tabs ignore messages matching their own `tabId` and refresh reactive local state from IndexedDB.

### 3.3 Offline Asset Contract (Service Worker)
- App shell (`index.html`, JS/CSS bundles, fonts, icons, `manifest.webmanifest`) is precached at Service Worker install time using a Cache-First strategy so the app boots with zero network connectivity.

## 4. Functional Requirements & Acceptance Criteria

### FR-01: Quick Note Capture & Debounced Auto-Save
- **Description:** Users can create a new note in one click or keyboard shortcut and edit title/body/tags with automatic debounced persistence (<= 300ms) and immediate flush on navigation or tab blur/unload.
- **Acceptance Criteria:**
  - **Given** the user is on the main workspace with or without existing notes
  - **When** the user triggers "New Note" and types a title and body text
  - **Then** the note is persisted to IndexedDB within 300ms of typing pause, displays a "Saved locally" indicator, and remains intact after a full offline page reload.

### FR-02: Instant Search & Tag Filtering
- **Description:** Users can filter active notes in real time by case-insensitive substring matching on `title` and `body`, and/or by selecting one or more `tags`.
- **Acceptance Criteria:**
  - **Given** multiple active notes exist in IndexedDB with distinct titles, bodies, and tags
  - **When** the user enters a search query or clicks a tag chip
  - **Then** only matching non-trashed notes are shown within 50ms, preserving pinned-first sort order, without mutating stored records.

### FR-03: Pinning Important Notes
- **Description:** Users can toggle `isPinned` on any active note so critical notes remain anchored at the top of the note list.
- **Acceptance Criteria:**
  - **Given** an unpinned active note exists below newer notes
  - **When** the user toggles the Pin action on that note
  - **Then** `isPinned` updates atomically in IndexedDB and the note moves immediately to the pinned section at the top of the list.

### FR-04: Markdown & Interactive Checklist Support
- **Description:** Note bodies support sanitized Markdown rendering (headings, bold/italic, lists, code blocks, links) and interactive task checklists (`- [ ]` / `- [x]`) in preview/split or toggle mode.
- **Acceptance Criteria:**
  - **Given** a note body contains Markdown formatting and `- [ ] Buy milk`
  - **When** the user switches to Preview mode (or toggles the rendered checkbox)
  - **Then** the Markdown renders safely without executing raw HTML/scripts, and clicking the checkbox updates `- [ ]` to `- [x]` and auto-saves the note to IndexedDB.

### FR-05: Soft Delete (Trash), Restore & Permanent Delete
- **Description:** Deleting an active note moves it to Trash (`deletedAt` set); from Trash, users can restore a note or permanently erase it after explicit confirmation.
- **Acceptance Criteria:**
  - **Given** an active note is selected
  - **When** the user clicks Delete
  - **Then** the note is hidden from the active list, appears in the Trash view with a Restore option, and is only permanently removed from IndexedDB if the user confirms "Delete Forever" in Trash.

### FR-06: Local JSON Backup Export & Validated Import
- **Description:** Users can export all notes to a downloadable `.json` file (`BackupEnvelopeV1`) and import a backup file with strict schema validation.
- **Acceptance Criteria:**
  - **Given** the user has existing notes and selects Export Backup
  - **When** the export completes or when the user imports a valid `BackupEnvelopeV1` file
  - **Then** Export downloads a valid JSON file containing all active and trashed notes, and Import validates every field before merging (keeping newer `updatedAt` or inserting missing IDs) without corrupting existing data.

### FR-07: Multi-Tab Synchronization
- **Description:** Changes committed in one browser tab propagate immediately to any other open tab of the same origin via `BroadcastChannel`.
- **Acceptance Criteria:**
  - **Given** two browser tabs have Quick Notes open simultaneously
  - **When** the user creates, edits, pins, or deletes a note in Tab A
  - **Then** Tab A broadcasts the change event and Tab B refreshes its view from IndexedDB within 200ms.

### FR-08: Full Offline PWA Execution
- **Description:** After initial load, all core features work completely offline and the app is installable via Web App Manifest.
- **Acceptance Criteria:**
  - **Given** the app has been loaded once and its Service Worker is active
  - **When** the device loses all network connectivity (`navigator.onLine === false`) and the user opens or reloads the app
  - **Then** the app boots in under 100ms from the Service Worker cache, displays an unobtrusive Offline status badge, and supports full CRUD, search, and backup export.

### NFR-01: Performance & Local Storage Budget
- **Description:** Cold boot from SW cache and new-note interaction must complete in < 100ms for up to 2,000 stored notes; client JS bundle stays lightweight (< 200KB gzipped).
- **Acceptance Criteria:**
  - **Given** 2,000 notes exist in IndexedDB
  - **When** the user launches the app offline and filters notes
  - **Then** initial render and search filtering complete without UI frame drops (> 60fps / < 100ms query time).

## 5. Edge Cases & Failure Modes
- **Offline / Network Drop:** Since the app is 100% local-only, network drops never interrupt note creation, editing, or search; an Offline indicator badge informs the user that local mode is active.
- **IndexedDB Unavailable (e.g., Restricted Private Browsing):** App catches DB initialization failures, displays a non-blocking warning banner explaining persistence is disabled, and falls back to an in-memory store with an Export JSON option so the user does not lose session notes.
- **Storage Quota Exceeded (`QuotaExceededError`):** Write operations catch `QuotaExceededError`, preserve the unsaved draft in memory, and prompt the user with an actionable error to empty Trash or export & prune old notes.
- **Unexpected Tab Closure / Crash:** IndexedDB writes are asynchronous and may not finish while a page is closing, so each edit (and `pagehide`) also writes the pending draft synchronously to `localStorage` under `quick-notes-draft:<noteId>`. The key is removed once the IndexedDB transaction commits; a leftover draft is recovered on next open if newer than the stored `updatedAt`. The debounced write is also flushed on `visibilitychange`.
- **Corrupted or Malformed Import File:** Schema validator rejects non-JSON files, unsupported `schemaVersion`, or invalid note records before any IndexedDB write transaction starts, showing a clear validation error while leaving existing notes untouched.
- **Concurrent Multi-Tab Edit Conflict:** If two tabs edit the same `id` concurrently, the repository uses Last-Write-Wins (LWW): the later write is stored with an incremented `version`, the repository reports `conflicted: true` (via `expectedVersion`) so the UI can tell the user, and open tabs are notified via `BroadcastChannel`.
