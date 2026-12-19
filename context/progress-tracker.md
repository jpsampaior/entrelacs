# Progress Tracker

Update this file after every meaningful implementation
change.

## Current Phase

- Delivered: every PR merged (GitHub #1–#18); the delivery PR,
  which adds `delivery.md`, stays open for review.

## Current Goal

- Review of the delivery PR.

## Time Log

Timebox: 4 hours including setup, tests and documentation.
Specification time is not part of the timebox. Times in UTC on
2026-12-19 from GitHub; work started at 15:15. Wall-clock time
includes installing WSL, reinstalling Docker Desktop and a reboot.
GitHub numbers differ from the plan numbers because small fix PRs
were inserted.

| Plan | GitHub | Side | Opened | Merged |
| ---- | ------ | ---- | ------ | ------ |
| 1    | #1     | repo | 15:26  | 15:26  |
| 2    | #2     | api  | 15:29  | 15:38  |
| fix  | #3     | repo | 15:33  | 15:33  |
| fix  | #4     | repo | 15:40  | 15:41  |
| 3    | #5     | web  | 15:46  | 16:05  |
| 4    | #6     | api  | 16:02  | 16:07  |
| fix  | #7     | repo | 16:04  | 16:05  |
| 5    | #8     | api  | 16:09  | 16:11  |
| fix  | #9     | api  | 16:13  | 16:14  |
| 6    | #10    | web  | 16:21  | 16:26  |
| 7    | #11    | api  | 16:28  | 16:30  |
| 8    | #12    | web  | 16:35  | 16:37  |
| 9    | #13    | api  | 16:40  | 16:41  |
| 10   | #14    | web  | 16:45  | 16:46  |
| 11   | #15    | web  | 16:48  | 16:51  |
| 12   | #16    | repo | 16:58  | 16:55  |
| review | #17  | repo | 17:10  | 17:36  |
| 13   | #18    | web  | 17:33  | 17:36 (after the timebox) |
| 14   | next   | repo | delivery PR with `delivery.md` | open |

## Completed

- Context files (spec).
- Plan #1: CI with change detection and the `ci` aggregate,
  husky, lint-staged, commitlint, PR template, `db` service,
  `.env.example`.
- Plan #2: FastAPI scaffold, settings, error envelope, `/health`,
  OpenAPI export, Dockerfile, `api` service.
- Plan #3: Next.js scaffold, brand tokens, fonts, providers,
  generated API types, `/api` rewrite, Dockerfile.
- Plan #4: data model, hand-written migration, constraint tests,
  `scoring.py`, seed, migrations + seed on container start.
- Plan #5: session auth (login, logout, me), role guards.
- Plan #6: login page, route guards, app shell, global 401.
- Plan #7: check-in draft upsert, submit, history, detail.
- Plan #8: check-in form with autosave, result, history.
- Plan #9: report aggregation, suppression, latest-per-employee
  query, HR routes.
- Plan #10: HR dashboard with team filter in the URL.
- Plan #11: Playwright employee journey (desktop and 375px) and
  the `e2e` CI job.
- Plan #12: README; this tracker; entry PR.
- Fixes: `setup-uv` pinned to a full tag; web lint-staged tasks
  run from `web/`; pytest runs inside the API image.
- Plan #13 (after the 4-hour timebox, author's request): brand
  redesign of every screen. Official Entrelacs logo and favicon,
  navy app bar with navigation, split sign-in screen, numbered
  questions with progress and a sticky action bar, score ring on
  the result, history as one list with score bars, HR metrics in
  one band with a privacy panel. The web image now copies
  `public/`. `ui-context.md` rewritten to match.

## In Progress

- Delivery PR open for review.

## Next Up

- Not done (out of scope or not reached): branch protection on
  `master` (required `ci`, no force push) is not configured;
  privacy mitigations listed in `project-overview.md` are not
  implemented.

## Open Questions

- None. Ambiguities are resolved under Assumptions in
  `project-overview.md`.

## Architecture Decisions

- Monorepo (`api/`, `web/`, root `docker-compose.yml`): the brief
  asks for one repository.
- Seed organizations are Acme Logistics and Globex Studio
  (fictional, as the brief requires; real company names were
  considered and rejected).
- Small PRs into `master`, merged one at a time with `ci` green;
  backend, frontend and repo changes never share a PR (author's
  rule). Each feature is a backend PR then a frontend PR, so the
  work still advances in working, tested steps. PR #12 stays open
  as the entry PR with the description the brief requires.
- CI: one required aggregate check `ci`; jobs run by changed side;
  a `types` job makes each frontend PR ship freshly generated API
  types.
- Frontend is Next.js 16 (App Router), the author's usual
  framework, instead of Vite. It is frontend only: data loads in
  the browser with TanStack Query; no Route Handlers, Server
  Actions or server-side API calls, so FastAPI stays the single
  backend and security boundary. Trade-off: skeletons on first
  paint.
- Session in an HttpOnly, SameSite=Lax cookie on one origin
  (a Next.js rewrite forwards `/api` to FastAPI; no nginx);
  identity reloaded from the database on every request.
- Sync SQLAlchemy 2 + psycopg 3 with `def` routes: simpler
  sessions and transaction-rollback tests than async, enough for
  this load.
- Pure `scoring.py` / `aggregation.py` modules so the rules are
  unit-tested without a database; `Decimal` with half-up rounding.
- One draft per employee enforced by a partial unique index;
  submit uses `SELECT … FOR UPDATE` so repeats get 409.
- Resources of other users return 404; wrong role returns 403.
- UI: shadcn/ui `base-nova` + Tailwind v4, light theme. Primary
  actions use brand navy (`#16223B`), not brand pink, because the
  pink is too close to the error red.
- 0–10 answers use a segmented radio group, not a slider.
- API types are generated from FastAPI's OpenAPI; `lib/api/types.ts`
  holds short aliases only. `Decimal` values are sent as JSON
  numbers via a shared `Score` type, since Pydantic 2 serializes
  `Decimal` as a string by default.
- Drafts autosave on every answer (full-state `PUT`, serialized
  with a TanStack mutation scope) and a "Save draft" button stays
  visible with an "Autosaved at …" status: nothing is lost on
  reload, and the brief's explicit save is visible to reviewers.
- Conventions follow the author's previous projects:
  ruff + pyright strict, router/service split, `{code, message}`
  errors, Prettier without semicolons, Conventional Commits,
  comment and extraction rules. Language switched to English for
  this exercise.

## Session Notes

- Commits: several per PR, one per subject (author's request,
  2026-12-19).
- `scoring.py` landed with the data model (plan #4) because the
  seed stores real scores.
- The seed reads the shared demo password from `DEMO_PASSWORD`
  instead of a literal (ruff S105, GitGuardian).
- create-next-app 16.5 enables `cacheComponents` and
  `partialPrefetching`; removed, since data loads in the browser.
- shadcn 4 ships its own `cn` package instead of clsx +
  tailwind-merge.
- Docker Desktop needed WSL on the dev machine; after installing
  WSL and reinstalling Docker the full stack was verified locally.
- PRs are merged with **rebase merge**, not squash, to keep the
  one-commit-per-subject history (author's request); the plan in
  spec first said squash (now updated in `architecture.md` and `code-standards.md`).
- SQLAlchemy 2.1 deprecates `select().distinct(col)`; the report
  query uses `postgresql.distinct_on`.
- Sign-out keeps the `["me"]` query (set to `null`) and removes the
  rest: clearing the whole cache detached the guards' observer.

- `astral-sh/setup-uv` publishes no floating major tag, so CI pins
  it to a full version (`v10.4.2`); other actions use majors.
- Starlette's `TestClient` requires `httpx2` (plain `httpx` is
  deprecated there), so the API dev group uses `httpx2`.
- GitGuardian flags demo secrets written in `docker-compose.yml`;
  the `api` service reads demo values from `.env.example` instead.

- Brand tokens were read from the `:root` CSS variables of
  entrelacs.ai on 2026-12-19.
- Package versions were checked on npm and PyPI on 2026-12-19
  (see `architecture.md`).
- Local tooling (2026-12-19): uv 0.14.0, Python 3.14.10 (via uv),
  Node 24.12, Docker 29.10. Development runs the API locally with
  uv against PostgreSQL in Docker; reviewers use Docker only.
- The Hallmark design skill was first reviewed and not adopted;
  later the same day João asked for it on the redesign (plan #13).
  Its rules (tokens only, focus rings, no eyebrows or tracked
  caps, no invented figures) and its `sloplint` linter were applied
  to approved static mockups first; the skill itself is not
  installed in the repo. The one remaining linter finding is the
  seed name "Acme", kept on purpose.
- Primary buttons are now pink like the site, in a darker shade
  (`#D81B4C`) because white on `#E62154` is 4.46:1, below AA.

## AI Usage Log

- Claude Code (Opus 5.5), plan #13: extracted the logo and brand
  values from entrelacs.ai, built static HTML mockups for approval,
  then applied them to `web/`. Checked with typecheck, lint,
  Prettier, the style grep checks, the Docker build, the Playwright
  journey (desktop and 375px, test unchanged) and manual runs of
  every screen at 1280px and 375px as employee and HR. Bugs found
  and fixed in those runs: logo missing from the image (`public/`
  not copied), hover hiding the chosen answer, the scale clipped at
  375px.

- Claude Code (Opus 5.5): drafted all context files from the
  brief, the Entrelacs site CSS and the author's previous projects;
  awaiting João's review.
- Claude Code (Opus 5.5): repo setup and PRs #1–#7 (tooling, API
  scaffold, web scaffold, data model, seed). Checked with ruff,
  pyright strict, pytest (locally and in CI), Next.js typecheck,
  lint and build, and a local run of the `/api` rewrite.
- Claude Code (Opus 5.5): PRs #8–#16 (auth, check-ins, reports,
  e2e, README). Checked with ruff, pyright strict, pytest (86
  tests, locally, in the API image and in CI), Next.js typecheck,
  lint, Prettier and build, the Playwright journey (locally and in
  CI), and manual runs in the browser at 375px and desktop for
  every screen (loading, empty, withheld, error and success
  states). Bugs found by those checks and fixed: sign-out did not
  redirect; `DISTINCT ON` deprecation; pytest inside the image.
