# UI/UX & Design System Specification: Quick Notes

> **Status:** Approved

## 1. Design Tokens & Visual Foundation
- **Design System / Base:** Custom Warm Minimalist Paper-Note system built with CSS Custom Properties and CSS Logical Properties (zero runtime CSS-in-JS overhead).
- **Theme Support:** Light (Warm Paper), Dark (Deep Charcoal), and Auto (`prefers-color-scheme`) toggleable in header/settings and persisted locally.
- **Directionality & i18n:** Persian RTL (`dir="rtl"`, `lang="fa"`) by default, with `dir="auto"` on note title/body inputs and rendered Markdown blocks for seamless Persian/English/code bidirectionality. All spacing, borders, and positioning strictly use CSS Logical Properties (`inline-start`, `inline-end`, `margin-block`, `padding-inline`).
- **Typography Scale:**
  - **Primary Font:** Locally bundled `Vazirmatn` (`woff2`, zero external font CDNs) + `ui-sans-serif, system-ui, sans-serif` fallback; `ui-monospace, monospace` (`dir="ltr"`) for Markdown code blocks.
  - **Scale:** `Display` (28px/700), `Heading` (20px/600), `Body` (15px/400, line-height 1.7), `Caption` (12px/500).
- **Semantic Color Tokens:**
  | Token | Light Mode (Warm Paper) | Dark Mode (Charcoal) | Usage |
  | :--- | :--- | :--- | :--- |
  | `surface-canvas` | `#FAF8F5` | `#121417` | Main app background |
  | `surface-card` | `#FFFFFF` | `#1B1F24` | Note cards, editor paper surface |
  | `surface-subtle` | `#F2EFE9` | `#252A31` | Sidebar rail, chips, hover states |
  | `text-primary` | `#1C1917` | `#F5F5F4` | Primary copy (WCAG AAA) |
  | `text-secondary` | `#57534E` | `#A8A29E` | Timestamps, metadata, placeholders (`>= 4.5:1`) |
  | `brand-primary` | `#B45309` | `#F59E0B` | Primary CTAs, active pin & focus rings |
  | `status-offline` | `#0F766E` | `#2DD4BF` | Local-first / offline mode badge |
  | `status-saved` | `#15803D` | `#4ADE80` | "Saved locally" auto-save indicator |
  | `status-danger` | `#B91C1C` | `#F87171` | Permanent delete & error alerts |
  | `border-subtle` | `#E7E2D8` | `#2E343D` | Hairline dividers |

## 2. Information Architecture & Navigation
- **Primary Navigation:**
  - **Desktop / Tablet (`>= 640px`):** Master-Detail Split Pane (RTL: fixed `340px` note-list sidebar at `inline-start` + fluid note editor/preview pane at `inline-end`).
  - **Mobile (`< 640px`):** Single-pane stack; list view with Floating Action Button (`+` at bottom `inline-end`), tapping a note transitions cleanly to full-screen editor with an explicit Back button at header `inline-start`.
- **View / Route Map:**
  - `notes` (default `/`) -> Active Notes List + Search/Tags + Editor/Markdown Preview
  - `trash` (`/trash`) -> Soft-Deleted Notes List with Restore & Delete Forever actions
  - `backup-modal` (overlay) -> JSON Export / Import & Theme Mode controls

## 3. Screen Specifications & Wireframes

### Screen 1: Active Notes Workspace (`/`)
- **Purpose:** Instant capture, search, tag filtering, pinning, and Markdown/checklist editing.
- **Structural Wireframe (Desktop RTL — `inline-start` on right, `inline-end` on left):**
  ```text
  +-----------------------------------------------------------------------------------+
  | [Offline/Local Badge] [Theme] [Backup] [Trash (N)]   |  Quick Notes   [+ جدید]   |
  +------------------------------------------------------+----------------------------+
  | [Saved locally ✓] [Pin] [Edit | Preview] [Delete]    | [ Search notes... (⌘K)   ] |
  | [Note Title (dir=auto)                             ] | [All] [#work] [#personal]  |
  | [Tags input: + add tag                             ] |----------------------------|
  |------------------------------------------------------| 📌 Pinned                  |
  | Markdown / Checklist Body (dir=auto)                 | +------------------------+ |
  | - [x] Buy bread                                      | | * Daily checklist      | |
  | - [ ] Review architecture spec                       | |   Updated 2m ago  #tag | |
  |                                                      | +------------------------+ |
  |                                                      | Recent                     |
  |                                                      | +------------------------+ |
  |                                                      | | Meeting notes          | |
  |                                                      | +------------------------+ |
  +------------------------------------------------------+----------------------------+
  ```
- **Mobile Wireframe (`< 640px`):**
  ```text
  +------------------------------------------+
  | Quick Notes   [Local/Offline] [Menu/⚙]   |
  +------------------------------------------+
  | [ Search notes...                      ] |
  | [All] [#work] [#daily]                   |
  +------------------------------------------+
  | +--------------------------------------+ |
  | | 📌 Daily checklist                   | |
  | +--------------------------------------+ |
  | +--------------------------------------+ |
  | | Meeting notes                        | |
  | +--------------------------------------+ |
  |                                    [(+)] |
  +------------------------------------------+
  ```
- **Mandatory UI States:**
  - **Loading:** Shimmer skeleton cards (3 placeholder items in list, disabled editor skeleton) during initial IndexedDB hydration (< 100ms).
  - **Empty:** Centered illustration/icon with friendly Persian copy ("هنوز یادداشتی ندارید") and primary `+ ساخت اولین یادداشت` CTA (plus separate empty search state with "پاک کردن فیلترها" button).
  - **Error:** Non-blocking top `StorageAlertBanner` for `QuotaExceededError` or unavailable IndexedDB (in-memory fallback active) with actionable "خروجی JSON" / "مدیریت سطل زباله" buttons.
  - **Offline:** Always-visible unobtrusive `OfflineStatusBadge` ("آفلاین • ذخیره محلی") showing network status without blocking any action; optimistic UI updates commit immediately.

### Screen 2: Trash View (`/trash`)
- **Purpose:** Review soft-deleted notes, restore accidentally deleted notes, or permanently erase them.
- **Structural Wireframe:**
  ```text
  +------------------------------------------+
  | [← بازگشت به یادداشت‌ها]    سطل زباله    |
  +------------------------------------------+
  | +--------------------------------------+ |
  | | Old draft           [بازیابی] [حذف] | |
  | +--------------------------------------+ |
  +------------------------------------------+
  ```
- **Mandatory UI States:**
  - **Loading:** Compact skeleton rows while querying `deletedAt !== null`.
  - **Empty:** Clean empty-trash state ("سطل زباله خالی است") with link back to active notes.
  - **Error:** Inline recoverable alert banner with "تلاش مجدد" if IndexedDB transaction fails.
  - **Offline:** Full functionality offline with active `OfflineStatusBadge`.

### Screen 3: Backup & Settings Modal
- **Purpose:** Local JSON export/import (`BackupEnvelopeV1`) with merge/replace confirmation and Light/Dark/Auto theme selection.
- **Structural Wireframe:**
  ```text
  +------------------------------------------+
  | تنظیمات و پشتیبان‌گیری              [×]  |
  +------------------------------------------+
  | ظاهر: [خودکار] [روشن] [تاریک]            |
  |------------------------------------------|
  | پشتیبان محلی (JSON):                     |
  | [دانلود فایل بکاپ (Export)]              |
  | [بازیابی از فایل (Import): Merge/Replace]|
  +------------------------------------------+
  ```
- **Mandatory UI States:**
  - **Loading:** Disabled import/export buttons with `aria-busy="true"` spinner while parsing/validating JSON.
  - **Empty:** Shows `"۰ یادداشت آماده خروجی"` hint if no notes exist yet.
  - **Error:** Explicit validation error box (e.g., invalid JSON, unsupported schemaVersion, oversized file > 10MB) leaving existing notes untouched.
  - **Offline:** Both Export (client Blob download) and Import (client `FileReader`) work 100% offline.

## 4. Component Inventory & Behavior
| Component | Props / Inputs | Interactive States | Accessibility (ARIA / Keyboard) |
| :--- | :--- | :--- | :--- |
| `AppButton` | `variant`, `size`, `loading`, `disabled` | Default, Hover, Active, Focus-Ring, Disabled | `aria-busy`, min touch target `44x44px`, `>= 8px` gap |
| `OfflineStatusBadge` | `isOnline`, `isFallbackMemory` | Online-Local, Offline-Local, Memory-Fallback | `role="status"`, `aria-live="polite"` |
| `StorageAlertBanner` | `errorType`, `onExport`, `onDismiss` | Visible, Dismissed | `role="alert"`, high-contrast action buttons |
| `SearchFilterBar` | `query`, `selectedTag`, `tags` | Empty, Typing, Filtered | `aria-label`, shortcut `Ctrl/Cmd + K`, clear button `44x44px` |
| `NoteCard` | `note`, `isActive`, `onSelect`, `onPin` | Default, Hover, Selected, Pinned | `aria-current="true"` when selected, keyboard `Enter`/`Space` |
| `NoteEditor` | `note`, `saveStatus`, `mode` (`edit`/`preview`) | Typing, Saving, Saved, Error | `dir="auto"`, `aria-label`, `Ctrl/Cmd + E` mode toggle |
| `MarkdownPreview` | `content`, `onToggleCheckbox` | Rendered, Checkbox Hover | Sanitized semantic HTML, accessible `<input type="checkbox">` |
| `ConfirmDialog` | `title`, `description`, `onConfirm`, `onCancel` | Open, Closed | `role="alertdialog"`, focus trap, `Esc` to close |

## 5. Accessibility (WCAG 2.1 AA) & Responsiveness
- **Contrast Ratio:** Minimum `4.5:1` for all body/secondary text and `3:1` for icons, borders, and focus rings in both Light and Dark themes.
- **Ergonomics & Touch Targets:** All interactive controls (buttons, tag chips, checkboxes, note card action buttons) meet `>= 44x44px` touch hit-area on mobile with `>= 8px` spacing between adjacent targets.
- **Keyboard Navigation & Shortcuts:**
  - `Ctrl/Cmd + K`: Focus search bar
  - `Alt + N` (or New Note button): Create and focus a new note immediately
  - `Ctrl/Cmd + E`: Toggle Edit / Markdown Preview mode
  - `Esc`: Close open modal/dialog or return from Mobile Editor to list
- **Breakpoints:** Mobile (`< 640px`), Tablet (`640px - 1024px`), Desktop (`> 1024px`).
- **Motion:** Transitions (panel slide, subtle fade) honor `@media (prefers-reduced-motion: reduce)` by disabling motion animations.
