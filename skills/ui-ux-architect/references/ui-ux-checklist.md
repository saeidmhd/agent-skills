# UI/UX Architecture Checklist

Use this in Step 1 to decide what to ask, and in Step 2 to self-review the draft.

## 1. Brownfield Consistency (check first)
- Reuse existing tokens, fonts and shared components before introducing new primitives. Name the files you read (`tailwind.config.*`, `variables.css`, `theme.dart`, `tokens.json`).

## 2. Design Tokens
- Semantic names (`surface-canvas`, `text-primary`, `brand-primary`, `status-*`), not raw hex in components.
- Define Light and Dark values for every token; document the usage of each.
- Contrast: body/secondary text >= 4.5:1, large text and UI components/icons/focus rings >= 3:1 — against the surface they actually sit on. Status colors used as text must meet 4.5:1.

## 3. Layout, Responsiveness & RTL
- One breakpoint set for the whole document; state which layout applies to each range.
- RTL/bidi: CSS Logical Properties (`inline-start`, `inline-end`, `margin-block`, `padding-inline`) instead of physical `left`/`right`; `dir="auto"` for user-generated text; mirror directional icons; keep code/numbers LTR where needed.
- Fonts: bundle locally for offline apps; define fallbacks; verify glyph coverage for every target script.

## 4. State Completeness (every screen, no exceptions)
- **Loading** (skeletons, not spinners-only), **Empty** (explain + primary CTA), **Error** (recoverable action, no dead ends), **Offline** (what still works, what is queued).
- Also consider: partial data, permission denied, validation errors, long content, very large lists.

## 5. Ergonomics & Accessibility (WCAG 2.1 AA)
- Touch targets >= 44x44px with >= 8px spacing; visible focus ring; full keyboard path with logical order; focus trap + `Esc` for dialogs.
- Semantics and ARIA: `role="status"`/`aria-live` for async feedback, `role="alert"` for errors, labels for every input and icon button.
- Motion: honor `prefers-reduced-motion`; never convey information by color alone.

## 6. Feedback Loops
- Optimistic updates for local-first actions with clear saved/pending/failed indicators.
- Streaming/AI responses: show progress, allow cancel, show partial results safely.
