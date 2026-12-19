# Progress Tracker

Update this file after every meaningful implementation
change.

## Current Phase

- Foundations: repo tooling and API scaffold merged; web scaffold
  and data model open with `ci` green.

## Current Goal

- Verify the Docker path, merge the web scaffold and the data
  model, then start the auth API.

## Time Log

Timebox: 4 hours including setup, tests and documentation.
Specification time is not part of the timebox. Times in UTC on
2026-12-19; work started at 15:15. GitHub numbers differ from the
plan numbers because small fix PRs were inserted.

| Plan | GitHub | Side | Opened | Merged |
| ---- | ------ | ---- | ------ | ------ |
| 1    | #1     | repo | 15:26  | 15:26  |
| 2    | #2     | api  | 15:29  | 15:38  |
| fix  | #3     | repo | 15:33  | 15:33  |
| fix  | #4     | repo | 15:40  | 15:41  |
| 3    | #5     | web  | 15:46  | —      |
| 4    | #6     | api  | 16:02  | —      |
| fix  | #7     | repo | —      | —      |

## Completed

- Context files (spec).
- Plan #1: CI with change detection and the `ci` aggregate,
  husky, lint-staged, commitlint, PR template, `db` service,
  `.env.example`.
- Plan #2: FastAPI scaffold, settings, error envelope, `/health`,
  OpenAPI export, Dockerfile, `api` service.
- Fixes: `setup-uv` pinned to a full tag; web lint-staged tasks
  run from `web/`.

## In Progress

- Plan #3 (GitHub #5): web scaffold; `ci` green, Docker path not
  yet verified.
- Plan #4 (GitHub #6): data model, migration, `scoring.py`, seed;
  `ci` green (database tests run in CI).
- `DEMO_PASSWORD` in `.env.example` (GitHub #7), needed by the
  seed on container start.

## Next Up

- Plan #5 `feat/05-auth-api`, then #6–#12 in the order of the PR
  plan in `ai-workflow-rules.md`.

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
- Docker Desktop needed WSL on the dev machine; until it runs,
  the Docker path is verified in CI only where CI covers it.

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
- The Hallmark design skill was reviewed and not adopted (João's
  decision, 2026-12-19). Anti-slop rules live in `ui-context.md`
  and the grep checks in `code-standards.md`.

## AI Usage Log

- Claude Code (Opus 5.5): drafted all context files from the
  brief, the Entrelacs site CSS and the author's previous projects;
  awaiting João's review.
- Claude Code (Opus 5.5): repo setup and PRs #1–#7 (tooling, API
  scaffold, web scaffold, data model, seed). Checked with ruff,
  pyright strict, pytest (locally and in CI), Next.js typecheck,
  lint and build, and a local run of the `/api` rewrite.
