# Employee & HR Wellbeing Portal

Take-home exercise for the Entrelacs Full-Stack Web Developer role.
Fictional assessment with no clinical meaning; synthetic data only.

Employees answer three questions from 0 to 10, can save an
incomplete check-in and come back to it, and see their score after
submitting. HR sees aggregate numbers for the reporting month, by
organization or team, with the average withheld under 5
respondents.

## Quick start

Requires Docker (Docker Desktop on Windows/macOS).

```bash
docker compose up --build --wait
```

Open <http://localhost:3000>. The `api` container runs the
migrations and loads the demo data on every start (the seed
truncates and recreates, so a restart resets the data).

| Service | URL                                 |
| ------- | ----------------------------------- |
| web     | http://localhost:3000               |
| api     | http://localhost:3000/api (proxied) |
| docs    | http://localhost:3000/api/docs      |
| db      | localhost:5432                      |

Configuration comes from [`.env.example`](.env.example); create a
`.env` next to it to override values. All values there are
local-only demo values.

## Demo accounts

Every account uses the password `demo-local-only`
(`DEMO_PASSWORD` in `.env.example`). Reporting month: **December
2026** (`REPORTING_MONTH=2026-12`, UTC).

| Account                   | Role     | Organization · team | What it shows                                                         |
| ------------------------- | -------- | ------------------- | --------------------------------------------------------------------- |
| `hr@acme.test`            | HR       | Acme Logistics      | Org 9/17; Engineering average; Sales withheld; Legal has no employees |
| `hr@globex.test`          | HR       | Globex Studio       | Design at exactly 5 respondents; Finance with 0                       |
| `ada.almeida@acme.test`   | employee | Acme · Engineering  | Past check-ins in December                                            |
| `nico.novak@acme.test`    | employee | Acme · Support      | Support employees have open drafts                                    |
| `edda.eklund@globex.test` | employee | Globex · Finance    | No check-ins yet: start from an empty form                            |

Employee emails follow `first.last@<org>.test`; each team has more
(see `api/src/wellbeing/seed.py`).

### Seeded scenarios

| Org    | Team        | Employees | Submitted in Dec | Notes                                        |
| ------ | ----------- | --------- | ---------------- | -------------------------------------------- |
| Acme   | Engineering | 8         | 6                | one submitted twice: only the latest counts  |
| Acme   | Sales       | 5         | 3                | average withheld (fewer than 5)              |
| Acme   | Support     | 4         | 0                | 2 open drafts (never counted)                |
| Acme   | Legal       | 0         | 0                | "No eligible employees"                      |
| Globex | Design      | 7         | 5                | exactly at the threshold                     |
| Globex | Operations  | 6         | 4                | one submitted only in November (not counted) |
| Globex | Finance     | 3         | 0                |                                              |

## Tests

Backend (needs the database: `docker compose up -d db`):

```bash
cd api
uv run --env-file ../.env.example pytest
```

Or inside the image, as CI and reviewers would:

```bash
docker compose run --rm api uv run pytest
```

Frontend checks and end-to-end (the e2e runs against the Compose
stack):

```bash
cd web
npm ci
npm run typecheck && npm run lint && npm run format:check
npx playwright install chromium
npm run test:e2e
```

## Local development

- API (with `docker compose up -d db`):

  ```bash
  cd api && uv sync
  uv run --env-file ../.env.example alembic upgrade head
  uv run --env-file ../.env.example python -m wellbeing.seed
  uv run --env-file ../.env.example uvicorn wellbeing.main:create_app --factory --reload
  ```

- Web: `cd web && npm ci && npm run dev` (proxies `/api` to
  `http://localhost:8000`).
- API types: after changing an endpoint, `cd web && npm run gen:api`
  regenerates `lib/api/schema.d.ts` from FastAPI's OpenAPI; CI fails
  if they drift.

## Structure

```
api/            FastAPI, SQLAlchemy 2, Alembic, pytest
  src/wellbeing/
    auth/       login, logout, me; session cookie; role guards
    checkins/   draft, submit, history; scoring.py
    reports/    teams, summary; aggregation.py (suppression)
    models.py   organizations, teams, users, checkins
    seed.py     demo data
  migrations/   Alembic (hand-written initial schema)
  tests/        unit (no DB), api, db
web/            Next.js 16 (App Router), TanStack Query, shadcn/ui
  app/          routes: /login, /checkin, /checkins, /checkins/[id], /reports
  features/     auth, checkin, reports
  lib/api/      generated types, typed client, error mapping
  e2e/          Playwright
context/        specification, architecture, standards, progress
```

## How it works

- **One origin.** Next.js rewrites `/api/*` to FastAPI, so the
  session is an HttpOnly, SameSite=Lax cookie and the browser never
  holds a token. FastAPI is the only backend and the security
  boundary; the Next.js route guards only improve navigation.
- **Access.** Employees reach only their own check-ins (others'
  return 404); HR reaches only aggregates for their own
  organization (another organization's team returns 404); a wrong
  role returns 403.
- **Drafts.** One draft per employee (partial unique index). Every
  answer autosaves the full draft; "Save draft" saves now and is
  the retry after a failed save. Submit locks the draft row, scores
  it on the server and closes it; a repeat submit gets 409.
- **Score.** `mean(answers) × 10`, half-up to one decimal with
  `Decimal`.
- **Reports.** Latest submitted check-in per employee in the
  month (`DISTINCT ON`), drafts ignored, HR users never eligible;
  average withheld by the API below 5 respondents; the response
  carries no ids, names or individual answers.

More detail: [`context/architecture.md`](context/architecture.md);
decisions and assumptions:
[`context/project-overview.md`](context/project-overview.md).
