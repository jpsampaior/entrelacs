# UI Context

Visual language derived from entrelacs.ai (tokens read from the
site's own `:root` CSS variables, December 2026). We reuse the
brand's palette and type, not its marketing layout.

## Principles

The app is a quiet tool, not a landing page. Three priorities,
in order:

1. **Usability** — one task per screen, one primary action per
   screen, plain language, no hidden interactions.
2. **Responsiveness** — mobile first (375px), works up to
   desktop; nothing scrolls horizontally.
3. **Feedback** — every action shows what is happening, what
   happened, and what to do if it failed.

### Not allowed (anti "AI slop")

- No gradients, glassmorphism, blurred blobs, or glow effects.
- No emoji in UI copy. No "Welcome back! 👋", no "✨".
- No decorative icons next to every heading or label. An icon
  must carry meaning (status, action) or it is removed.
- No fake trend arrows, sparklines, or invented metrics. The HR
  dashboard shows exactly three numbers.
- No large drop shadows. Surfaces are separated by borders and
  background tone, with at most `shadow-xs`.
- No animation beyond short color/opacity transitions
  (`transition-colors`, ≤150ms). No bouncing, sliding, or
  staggered entrances.
- No marketing-style heroes, oversized headlines, or
  filler copy inside the app.
- One accent color (brand pink), used sparingly.

## Theme

Light only. No dark mode (out of scope; the brand app is light).

Warm off-white page background, white cards with a thin cool-gray
border, deep navy for text and primary actions, brand pink as a
small accent. This mirrors the product screenshots on
entrelacs.ai (navy shell, warm cards, pink highlights).

## Colors

Tokens are defined once in `app/globals.css` using shadcn/ui's
variable names so generated components pick them up without
edits. Components never use hex values directly.

### shadcn/ui tokens

| shadcn variable            | Value     | Brand source (entrelacs.ai)  | Use                              |
| -------------------------- | --------- | ---------------------------- | -------------------------------- |
| `--background`             | `#FCFAF7` | `--dashboard-app-bg`         | Page background                  |
| `--foreground`             | `#0B0E14` | `--text-primary`             | Body text                        |
| `--card`                   | `#FCFCFD` | `--surface-white`            | Cards, panels                    |
| `--card-foreground`        | `#0B0E14` | `--text-primary`             |                                  |
| `--popover`                | `#FCFCFD` | `--surface-white`            | Select menus                     |
| `--popover-foreground`     | `#0B0E14` | `--text-primary`             |                                  |
| `--primary`                | `#16223B` | `--surface-button-primary`   | Primary buttons, selected states |
| `--primary-foreground`     | `#F4F5F7` | `--text-white`               |                                  |
| `--secondary`              | `#E3E9F2` | `--surface-button-secondary` | Secondary buttons                |
| `--secondary-foreground`   | `#16223B` | `--text-dark-teal`           |                                  |
| `--muted`                  | `#F4F5F7` | `--surface-gray2`            | Subtle fills, skeletons          |
| `--muted-foreground`       | `#5B6377` | `--text-mid-gray`            | Helper text, labels, captions    |
| `--accent`                 | `#E3E9F2` | `--surface-lightteal`        | Hover fill (menus, ghost button) |
| `--accent-foreground`      | `#16223B` | `--text-dark-teal`           |                                  |
| `--destructive`            | `#C01243` | `--danger-500`               | Error text, error borders        |
| `--border`                 | `#D3D7E0` | `--surface-divider`          | Card and divider borders         |
| `--input`                  | `#D3D7E0` | `--surface-input`            | Input borders                    |
| `--ring`                   | `#16223B` | `--surface-chatstrokeactive` | Focus ring                       |

### Extra app tokens

| Variable                 | Value     | Brand source         | Use                                   |
| ------------------------ | --------- | -------------------- | ------------------------------------- |
| `--brand`                | `#E62154` | `--text-navy-blue`\* | Wordmark, eyebrow pills, active tab   |
| `--brand-strong`         | `#C01243` | `--text-blue-links`  | Pink text under 18px (contrast)       |
| `--brand-soft`           | `#FDDCE3` | `--surface-pink-actions` | Pink pill background              |
| `--heading`              | `#16223B` | `--text-website-heading` | Page and card titles              |
| `--success`              | `#027A48` | `--success-700`      | Success text and icons                |
| `--success-soft`         | `#ECFDF3` | `--success-100`      | Success alert background              |
| `--danger-soft`          | `#FDEBEC` | `--bg-danger`        | Error alert background                |
| `--info-soft`            | `#DFEBFF` | `--surface-smartinsights` | Neutral notices ("Insufficient responses") |

\* The site's variable is misnamed; the value is the brand pink.

### Color rules

- **Primary actions are navy, not pink.** The brand pink
  (`#E62154`) and the error red (`#C01243`) are close in hue. If
  pink were the button color, errors would not stand out. Pink is
  therefore decorative only: wordmark, small pills, the active
  navigation indicator. It is never used on a button, an input,
  or for a number the user has to read.
- **Errors always pair color with text and an icon** (never
  color alone), so they stay distinguishable from the brand pink
  and for color-blind users.
- **Contrast (WCAG 2.2 AA):** `--brand` on white is ~4.5:1, too
  close to the limit for small text; use `--brand-strong` for any
  pink text under 18px. `#939BAD` (light gray) is never used for
  text, only for disabled borders and icons.
- "Insufficient responses" and "No eligible employees" are
  normal states, not errors: they use `--info-soft` / muted text,
  never red.

## Typography

| Role             | Font    | Variable         | Notes                                   |
| ---------------- | ------- | ---------------- | --------------------------------------- |
| UI text          | DM Sans | `--font-sans`    | Everything by default (as on the site)  |
| Display numbers  | Outfit  | `--font-display` | Only for the score and the 3 HR metrics |

Loaded with `next/font/google` (`DM Sans` 400/500/700, `Outfit`
600), self-hosted by Next.js at build time. The site also uses Libre Baskerville for decorative
numerals; we do not.

### Scale

| Use                         | Class                                         |
| --------------------------- | --------------------------------------------- |
| Page title                  | `text-2xl font-bold tracking-tight text-heading` |
| Card / section title        | `text-lg font-bold text-heading`              |
| Body                        | `text-base` (16px, never smaller for inputs)  |
| Label                       | `text-sm font-medium`                         |
| Helper / caption            | `text-sm text-muted-foreground`               |
| Score and metric values     | `font-display text-5xl font-semibold tabular-nums text-heading` |

Headings use slight negative tracking like the site
(`tracking-tight`). Numbers use `tabular-nums`.

## Border Radius

Base `--radius: 0.5rem` (8px, the site's button radius).

| Context                     | Class          | Size |
| --------------------------- | -------------- | ---- |
| Buttons, inputs, selects    | `rounded-lg`   | 8px  |
| Cards / panels              | `rounded-xl`   | 12px |
| Alerts                      | `rounded-lg`   | 8px  |
| Pills, badges               | `rounded-full` |      |

## Elevation

- Cards: `border bg-card` with no shadow, or `shadow-xs` at most.
- Buttons: the site's subtle shadow
  (`0 1px 2px rgba(16,24,40,0.05)`) is acceptable on primary
  buttons only.
- The site's large card shadows (`0 15px 30px`) are for the
  marketing pages and are not used in the app.

## Component Library

shadcn/ui 4 on top of Tailwind CSS v4, Next.js 16 + TypeScript,
style `base-nova` (Base UI primitives, as in the author's previous projects).
Components live in `components/ui/` and are added with the
CLI (`npx shadcn@latest add <name>`), then restyled only through
the tokens above. At the call site a `ui` component gets layout
classes only; repeated styling becomes a variant. Brand changes go in the tokens first; edit a
component file only when a token cannot express the change.

### Components we use

| shadcn component | Where                                               |
| ---------------- | --------------------------------------------------- |
| `button`         | All actions                                         |
| `input`, `label` | Login form                                          |
| `card`           | Check-in, results, metric tiles, login              |
| `radio-group`    | 0–10 answer scale (see below)                       |
| `select`         | HR team filter                                      |
| `alert`          | Inline errors, notices, empty states                |
| `skeleton`       | Loading states                                      |
| `sonner`         | Short confirmations ("Draft saved") only            |
| `badge`          | Check-in status (Draft / Submitted)                 |

Do not add other components without a concrete need.

### The 0–10 answer scale

A `radio-group` styled as a single row of 11 segmented options,
not a slider (sliders are imprecise on touch and hard to use with
a keyboard and screen readers).

- One `fieldset` per question; the question text is the
  `legend`.
- Options `0`…`10` in one row at every width; each option is
  `flex-1`, `h-11` (44px tall), at least 24px wide (WCAG 2.5.8),
  which fits 11 options at 375px.
- Anchor captions under the ends: "0 — Not at all" (left),
  "10 — Completely" (right), in `text-sm text-muted-foreground`.
- Unselected: `bg-card border`. Hover: `bg-accent`. Selected:
  `bg-primary text-primary-foreground`. Focus: visible ring.
- Keyboard: Tab enters the group, arrow keys change the value
  (Base UI radio group default).

## Feedback States

Every data view and form implements all of these:

| State            | Pattern                                                                 |
| ---------------- | ----------------------------------------------------------------------- |
| Loading          | `skeleton` blocks shaped like the final content; no full-page spinner   |
| Empty            | Short sentence plus the one action that fixes it (e.g. "Start check-in") |
| Validation error | Inline under the field/question, `text-destructive` + icon, `aria-describedby`; focus moves to the first invalid question on submit |
| Request failure  | `alert` (destructive) above the actions with what failed and a Retry button; entered answers stay on screen |
| Saving           | Draft save status reads "Saving…"; the clicked button (Save draft or Submit) shows a spinner, is disabled and `aria-busy` |
| Saved            | Status text next to "Save draft": "Autosaved at 14:02" or "Saved at 14:02" (`aria-live="polite"`, `text-sm text-muted-foreground`); no toast for draft saves, a toast only for the final submit |
| Save failed      | Status turns to "Couldn't save your answers" in `text-destructive` with an icon; "Save draft" is the retry; Submit stays disabled until a save succeeds |
| Withheld data    | `info-soft` notice: "Insufficient responses (fewer than 5)" in place of the number |

Rules:

- Buttons that send a request are disabled while it is in
  flight (protects against duplicate submissions on the client;
  the server enforces it too).
- Never clear form state on error.
- Errors say what happened and what to do, in plain words
  ("Couldn't save your answers. Check your connection and try
  again."), never raw status codes.
- Status changes are announced through an `aria-live` region.

## Layout Patterns

- **App shell:** top bar on `--primary` navy (as on the site):
  wordmark "entrelacs" left in white, user name + role and "Sign
  out" right. Content below on `--background`. No sidebar.
- **Content width:** single column, `max-w-2xl mx-auto px-4
  sm:px-6`; HR dashboard uses `max-w-5xl`.
- **Login:** centered card `max-w-sm`, vertically centered, with
  the demo-account hint below it.
- **Check-in:** one card per question stacked vertically. Action
  bar at the bottom: "Save draft" (secondary) with the save status
  beside it, and "Submit" (primary) at the right. On mobile the
  buttons are full width and stacked, Submit first, and the
  status sits above them.
- **Results:** score card first (large number "76.7 / 100"),
  then the three answers listed with their question text.
- **HR dashboard:** header row with organization name, reporting
  month and the team `select`; then three metric cards in
  `grid-cols-1 sm:grid-cols-3` (average score, respondents,
  participation).
- **Spacing:** Tailwind default scale; `gap-4` within cards,
  `gap-6` between cards, `py-8` page padding.

## Icons

Lucide React (shadcn default). Stroke icons only, `size-4` inline
and in buttons, `size-5` in alerts. Used only for status (error,
success, info), loading (`Loader2` with `animate-spin`), and
sign-out. Icons that sit next to text are `aria-hidden`.

## Copy

- English, sentence case, short.
- Use the exact strings from the exercise where given:
  "Insufficient responses", "No eligible employees".
- The assessment has no clinical meaning; avoid words like
  "diagnosis", "risk", or "health status" in the UI.

## CSS Token Block

Paste into `app/globals.css` after the shadcn/ui init (Tailwind
v4). Fonts are loaded with `next/font/google` in `app/layout.tsx`
(DM Sans 400/500/700 as `--font-dm-sans`, Outfit 600 as
`--font-outfit`), not with a CSS `@import`.

```css
:root {
  --radius: 0.5rem;

  --background: #fcfaf7;
  --foreground: #0b0e14;
  --card: #fcfcfd;
  --card-foreground: #0b0e14;
  --popover: #fcfcfd;
  --popover-foreground: #0b0e14;
  --primary: #16223b;
  --primary-foreground: #f4f5f7;
  --secondary: #e3e9f2;
  --secondary-foreground: #16223b;
  --muted: #f4f5f7;
  --muted-foreground: #5b6377;
  --accent: #e3e9f2;
  --accent-foreground: #16223b;
  --destructive: #c01243;
  --border: #d3d7e0;
  --input: #d3d7e0;
  --ring: #16223b;

  --brand: #e62154;
  --brand-strong: #c01243;
  --brand-soft: #fddce3;
  --heading: #16223b;
  --success: #027a48;
  --success-soft: #ecfdf3;
  --danger-soft: #fdebec;
  --info-soft: #dfebff;
}

@theme inline {
  --font-sans: var(--font-dm-sans), ui-sans-serif, system-ui, sans-serif;
  --font-display: var(--font-outfit), var(--font-dm-sans), ui-sans-serif, sans-serif;

  --color-brand: var(--brand);
  --color-brand-strong: var(--brand-strong);
  --color-brand-soft: var(--brand-soft);
  --color-heading: var(--heading);
  --color-success: var(--success);
  --color-success-soft: var(--success-soft);
  --color-danger-soft: var(--danger-soft);
  --color-info-soft: var(--info-soft);
}
```
