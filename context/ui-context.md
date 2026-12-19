# UI Context

Visual language derived from entrelacs.ai (tokens read from the
site's own `:root` CSS variables and its logo SVG, December 2026).
We reuse the brand's palette, type, logo and a few signature
devices (navy surfaces, pink actions, split cards, Roman numerals),
not its marketing layout.

The redesign of 2026-12-19 was drafted as static mockups, approved
by the author, and checked with the Hallmark design skill's rules
and its `sloplint` linter (app scope).

## Principles

The app is a quiet tool with the brand's character, not a landing
page. Three priorities, in order:

1. **Usability** — one task per screen, one primary action per
   screen, plain language, no hidden interactions.
2. **Responsiveness** — mobile first (375px), works up to
   desktop; nothing scrolls horizontally.
3. **Feedback** — every action shows what is happening, what
   happened, and what to do if it failed.

### Not allowed (anti "AI slop")

- No gradients, glassmorphism, blurred blobs, or glow effects. The
  only gradient is inside the official logo mark.
- No emoji in UI copy. No "Welcome back! 👋", no "✨".
- No eyebrow labels above headings, no labels in tracked capitals,
  no middle-dot meta strings ("Acme · December"): use a comma.
- No decorative icons next to every heading or label. An icon
  must carry meaning (status, action) or it is removed.
- No fake trend arrows, sparklines, or invented metrics or claims.
  Every figure and bar on screen is the user's own data.
- No large or dark drop shadows. Cards use the one soft
  `shadow-card` token; nothing else casts a shadow except primary
  buttons (`shadow-button`).
- No animation beyond short color/opacity transitions
  (`transition-colors`, ≤150ms) and the skeleton pulse
  (`motion-reduce:animate-none`). No bouncing, sliding, or
  staggered entrances.
- No marketing-style heroes inside the app. The sign-in screen's
  navy panel is the one brand moment, and it states only facts
  about this check-in.

## Theme

Light only. No dark mode (out of scope; the brand app is light).

Cool light-gray page, warm cream cards with a thin border and a
soft shadow, deep navy for text, the app bar and selected states,
brand pink for the primary action, key figures and the selection
fill. This mirrors entrelacs.ai (navy bar and panels, pink
buttons, cream split cards, pink statistics).

## Logo

The official mark and wordmark, taken from the inline SVG on
entrelacs.ai with the tiny tagline removed (unreadable at app-bar
size). `public/brand/logo-on-dark.svg` (white wordmark, for navy
surfaces) is rendered by `components/logo.tsx`; `app/icon.svg` is
the mark alone, used as the favicon. Never redraw or recolor it.

## Colors

Tokens are defined once in `app/globals.css` using shadcn/ui's
variable names so generated components pick them up without
edits. Components never use hex values directly.

### shadcn/ui tokens

| shadcn variable            | Value     | Use                                          |
| -------------------------- | --------- | -------------------------------------------- |
| `--background`             | `#F3F5F9` | Page background (site section gray)          |
| `--foreground`             | `#0B0E14` | Body text                                    |
| `--card`                   | `#FFFCF9` | Cards, panels (site cream)                   |
| `--popover`                | `#FFFFFF` | Select menus                                 |
| `--primary`                | `#16223B` | App bar, navy panels, selected answer        |
| `--primary-foreground`     | `#F4F5F7` | Text on navy                                 |
| `--secondary`              | `#E3E9F2` | Secondary fills                              |
| `--muted`                  | `#E3E7EE` | Skeletons, empty bar tracks, disabled fill   |
| `--muted-foreground`       | `#5B6377` | Helper text, labels, captions                |
| `--accent`                 | `#FDE8EC` | Hover fill (menus, answer options)           |
| `--destructive`            | `#C01243` | Error text, error borders                    |
| `--border`                 | `#E3E7EE` | Card and divider borders                     |
| `--input`                  | `#D3D7E0` | Input and scale borders                      |
| `--ring`                   | `#E62154` | Focus ring                                   |

### Extra app tokens

| Variable                          | Value     | Use                                         |
| --------------------------------- | --------- | ------------------------------------------- |
| `--surface`                       | `#FFFFFF` | Inputs, scale and outline-button background |
| `--brand`                         | `#E62154` | Large figures (HR metrics), progress bar    |
| `--brand-strong`                  | `#C01243` | Pink text under 18px (badge)                |
| `--brand-soft`                    | `#FDE8EC` | Badge, privacy panel                        |
| `--brand-faint`                   | `#F8C9D3` | Question numerals, filled-option hover      |
| `--brand-on-navy`                 | `#F05B72` | Score ring, active nav underline, numerals on navy (4.9:1) |
| `--action` / `--action-hover`     | `#D81B4C` / `#C01243` | Primary button                  |
| `--action-foreground`             | `#FFFFFF` | Primary button text (5.0:1)                 |
| `--navy-raised` / `--navy-line`   | `#1F2D4B` / `#2C3A5A` | Hover and dividers on navy      |
| `--on-navy` / `--on-navy-muted`   | `#F4F5F7` / `#C3C9D6` | Text on navy                    |
| `--scale-fill` / `--scale-fill-line` | `#FCDDE4` / `#F6C4D0` | Options below the chosen answer |
| `--heading`                       | `#16223B` | Page and card titles                        |
| `--success`                       | `#027A48` | Saved check mark                            |
| `--danger-soft`                   | `#FDEBEC` | Error alert background                      |
| `--info-soft`                     | `#E6EEFB` | Neutral notices ("Insufficient responses")  |

Shadows (`@theme`): `--shadow-card` (`0 1px 2px` + a soft
`0 12px 32px -12px` navy at 12%) and `--shadow-button`.

### Color rules

- **The primary action is pink**, as on entrelacs.ai: one per
  screen (Sign in, Submit, Start/Go to check-in). White text on
  the site's `#E62154` is 4.46:1, below AA, so buttons use the
  slightly darker `--action` (`#D81B4C`, 5.0:1). Secondary actions
  are white outline buttons with navy text.
- **Errors never rely on color alone.** Pink and error red are
  close in hue, so every error pairs `--destructive` with an icon,
  text and the `--danger-soft` background.
- **Pink text** under 18px uses `--brand-strong`. `--brand` is used
  for text only at display size (the HR figures, 60px).
- The selected answer is navy; options below it fill with
  `--scale-fill`, so the answer reads as a level.
- "Insufficient responses" and "No eligible employees" are normal
  states, not errors: they use `--info-soft`, never red.

## Typography

| Role             | Font              | Variable          | Notes                                   |
| ---------------- | ----------------- | ----------------- | --------------------------------------- |
| UI text          | DM Sans           | `--font-sans`     | Everything by default (as on the site)  |
| Display numbers  | Outfit            | `--font-display`  | The score and the 3 HR metrics          |
| Numerals         | Libre Baskerville | `--font-numeral`  | Italic Roman numerals I, II, III only (`aria-hidden`), as on the site |

Loaded with `next/font/google` (DM Sans 400/500/700, Outfit 600,
Libre Baskerville 400 italic), self-hosted at build time.

### Scale

| Use                         | Class                                          |
| --------------------------- | ---------------------------------------------- |
| Page title                  | `text-3xl font-bold tracking-tight text-heading` |
| Question (legend)           | `text-lg sm:text-xl font-bold tracking-tight text-heading` |
| Section title               | `text-xl font-bold tracking-tight text-heading` |
| Body                        | `text-base` (16px, never smaller for inputs)   |
| Label                       | `text-sm font-medium`                          |
| Helper / caption            | `text-sm text-muted-foreground`                |
| Score                       | `font-display text-5xl font-semibold tabular-nums` (on navy) |
| HR metric                   | `font-display text-6xl font-semibold tabular-nums text-brand` |

Headings use negative tracking (`tracking-tight`) and
`text-wrap: balance`. Numbers use `tabular-nums`.

## Border Radius

Base `--radius: 0.5rem` (8px, the site's button radius).

| Context                     | Class          | Size |
| --------------------------- | -------------- | ---- |
| Buttons, inputs, selects, scale | `rounded-lg` | 8px  |
| Cards, panels, skeletons    | `rounded-2xl`  | 16px |
| Alerts, notices             | `rounded-lg`   | 8px  |
| Pills, badges, bars         | `rounded-full` |      |

## Component Library

shadcn/ui 4 on top of Tailwind CSS v4, Next.js 16 + TypeScript,
style `base-nova` (Base UI primitives). Components live in
`components/ui/` and are added with the CLI, then restyled through
the tokens above. At the call site a `ui` component gets layout
classes only; repeated styling becomes a variant.

Brand variants in `components/ui`:

- `button`: `default` is the pink action (44px tall, semibold);
  `outline` is white with navy text; `inverse` is the outline
  button on navy (Sign out). Disabled buttons turn muted gray.
- `card`: `rounded-2xl border bg-card shadow-card`.
- `badge`: `brand` (pink-soft pill, "Draft").
- `input`, `select`: 44px tall on a white surface.

### Components we use

| shadcn component | Where                                               |
| ---------------- | --------------------------------------------------- |
| `button`         | All actions                                         |
| `input`, `label` | Login form                                          |
| `card`           | Question cards, result split card, history list, HR metric band |
| `radio-group`    | 0–10 answer scale (see below)                       |
| `select`         | HR team filter                                      |
| `alert`          | Inline errors                                       |
| `skeleton`       | Loading states                                      |
| `sonner`         | Short confirmations ("Check-in submitted") only     |
| `badge`          | Draft status                                        |

### The 0–10 answer scale

A `radio-group` styled as one segmented row of 11 options, not a
slider (sliders are imprecise on touch and hard to use with a
keyboard and screen readers).

- One `fieldset` per question; the question text is the `legend`.
- Options `0`…`10` in one row at every width; each is `flex-1`,
  `h-11` (44px), at least 24px wide (WCAG 2.5.8).
- Anchor captions under the ends: "0 Not at all" and
  "10 Completely".
- Unselected: white. Hover: `bg-accent`. Selected: navy with white
  bold text (also on hover). Options below the selected one:
  `bg-scale-fill`. Focus: inset pink ring.
- Keyboard: Tab enters the group, arrow keys change the value.

## Feedback States

| State            | Pattern                                                                 |
| ---------------- | ----------------------------------------------------------------------- |
| Loading          | `skeleton` blocks shaped like the final content; the app bar shows as a navy strip |
| Empty            | Short sentence plus the one action that fixes it ("Start check-in")     |
| Validation error | Inline under the field, `text-destructive` + icon, `aria-describedby`   |
| Request failure  | `alert` (destructive) with what failed and a Retry button; entered answers stay on screen |
| Saving           | Draft status reads "Saving…"; the clicked button shows a spinner, is disabled and `aria-busy` |
| Saved            | Green check + "Autosaved at 14:02" / "Saved at 14:02" (`aria-live="polite"`); no toast for draft saves, a toast only for the final submit |
| Save failed      | Status turns to "Couldn't save your answers" in `text-destructive` with an icon; "Save draft" is the retry; Submit stays disabled until a save succeeds |
| Withheld data    | `info-soft` notice: "Insufficient responses (fewer than 5)" in place of the number |

Rules:

- Buttons that send a request are disabled while it is in flight.
- Never clear form state on error.
- Errors say what happened and what to do, in plain words, never
  raw status codes.
- Status changes are announced through an `aria-live` region.

## Layout Patterns

- **App shell:** navy app bar (`min-h-16`) with the logo (links
  home), the role's navigation (employee: Check-in, Past
  check-ins; HR: Overview) with a pink underline on the current
  page, and the user's name, role and "Sign out" on the right. On
  mobile the employee navigation moves to a second row of two
  equal tabs. No sidebar.
- **Content width:** `max-w-3xl mx-auto px-4 sm:px-6`; HR uses
  `max-w-5xl`. `py-8` page padding, `gap-6` between blocks.
- **Login:** full-height split. Navy panel (logo, "Three
  questions. Yours alone.", a sentence on what HR can see, and on
  desktop the three questions with Roman numerals) beside a cream
  panel holding the form. On mobile the navy panel shrinks to the
  logo and the sentence, above the form.
- **Check-in:** title with the Draft badge; an "n of 3 answered"
  progress bar; one card per question with its pink Roman numeral
  (left on desktop, above the question on mobile); a sticky action
  bar at the bottom with the save status, "Save draft" (outline)
  and "Submit" (pink), side by side at every width.
- **Results:** one split card: navy panel with the score ring (pink
  arc, score out of 100) and a cream panel listing each answer
  with a 10-step bar and "n / 10", then how the score is computed.
  Actions below.
- **History:** one card with a row per check-in: date, "Score
  n / 100" with a bar, and "View"; the whole row is the link.
- **HR dashboard:** title with "Organization or team, month" and
  the team `select`; one card holding the three metrics side by
  side with dividers (stacked on mobile); the counting rule as a
  notice; a pink-soft panel stating what HR never sees.

## Icons

Lucide React (shadcn default). Stroke icons only, `size-4`. Used
only for status (error, info, saved check), loading (`Loader2`
with `animate-spin`), sign-out and the row chevron. Icons next to
text are `aria-hidden`.

## Copy

- English, sentence case, short.
- Use the exact strings from the exercise where given:
  "Insufficient responses", "No eligible employees".
- The assessment has no clinical meaning; avoid words like
  "diagnosis", "risk", or "health status" in the UI.
