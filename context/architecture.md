# Architecture

## System Overview

Three services started by one `docker compose up`:

```
Browser
  │  same origin: http://localhost:3000
  ▼
web  (Next.js server: renders the React app, rewrites /api/* → api)
  │
  ▼
api  (FastAPI on uvicorn, port 8000, internal only)
  │  SQLAlchemy 2 + psycopg 3
  ▼
db   (PostgreSQL 18, port 5432; exposed on localhost only for tests)
```

The browser talks to a single origin. A Next.js rewrite forwards
`/api/*` to the API, so the session cookie is first-party and no
CORS is needed.

Next.js is the frontend only. FastAPI is the single backend and
the single security boundary: no Next.js Route Handlers, Server
Actions or server-side fetches to the API (see Frontend
Architecture).

## Stack and Versions

Versions checked against npm and PyPI on 2026-12-19. Use these
majors. Scaffolders (`create-next-app`, `shadcn init`, `uv init`)
may pin newer minors; keep what they produce. If a tool breaks on
a new major, pin the previous major and record it under
Architecture Decisions in `progress-tracker.md`.

### Backend (`api/`)

| Concern            | Choice                                          |
| ------------------ | ----------------------------------------------- |
| Language           | Python 3.14                                     |
| Package manager    | uv, `uv.lock` committed                         |
| Web framework      | FastAPI 0.168, uvicorn 0.58                     |
| Validation         | Pydantic 2.14, pydantic-settings 2.16           |
| ORM / SQL          | SQLAlchemy 2.1 (sync engine, 2.0-style `select`)|
| Driver             | psycopg 3.3 (`psycopg[binary]`)                 |
| Migrations         | Alembic 1.20                                    |
| Password hashing   | pwdlib 0.4 with Argon2 (`pwdlib[argon2]`)       |
| Session token      | PyJWT 2.15, HS256                               |
| Lint / format      | ruff 0.17                                       |
| Types              | pyright 1.1.414, strict mode                    |
| Tests              | pytest 9.2, FastAPI `TestClient`                |

### Frontend (`web/`)

| Concern            | Choice                                          |
| ------------------ | ----------------------------------------------- |
| Framework          | Next.js 16 (App Router, Turbopack, `output: "standalone"`) |
| UI                 | React 19, TypeScript (strict)                   |
| Routing            | Next.js App Router (file-based)                 |
| Server state       | TanStack Query 5                                |
| Forms              | react-hook-form 7 + zod 4 (`@hookform/resolvers`) |
| API client / types | `openapi-typescript` 7 + `openapi-fetch` 0.17   |
| Components         | shadcn/ui 4, style `base-nova` (Base UI), Tailwind CSS 4 |
| Icons / toasts     | lucide-react, sonner                            |
| E2E tests          | Playwright 1.66                                 |
| Lint / format      | ESLint (flat config, `eslint-config-next` 16), Prettier |

### Infrastructure

| Concern     | Choice                                                   |
| ----------- | -------------------------------------------------------- |
| Database    | `postgres:18-alpine`; volume mounted at `/var/lib/postgresql` (the PG 18 image layout) |
| API image   | `ghcr.io/astral-sh/uv` Python 3.14 base, non-root user   |
| Web image   | multi-stage: Node 24 build → Node 24 slim running the standalone `server.js`, non-root, port 3000 |
| Node        | 24 LTS (`.nvmrc`)                                        |

Reviewers need only Docker: `docker compose up` is the documented
way to run everything, and the README must work with nothing else
installed.

For development, the API also runs locally with uv 0.14 and
Python 3.14 (`api/.python-version`), so the editor, pyright,
pytest and git hooks use a local `api/.venv`. Only PostgreSQL
stays in Docker (`docker compose up -d db`, port 5432 on
localhost). Node 24 runs `next dev` (port 3000, rewriting `/api`
to `http://localhost:8000`) and Playwright.

### The `/api` rewrite

`next.config.ts` declares one rewrite: `/api/:path*` →
`${API_URL}/api/:path*`. Rewrites are resolved when the app is
built, so `API_URL` is a **build argument** of the web image
(`http://api:8000` in Compose) and an env var for `next dev`
(`http://localhost:8000`). Confirm this against the installed
Next.js docs before writing the Dockerfile.

## Repository Layout

```
.
├── api/
│   ├── pyproject.toml, uv.lock, alembic.ini, Dockerfile
│   ├── migrations/              # Alembic
│   ├── src/wellbeing/
│   │   ├── main.py              # create_app(settings) factory
│   │   ├── config.py            # Settings (pydantic-settings)
│   │   ├── db.py                # engine, session dependency
│   │   ├── errors.py            # error codes, exceptions, handlers
│   │   ├── models.py            # SQLAlchemy tables (all domains)
│   │   ├── auth/                # router.py, service.py, schemas.py, deps.py
│   │   ├── checkins/            # router.py, service.py, schemas.py, scoring.py
│   │   ├── reports/             # router.py, service.py, schemas.py, aggregation.py
│   │   └── seed.py              # demo data, idempotent
│   └── tests/
├── web/
│   ├── package.json, next.config.ts, components.json, Dockerfile
│   ├── app/                     # routes only (thin page.tsx / layout.tsx)
│   │   ├── layout.tsx, providers.tsx, globals.css, page.tsx (role redirect)
│   │   ├── login/page.tsx
│   │   ├── (employee)/layout.tsx          # employee guard + shell
│   │   ├── (employee)/checkin/page.tsx
│   │   ├── (employee)/checkins/page.tsx
│   │   ├── (employee)/checkins/[id]/page.tsx
│   │   ├── (hr)/layout.tsx                # HR guard + shell
│   │   └── (hr)/reports/page.tsx
│   ├── components/ui/           # shadcn generated
│   ├── components/              # app shell, brand, feedback states
│   ├── features/auth/           # login form, session hook, role guard
│   ├── features/checkin/        # check-in form, answer scale, results, history, hooks
│   ├── features/reports/        # dashboard, metric cards, hooks
│   ├── lib/api/                 # client.ts, schema.d.ts (generated), types.ts (aliases), errors.ts
│   ├── lib/utils.ts
│   └── e2e/                     # Playwright
├── .github/
│   ├── workflows/ci.yml
│   └── pull_request_template.md
├── .husky/, package.json        # root: husky, lint-staged, commitlint only
├── docker-compose.yml
├── .env.example
├── context/                     # these spec files
└── README.md
```

Inside each backend domain: `router.py` handles HTTP only (parse,
call service, return schema); `service.py` holds the logic and
does not import FastAPI; pure calculations (`scoring.py`,
`aggregation.py`) import neither FastAPI nor SQLAlchemy so they
can be unit-tested directly.

## Data Model

All primary keys are UUIDs generated in Python with `uuid.uuid7()`
(time-ordered, not guessable from neighbours). Timestamps are
`timestamptz`, stored and compared in UTC.

### `organizations`

| Column | Type | Notes        |
| ------ | ---- | ------------ |
| `id`   | uuid | PK           |
| `name` | text | unique       |

### `teams`

| Column            | Type | Notes                                 |
| ----------------- | ---- | ------------------------------------- |
| `id`              | uuid | PK                                    |
| `organization_id` | uuid | FK → organizations                    |
| `name`            | text | unique per organization               |

Unique `(id, organization_id)` so users can reference both.

### `users`

| Column            | Type | Notes                                         |
| ----------------- | ---- | --------------------------------------------- |
| `id`              | uuid | PK                                            |
| `email`           | text | unique, stored lowercase                      |
| `password_hash`   | text | Argon2                                        |
| `full_name`       | text |                                               |
| `role`            | enum `user_role` | `employee` \| `hr`                |
| `organization_id` | uuid | FK → organizations                            |
| `team_id`         | uuid | nullable                                      |

Constraints:

- `CHECK ((role = 'employee') = (team_id IS NOT NULL))` — employees
  have exactly one team, HR users have none.
- Composite FK `(team_id, organization_id) → teams(id,
  organization_id)` — a user's team always belongs to the user's
  organization.

### `checkins`

| Column         | Type        | Notes                                  |
| -------------- | ----------- | -------------------------------------- |
| `id`           | uuid        | PK                                     |
| `user_id`      | uuid        | FK → users                             |
| `status`       | enum `checkin_status` | `draft` \| `submitted`       |
| `connected`    | smallint    | nullable, 0–10 (question 1)            |
| `supported`    | smallint    | nullable, 0–10 (question 2)            |
| `workload`     | smallint    | nullable, 0–10 (question 3)            |
| `score`        | numeric(4,1)| nullable; set only on submit           |
| `created_at`   | timestamptz | default `now()`                        |
| `updated_at`   | timestamptz | updated on every draft save            |
| `submitted_at` | timestamptz | nullable; set only on submit           |

Constraints:

- `CHECK (x BETWEEN 0 AND 10)` on each answer column.
- `CHECK (status = 'draft' AND score IS NULL AND submitted_at IS
  NULL OR status = 'submitted' AND connected IS NOT NULL AND
  supported IS NOT NULL AND workload IS NOT NULL AND score IS NOT
  NULL AND submitted_at IS NOT NULL)`.
- Partial unique index `ON checkins(user_id) WHERE status =
  'draft'` — at most one draft per employee.
- Index `ON checkins(status, submitted_at)` for the report query.

The database enforces these rules even if application code is
wrong. Answers are stored as three named columns, not a JSON blob,
so the constraints can be expressed.

## Authentication and Sessions

- `POST /api/auth/login` verifies email + password (pwdlib/Argon2)
  and sets a cookie `session` containing a JWT (HS256) with claims
  `sub` (user id), `iat`, `exp` (8 hours). Nothing else goes in
  the token.
- Cookie flags: `HttpOnly`, `SameSite=Lax`, `Path=/`, `Secure`
  when `COOKIE_SECURE=true` (false only for local http).
- Login failure returns the same `401 INVALID_CREDENTIALS` for an
  unknown email and a wrong password. When the email is unknown, a
  dummy hash is still verified so both cases take the same time.
- `POST /api/auth/logout` clears the cookie.
- `GET /api/auth/me` returns the current user (`id`, `fullName`,
  `role`, `organizationName`, `teamName`).
- CSRF: `SameSite=Lax` plus a JSON-only API (the server rejects
  non-`application/json` bodies), so cross-site forms cannot send
  a valid request.

### Identity on every request

The `current_user` dependency decodes the cookie and **loads the
user from the database** on every request. Role, organization and
team come from that row, never from the token payload, the URL,
the query string or the body. Dependencies `require_employee` and
`require_hr` wrap it and return 403 `FORBIDDEN` for the wrong
role.

## API

All routes live under `/api`. JSON bodies use camelCase
(`alias_generator=to_camel`); request schemas use
`extra="forbid"`. No route accepts a user id or organization id
as input.

### Errors

One envelope for every error:

```json
{ "code": "INVALID_INPUT", "message": "Answer all three questions before submitting." }
```

| Status | Code                  | When                                         |
| ------ | --------------------- | -------------------------------------------- |
| 401    | `UNAUTHENTICATED`     | Missing, invalid or expired session          |
| 401    | `INVALID_CREDENTIALS` | Wrong email or password                      |
| 403    | `FORBIDDEN`           | Authenticated but wrong role                 |
| 404    | `NOT_FOUND`           | Resource absent **or not owned / not in org**|
| 409    | `NO_DRAFT`            | Submit called with no draft (e.g. already submitted) |
| 422    | `INVALID_INPUT`       | Body or query fails validation               |
| 422    | `INCOMPLETE_CHECKIN`  | Submit with a missing answer                 |
| 500    | `INTERNAL`            | Unexpected error                             |

Validation messages name the field, never echo submitted values.
Resources owned by someone else return 404, not 403, so their
existence is not revealed.

### Endpoints

| Method | Path                           | Role     | Purpose |
| ------ | ------------------------------ | -------- | ------- |
| POST   | `/api/auth/login`              | public   | Start session |
| POST   | `/api/auth/logout`             | any      | End session |
| GET    | `/api/auth/me`                 | any      | Current user |
| GET    | `/api/checkins`                | employee | Own submitted check-ins, newest first (id, submittedAt, score) |
| GET    | `/api/checkins/draft`          | employee | Own draft, or `{"draft": null}` |
| PUT    | `/api/checkins/draft`          | employee | Create or update own draft; each answer `0–10` or `null` |
| POST   | `/api/checkins/draft/submit`   | employee | Validate, score, submit own draft |
| GET    | `/api/checkins/{id}`           | employee | One own submitted check-in with answers and score |
| GET    | `/api/reports/teams`           | hr       | Teams of the caller's organization (id, name) |
| GET    | `/api/reports/summary?teamId=` | hr       | Aggregate for the organization, or one of its teams |
| GET    | `/health`                      | public   | Liveness (`{"status":"ok"}`) |

The draft is a singleton per employee, so it is addressed as
`/draft`, not by id.

### Report response

```json
{
  "reportingMonth": "2026-12",
  "scope": { "type": "team", "name": "Engineering" },
  "eligibleEmployees": 8,
  "respondents": 6,
  "participationPercent": 75.0,
  "averageScore": 68.3,
  "averageWithheld": false
}
```

- `participationPercent` is `null` when `eligibleEmployees` is 0.
- `averageScore` is `null` and `averageWithheld` is `true` when
  `respondents < 5`.
- The response never contains user ids, names, individual answers
  or individual scores. Tests assert the exact set of keys.

## Business Rules

### Scoring (`checkins/scoring.py`)

`score = round_half_up(mean(connected, supported, workload) × 10, 1)`,
computed with `Decimal`: `Decimal(sum * 10) / 3`, quantized to
`0.1` with `ROUND_HALF_UP`. Python's `round()` (banker's rounding)
and floats are not used.

Responses serialize scores, averages and participation as JSON
numbers through the shared `Score` type (`PlainSerializer(float)`),
after rounding. The `float` conversion happens only at the JSON
boundary, so the rounded one-decimal value is what is sent.

### Draft and submit (`checkins/service.py`)

- `PUT /draft` upserts the single draft (insert if none, else
  update). Partial answers are allowed. The body always carries
  all three answers (full state, `null` for unanswered), so the
  call is idempotent and a later save repairs a failed one.
- Submit runs in one transaction: `SELECT … FOR UPDATE` the
  caller's draft; if none → 409 `NO_DRAFT`; if any answer missing
  → 422 `INCOMPLETE_CHECKIN`; else set `score`, `status =
  submitted`, `submitted_at = now()`. A second concurrent or
  repeated submit finds no draft and gets 409. This, plus the
  partial unique index, is the server-side duplicate protection.
- Submitted check-ins are never updated. No endpoint can modify
  them.
- After a submit, the employee may start a new draft (repeat
  check-ins are allowed; the report uses the latest).

### Reporting (`reports/service.py`, `reports/aggregation.py`)

- Reporting month is fixed by setting `REPORTING_MONTH` (default
  `2026-12`, December 2026). Window on `submitted_at`, in UTC:
  `[2026-12-01T00:00:00Z, 2027-01-01T00:00:00Z)`. The end is
  computed as the first day of the next month (handles the year
  rollover), never as "day 31 23:59:59".
- Eligible employees: users with `role = employee` in the scope
  (organization, or team). HR users are never eligible.
- Respondent rows: for each eligible employee, the submitted
  check-in with the greatest `(submitted_at, id)` inside the
  window (`DISTINCT ON (user_id)`). Drafts never count.
- `respondents` = number of those rows.
- `participationPercent` = `respondents / eligible × 100`, half-up
  to 1 decimal; `null` if `eligible = 0`.
- `averageScore` = mean of the respondents' stored scores, half-up
  to 1 decimal with `Decimal`; withheld if `respondents <
  MIN_RESPONDENTS` (`5`, a named constant).
- `teamId` that does not belong to the caller's organization →
  404, same as a non-existent team.
- The SQL returns only the list of scores and the eligible count;
  `aggregation.py` turns them into the response, so the rules are
  unit-tested without a database.

## Seed Data (`seed.py`)

Idempotent (`python -m wellbeing.seed` truncates and recreates).
Runs automatically on container start after `alembic upgrade
head`. All data is fictional.

| Organization   | Team        | Employees | Submitted in month | Purpose |
| -------------- | ----------- | --------- | ------------------ | ------- |
| Acme Logistics | Engineering | 8         | 6 (one with 2 submissions) | Average shown, latest rule |
| Acme Logistics | Sales       | 5         | 3                  | Average withheld (1–4) |
| Acme Logistics | Support     | 4         | 0 (2 drafts)       | No responses, drafts ignored |
| Acme Logistics | Legal       | 0         | —                  | "No eligible employees" |
| Globex Studio  | Design      | 7         | 5                  | Exactly at threshold |
| Globex Studio  | Operations  | 6         | 4 (+1 in previous month) | Withheld, out-of-window ignored |
| Globex Studio  | Finance     | 3         | 0                  | No responses |

Seeded submissions are dated inside December 2026 and no later
than the seed run, never in the future. The "previous month"
submission is dated in November 2026 (UTC). Because December is
the current month, a check-in submitted live in the demo appears
in the dashboard.

Plus one HR user per organization. Demo accounts use
`@<org>.test` emails and one shared local-only password, listed in
`README.md` and `.env.example`, clearly marked as demo-only.

## Frontend Architecture

- **Rendering: client-side data loading.** `app/layout.tsx` is a
  Server Component that renders only the HTML shell, fonts and
  `providers.tsx` (a `"use client"` component holding the
  `QueryClientProvider` and the toaster). Pages and the
  `(employee)` / `(hr)` layouts are thin files that render a
  `"use client"` feature component; that component loads data in
  the browser with TanStack Query through `/api`.
  - FastAPI stays the only place that checks the session and
    permissions; the Next.js server never calls the API and never
    forwards cookies.
  - Not used: Route Handlers (`app/api/`), Server Actions,
    `fetch` in Server Components, `middleware`/`proxy` files.
  - Trade-off: first paint shows skeletons instead of data;
    accepted for this exercise.
- **Before writing Next.js code**, read the relevant guide in
  `web/node_modules/next/dist/docs/`: Next.js 16 changed APIs and
  conventions, and training data may describe older versions.
- **Routes** (App Router, `web/app/`): `/login`; `/` redirects by
  role; employee group: `/checkin` (the draft form, empty when
  there is no draft), `/checkins` (history), `/checkins/[id]`
  (result); HR group: `/reports`. Each group's `layout.tsx` uses
  the `["me"]` query to redirect a missing session to `/login` and
  a wrong role to its home. These guards only improve UX; the API
  is the security boundary.
- The selected team on the HR dashboard lives in the URL
  (`/reports?team=<id>`), so a reload or a shared link keeps it.
- **Server state**: TanStack Query for all API reads and writes.
  Query keys: `["me"]`, `["draft"]`, `["checkins"]`,
  `["checkin", id]`, `["teams"]`, `["summary", teamId ?? "org"]`.
  Mutations invalidate the keys they change. No other global
  state library.
- **API client** (`lib/api/client.ts`): `openapi-fetch` on the page's
  own origin (the schema's paths already start with `/api`), typed by `schema.d.ts`, generated
  from the API's OpenAPI document (`npm run gen:api`). Never
  hand-write response types. A 401 anywhere clears the `me` query
  and redirects to `/login`.
- **Forms**: react-hook-form + zod schema mirroring the API rules
  for instant feedback; the server remains the authority and its
  `INVALID_INPUT` / `INCOMPLETE_CHECKIN` errors are mapped back
  onto the form.
- Form state stays in memory when a save or submit fails; the
  form is never reset on error.
- **Draft autosave:** every answer change sends `PUT /draft` with
  the full form state. "Save draft" sends the same request on
  demand. All draft saves share one TanStack Query mutation
  `scope` (`{ id: "draft" }`) so they run one at a time, in order;
  a stale response can never overwrite a newer answer. No
  debounce: answers are discrete clicks.
- The draft is created by the first save; there is no separate
  "start" request.
- **Submit** is enabled only when all three answers are set, no
  draft save is pending, and the last save succeeded (the server
  submits the stored draft, so it must match the screen). It is
  disabled while its own request is in flight.

## Testing Strategy

| Layer        | Tool                     | Covers |
| ------------ | ------------------------ | ------ |
| Unit         | pytest                   | `scoring.py`, `aggregation.py` (rounding, threshold, zero eligible) |
| API / integration | pytest + TestClient + real PostgreSQL | auth, role and organization isolation, draft/submit lifecycle, duplicate submit, latest-check-in rule, suppression, response key sets |
| E2E          | Playwright against `docker compose` | employee: log in → answer partially → save → reload → finish → submit → see score |

- Integration tests run against a separate database
  (`wellbeing_test`), created by migrations; each test runs in a
  transaction that is rolled back. Tests build their own data with
  small factory functions, never the demo seed.
- No mocking of the database or of SQLAlchemy.

## CI and Merge Rules

### Workflow (`.github/workflows/ci.yml`)

```yaml
on:
  pull_request:
    branches: [master]
  push:
    branches: [master]

concurrency:
  group: ci-${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}

permissions:
  contents: read
```

| Job       | Runs when | Steps |
| --------- | --------- | ----- |
| `changes` | always | `git diff --name-only` against the PR base (or the previous commit on `master`); outputs `api`, `web`, `repo` flags |
| `api`     | `api/` changed, or push to `master` | `astral-sh/setup-uv`, `uv sync --frozen`, `ruff check`, `ruff format --check`, `pyright`, `pytest` against a `postgres:18-alpine` service container |
| `web`     | `web/` changed, or push to `master` | `actions/setup-node` (Node 24, npm cache), `npm ci`, `typecheck`, `lint`, `format:check`, `build` |
| `types`   | `web/` changed | uv + Node; `npm run gen:api`, then `git diff --exit-code web/lib/api/`: a frontend PR must ship types generated from the current API |
| `e2e`     | any change, once `web/e2e/` exists (PR #11 on) | `docker compose up -d --build --wait`, `npx playwright install --with-deps chromium`, `npm run test:e2e`; uploads the Playwright report as an artifact on failure |
| `ci`      | always (`if: always()`) | needs all jobs above; fails if any of them failed or was cancelled (skipped is fine). **This is the only required check.** |

- Backend PRs never fail because the frontend's generated types
  are stale; the next frontend PR is the one that must regenerate
  them (`types` job). Pushes to `master` run `api` and `web` in
  full.
- Only official actions (`actions/*`, `astral-sh/setup-uv`),
  pinned to a major version.
- No secrets are needed: CI uses the demo `.env.example` values.
- A single aggregate `ci` check keeps the branch rule stable when
  jobs are added or renamed.

### Branch rule on `master`

Configured once in the GitHub repository (ruleset or branch
protection; the repository is public, so both are available):

- Changes reach `master` only through a pull request.
- Required status check: `ci`, and the branch must be up to date
  with `master` before merging.
- No force pushes, no deletion of `master`.
- No required approvals (single author; a required approval would
  block every merge).

PRs are merged one at a time (rebase merge, keeping one commit per subject). Every change that reaches
`master` has passed the jobs for the side it touched. The rule is
created right after PR #1 merges, when the `ci` check exists.

## Configuration

`pydantic-settings`, `hide_input_in_errors=True`. Variables (see
`.env.example`): `DATABASE_URL`, `JWT_SECRET` (min 32 chars),
`SESSION_HOURS` (8), `COOKIE_SECURE` (false locally),
`REPORTING_MONTH` (`2026-12`), `EXPOSE_DOCS` (true locally). The
app refuses to start if a required value is missing.

## Invariants

These must hold after every change. Breaking one is a bug even if
tests pass.

1. Identity, role, organization and team are derived only from
   the session cookie + a database lookup.
2. An employee can read and write only their own check-ins.
3. HR responses never contain individual answers, individual
   scores, names, emails or user ids.
4. HR can read only their own organization; another
   organization's team id behaves as non-existent (404).
5. The average is never sent when respondents < 5.
6. Scores are computed and answers validated on the server only.
7. Submitted check-ins are immutable.
8. At most one draft per employee (database-enforced).
9. Logs never contain answers, scores, passwords, tokens or
   cookies.
10. No secret for a real service is committed; demo credentials
    are marked local-only.
