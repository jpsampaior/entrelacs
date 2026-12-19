# AI Workflow Rules

## Approach

Spec-driven, in small pull requests merged one at a time. The context files define what to
build (`project-overview.md`), how it is structured
(`architecture.md`), how code is written (`code-standards.md`),
how it looks (`ui-context.md`) and where we are
(`progress-tracker.md`). Implement against them; do not infer or
invent behaviour.

The exercise is timeboxed to 4 hours. A smaller, working, tested
end-to-end flow beats a wider unfinished one. Each PR ends
running, tested and green in CI before the next begins.

## PR Plan (in order)

Each row is one branch and one pull request into `master`,
created only after the previous row is merged. PR rules are in
`code-standards.md`.

**A PR is backend, frontend or repo — never two of them.** Backend
PRs touch only `api/` (plus the `api` service in
`docker-compose.yml`); frontend PRs touch only `web/` (plus the
`web` service); repo PRs touch only root files (CI, hooks,
templates, README, `.env.example`, the `db` service).

| #   | Side  | Branch                   | Scope | Tests that prove it |
| --- | ----- | ------------------------ | ----- | ------------------- |
| 1   | repo  | `chore/01-repo-tooling`  | Root `package.json` with husky, lint-staged and commitlint; `.github/workflows/ci.yml` with change detection and the `ci` aggregate; PR template; `docker-compose.yml` with the `db` service; `.env.example`; `.gitignore`/`.editorconfig`; README stub | `ci` green; commitlint rejects a bad message |
| 2   | api   | `feat/02-api-scaffold`   | uv project, ruff/pyright/pytest config, `create_app`, settings, errors, `/health`, `wellbeing.openapi` export, Dockerfile, `api` service | `/health` test; error envelope tests |
| 3   | web   | `feat/03-web-scaffold`   | Next.js 16 app, shadcn `base-nova`, tokens and fonts, `providers.tsx`, `/api` rewrite, ESLint/Prettier config, Dockerfile, `web` service | Typecheck, lint, build; page served by `docker compose up` |
| 4   | api   | `feat/04-data-model`     | SQLAlchemy models, Alembic migration with every constraint and index, seed, test database fixtures and factories | Constraint tests (answer range, one draft per user, team in same org, submitted completeness) |
| 5   | api   | `feat/05-auth-api`       | Login/logout/me, session cookie, `current_user` / `require_employee` / `require_hr` | No cookie, tampered and expired cookie, wrong password, unknown email (same response), wrong role |
| 6   | web   | `feat/06-auth-ui`        | Regenerated API types, API client and error mapping, login page, role redirect, route guards, app shell | Typecheck, lint, build; manual login as each role |
| 7   | api   | `feat/07-checkins-api`   | Draft get/put, submit, history, detail, `scoring.py` | Scoring and rounding; draft lifecycle; incomplete submit; duplicate submit (409); another employee's check-in (404); HR on employee routes (403) |
| 8   | web   | `feat/08-checkins-ui`    | Regenerated types; check-in form with autosave and Save draft, results page, history page, all feedback states | Typecheck, lint, build; manual check at 375px and desktop with keyboard |
| 9   | api   | `feat/09-reports-api`    | Teams and summary endpoints, `aggregation.py` | Latest-check-in rule; drafts and out-of-month ignored; suppression under 5; exactly 5; zero eligible; other org's team (404); employee on HR routes (403); exact response key set |
| 10  | web   | `feat/10-reports-ui`     | Regenerated types; HR dashboard with organization overview, team filter in the URL, metric cards, withheld and no-eligible states | Typecheck, lint, build; manual check against the seed table |
| 11  | web   | `test/11-e2e`            | Playwright config and the employee journey; `e2e` job enabled in CI | E2E green in CI |
| 12  | repo  | `docs/12-readme`         | README (setup, demo accounts, test commands, reporting month, structure); the full description required by the brief, listing PRs #1–#11 | `docker compose up` from a clean clone following only the README |

A backend PR may change the API contract; the frontend PR that
follows regenerates `web/lib/api/schema.d.ts`. `master` may hold
stale generated types between those two merges; nothing on
`master` depends on them until the frontend PR lands.

If time runs short, cut polish inside the current PR, never a
later PR's tests or PR #12. An unfinished part is listed as such
in PR #12.

While `ci` runs on a PR, use the wait for the self-review of its
diff on GitHub; do not start the next branch until it is merged.

## Scoping Rules

- Work on one PR at a time; within it, one unit (an endpoint,
  a page) at a time.
- Prefer small, verifiable increments over large speculative
  changes.
- Backend unit first (schema, service, route, tests), then the
  screen that uses it.
- Do not combine unrelated system boundaries in one step.

## When to Split Work

Split an implementation step if it combines:

- A database migration and unrelated application code.
- Backend endpoints of different domains (auth, checkins,
  reports).
- A new screen and changes to shared `components/ui`.
- Behaviour not clearly defined in the context files.

If a change cannot be verified end to end quickly, the scope is
too broad — split it.

## Handling Missing Requirements

- Do not invent product behaviour not defined in the context
  files.
- If a requirement is ambiguous, resolve it in the relevant
  context file (with the reason) before implementing, and list it
  under Assumptions in `project-overview.md` so it reaches the PR.
- If it needs the user's decision, add it to Open Questions in
  `progress-tracker.md` and ask; do not guess.
- Never add a feature the exercise did not ask for (no month
  selector, registration, password reset, email, charts, dark
  mode, i18n).

## Protected Files

Do not modify unless explicitly asked:

- `context/*.md` contracts (architecture, standards, UI) — change
  them only when the user agrees to a change, then update the
  file before the code.
- `web/components/ui/*` beyond brand variants described in
  `ui-context.md`.
- `web/lib/api/schema.d.ts` by hand (regenerate it).
- Applied Alembic migrations (add a new one instead).
- `uv.lock`, `package-lock.json` by hand (use the package
  manager).

## Verification Before Claiming Done

A unit is done only when all of these pass and were actually run:

```bash
# backend (local uv; PostgreSQL from `docker compose up -d db`)
cd api && uv run ruff check . && uv run ruff format --check . && uv run pyright && uv run pytest

# frontend
cd web && npm run typecheck && npm run lint && npm run format:check && npm run build

# end to end (from PR #11)
docker compose up -d --build && cd web && npm run test:e2e
```

- Before the PR, also run the backend checks once inside the
  container (`docker compose run --rm api uv run pytest`) to prove
  the Docker path the reviewers use.
- Report failures with their output; never claim a check passed
  without running it.
- For UI work, open the page at 375px and at desktop width, tab
  through it with the keyboard, and check loading, empty, error
  and success states.
- Every invariant in `architecture.md` still holds.

## AI Usage Record

The entry PR (#12) must say which AI tools were used, for which parts, and how
the output was checked. Keep a running log under Session Notes in
`progress-tracker.md`: what the AI produced, what was changed by
hand, and which test or manual check verified it.

The author must understand every line before it is committed,
and be able to explain and change it live in the interview.

## Keeping Docs in Sync

Update the relevant context file whenever implementation changes:

- System architecture, endpoints or data model → `architecture.md`
- Code conventions → `code-standards.md`
- Visual rules or components → `ui-context.md`
- Scope or assumptions → `project-overview.md`
- Progress, decisions, open questions → `progress-tracker.md`

## Before Opening the Next PR

1. The current PR works within its scope via `docker compose up`.
2. All verification commands above pass locally.
3. No invariant in `architecture.md` was violated.
4. `progress-tracker.md` reflects the completed work and the
   elapsed time.
5. Commits follow Conventional Commits; the diff was self-reviewed.
6. The PR is open against `master` with the template filled in,
   and `ci` is green.
7. The author has reviewed and merged it (PR #12 stays open as the
   entry PR). Then the next branch is created from the updated
   `master`. Never start the next PR before the current one is
   merged.
