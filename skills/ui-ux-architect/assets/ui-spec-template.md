# UI/UX & Design System Specification: [Project or Feature Name]

> **Status:** Draft

## 1. Design Tokens & Visual Foundation
- **Design System / Base:** [e.g., Material 3 / Custom Tailwind / Existing Repo Theme]
- **Theme Support:** [Light / Dark / Auto]
- **Directionality & i18n:** [LTR / RTL / Bidirectional — Logical CSS properties required]
- **Typography Scale:**
  - **Primary Font:** [Font Family + Fallback]
  - **Scale:** `Display` (28px/700), `Heading` (20px/600), `Body` (15px/400), `Caption` (12px/500)
- **Semantic Color Tokens:**
  | Token | Light Mode | Dark Mode | Usage |
  | :--- | :--- | :--- | :--- |
  | `surface-canvas` | `#FFFFFF` | `#0F172A` | Main background |
  | `surface-card` | `#F8FAFC` | `#1E293B` | Elevated containers |
  | `text-primary` | `#0F172A` | `#F8FAFC` | Primary copy (WCAG AAA) |
  | `brand-primary` | `#2563EB` | `#60A5FA` | Primary actions |
  | `status-offline` | `#B45309` | `#FBBF24` | Offline / pending sync indicator (>= 4.5:1 so it is safe as text) |

## 2. Information Architecture & Navigation
- **Primary Navigation:** [e.g., Bottom Navigation (Mobile) -> Navigation Rail (Desktop)]
- **Route Map:**
  - `/` -> `[Home / Dashboard]`
  - `/items/:id` -> `[Detail View]`

## 3. Screen Specifications & Wireframes
### Screen 1: [Screen Name] (`/route`)
- **Purpose:** [Core user goal]
- **Structural Wireframe:**
  ```text
  +------------------------------------------+
  | [Header / Sync Status Badge]    [Action] |
  +------------------------------------------+
  | [Search / Filter Bar]                    |
  +------------------------------------------+
  | +--------------------------------------+ |
  | | Card Item 1                          | |
  | +--------------------------------------+ |
  +------------------------------------------+
  | [Nav 1]   [Nav 2]   [Nav 3]   [Nav 4]    |
  +------------------------------------------+
  ```
- **Mandatory UI States:**
  - **Loading:** [Shimmer skeleton cards]
  - **Empty:** [Zero-data state + Primary CTA]
  - **Error:** [Inline error banner + Retry button]
  - **Offline:** [Local-first cached badge]

## 4. Component Inventory & Behavior
| Component | Props / Inputs | Interactive States | Accessibility (ARIA / Keyboard) |
| :--- | :--- | :--- | :--- |
| `AppButton` | `variant`, `loading`, `disabled` | Default, Hover, Focus-Ring, Disabled | `aria-busy`, min touch target `44x44px` |

## 5. Accessibility (WCAG 2.1 AA) & Responsiveness
- **Contrast Ratio:** Minimum `4.5:1` for body text, `3:1` for UI icons.
- **Breakpoints:** Mobile (`< 640px`), Tablet (`640px - 1024px`), Desktop (`> 1024px`).
- **Motion:** Respect `prefers-reduced-motion`.
