# Code Standards

## General

- Code, identifiers, comments, docs, commits and UI copy are in
  English (the reviewers read English).
- Keep modules small and single-purpose. Fix root causes; do not
  layer workarounds.
- Build only what the spec asks for. No extra features, no
  speculative options, no "for later" code paths.
- **Extraction rule:** extract only what must change together in
  several places. Ask "if I change this, how many places must
  change with it?" One or none → keep it inline. Saving lines is
  not a reason; five direct lines beat one indirection.
- **Comment rule:**
  1. At most 2 lines. Needing 3 means you are arguing; cut to the
     fact.
  2. A comment exists only if deleting it would let someone make a
     wrong change.
  3. Never describe what the code does, and never defend the
     alternative you did not pick.
  4. Write it in the file where the behaviour lives.
  Worth a comment: external-system behaviour, a library bug or
  limitation, a real data format, a privacy or security reason.
- No dead code, commented-out code, `TODO` without an entry in
  `progress-tracker.md`, or `print`/`console.log` debugging.
- Never weaken a check (lint rule, type, test, constraint) to make
  something pass. Fix the code.

## Python (api/)

### Tooling (in `pyproject.toml`)

```toml
[tool.ruff]
line-length = 88

[tool.ruff.lint]
select = ["E", "F", "W", "I", "UP", "B", "ASYNC", "S", "RUF"]

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101"]

[tool.pyright]
typeCheckingMode = "strict"
pythonVersion = "3.14"

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = ["--strict-markers", "--strict-config"]
filterwarnings = ["error"]
```

`ruff check`, `ruff format --check`, `pyright` and `pytest` must
all pass with zero findings.

### Rules

- Full type hints everywhere; pyright strict with no `Any` leaking
  into application code. A `# pyright: ignore[rule]` needs the
  specific rule and a one-line reason.
- Modern syntax: `X | None`, `list[str]`, `Annotated[...]` for
  FastAPI dependencies and Pydantic constraints.
- App factory `create_app(settings)` in `main.py`; tests build the
  app with test settings. No module-level app state, no globals
  for the engine or settings outside the factory.
- Settings only through `config.py` (`pydantic-settings`,
  `SecretStr` for secrets, `hide_input_in_errors=True`). No
  `os.environ` elsewhere.
- Money-like and score values use `Decimal`, never `float`, for
  every calculation. In response schemas they use the shared type
  `Score = Annotated[Decimal, PlainSerializer(float,
  return_type=float)]`, so JSON carries a number (`76.7`), not the
  string Pydantic 2 emits for `Decimal` by default, and the
  generated TypeScript type is `number`.
- Use `datetime.now(UTC)`; never naive datetimes.

### FastAPI

- `router.py`: HTTP only — declare the route, its dependencies
  and its response model; call the service; return a schema.
- `service.py`: business logic; receives a `Session` and plain
  values; never imports FastAPI or reads `Request`.
- Every route declares an explicit return type (the response
  model). Never return ORM objects or dicts.
- Request schemas: `ConfigDict(alias_generator=to_camel,
  extra="forbid")`. Response schemas: `alias_generator=to_camel`,
  `validate_by_name=True`. Field constraints in the type
  (`Annotated[int, Field(ge=0, le=10)]`).
- Auth through dependencies only: `current_user`,
  `require_employee`, `require_hr`. Every non-public route has
  one; routers set it at router level where all routes share it.
- Identity comes from the dependency. A route never takes
  `user_id`, `organization_id` or `role` as a parameter.
- Errors: raise a subclass of `AppError` (status, code, message)
  from `errors.py`. Never raise `HTTPException` in services. Error
  messages never echo user input.
- Route handlers are `def` (sync), because the database layer is
  sync; FastAPI runs them in its threadpool.

### Database

- SQLAlchemy 2.0 style: `select()`, `session.execute()`,
  `session.scalars()`. No legacy `session.query()`.
- Models use `Mapped[...]` and `mapped_column(...)`.
- One session per request via a dependency; the dependency commits
  on success and rolls back on error. Services do not commit.
- Every schema change is an Alembic migration, reviewed by hand
  (autogenerate is a draft, not the result). Constraints and
  indexes from `architecture.md` live in migrations.
- Raw SQL only where SQLAlchemy cannot express it clearly; always
  with bound parameters, never string formatting.
- Every query that reads check-ins or users filters by the
  caller's id or organization in the `WHERE` clause, not
  afterwards in Python.

### Logging

- Standard `logging`, one line per request (method, path, status,
  duration). Never log bodies, answers, scores, emails, passwords,
  tokens or cookies.

## TypeScript / Next.js (web/)

### Tooling

- Scaffold with `create-next-app` (TypeScript, App Router,
  Tailwind, ESLint, no `src/` directory, alias `@/*`), then
  `shadcn init` with style `base-nova`.
- `next.config.ts`: `output: "standalone"`, the single `/api`
  rewrite (see `architecture.md`), nothing else unless needed.
- `tsconfig`: keep what `create-next-app` generates, plus
  `noUncheckedIndexedAccess: true` and `noImplicitOverride: true`;
  path alias `@/* → ./*`.
- ESLint flat config: `eslint-config-next/core-web-vitals` +
  `eslint-config-next/typescript` (includes React Hooks and
  jsx-a11y rules); run with `--max-warnings 0`.
- Prettier:

  ```json
  {
    "endOfLine": "lf",
    "semi": false,
    "singleQuote": false,
    "tabWidth": 2,
    "trailingComma": "es5",
    "printWidth": 80,
    "plugins": ["prettier-plugin-tailwindcss"],
    "tailwindStylesheet": "app/globals.css",
    "tailwindFunctions": ["cn", "cva"]
  }
  ```

- Scripts: `dev` (`next dev`), `build` (`next build`), `start`,
  `typecheck` (`next typegen && tsc --noEmit`), `lint`, `format`,
  `format:check`, `gen:api`, `test:e2e`.
- Git hooks (husky): `pre-commit` runs lint-staged (eslint --fix +
  prettier on staged web files, `ruff check --fix` + `ruff format`
  on staged api files); `commit-msg` runs commitlint
  (`@commitlint/config-conventional`); `pre-push` runs the web
  typecheck and pyright.

### Next.js rules

- Read the relevant guide in `node_modules/next/dist/docs/` before
  writing Next.js code; follow its deprecation notices.
- `app/` holds routes only. A `page.tsx` or `layout.tsx` is a thin
  file that renders one component from `features/`; logic, data
  hooks and markup live in `features/`.
- `"use client"` sits at the top of the feature component that
  needs it (data hooks, state, events), not on pages by default.
  The root `app/layout.tsx` stays a Server Component.
- Data loads in the browser through TanStack Query and the
  generated API client. Not allowed: Route Handlers
  (`app/api/**`), Server Actions, `fetch` to the API from a Server
  Component, `middleware`/`proxy` files, `next/headers` cookies.
- Navigation with `next/link` and `useRouter`/`redirect` from
  `next/navigation`. Search params read with `useSearchParams`
  inside a `<Suspense>` boundary.
- Fonts with `next/font/google` (DM Sans, Outfit), exposed as the
  CSS variables `--font-sans` and `--font-display`.
- `loading.tsx` and `error.tsx` are not used for data states:
  those states are rendered by the feature components from the
  query status (see `ui-context.md`).

### Rules

- No `any`, no non-null `!` assertions, no `as` casts except on
  data already validated by zod or typed by the generated schema.
- API types come only from `lib/api/schema.d.ts` (generated). Do
  not hand-write request or response types.
- `lib/api/types.ts` gives short names to generated types and
  contains only aliases, never fields:
  `export type DraftAnswers = components["schemas"]["DraftAnswers"]`.
  Code imports API types from `@/lib/api/types`.
- Types that exist only in the UI live next to their use: form
  types come from their zod schema (`z.infer`), props in the
  component file.
- Function components only; named exports (except the default
  exports Next.js requires in `app/`); one component per file;
  file names in kebab-case (`answer-scale.tsx`).
- Server data lives in TanStack Query, never copied into
  `useState`. Local UI state stays in the component that owns it.
- No `useEffect` for data fetching or for deriving state.
- Every query and mutation handles `isPending`, `isError` and
  empty results in the UI (see Feedback States in
  `ui-context.md`).
- Submit buttons are disabled while their mutation `isPending`.
- Forms use react-hook-form + zod; labels are real `<label>`s or
  `<legend>`s tied to inputs; errors use `aria-describedby` and
  `aria-invalid`.
- Role checks in the UI are for navigation only. Never assume the
  UI hides data the API should not return.
- Before using a library whose major version is newer than your
  knowledge (Next.js 16, TanStack Query 5, shadcn 4, Base UI,
  zod 4), read its installed docs or changelog first. Do not
  guess APIs.

## Styling

- Follow `ui-context.md`. Use tokens only: no hex values, no
  Tailwind palette colors (`bg-red-500`, `text-gray-600`), no
  arbitrary values (`text-[13px]`, `bg-[#...]`).
- A `components/ui` component is used without styling classes at
  the call site. Anything repeated becomes a variant of that
  component. At the call site, only layout in the parent
  (`flex-1`, `col-span-*`, `ml-auto`, `w-full`).
- Mobile-first: base classes for 375px, `sm:`/`md:`/`lg:` add
  desktop layout.
- Respect `prefers-reduced-motion` (`motion-safe:` for any
  transition beyond color).
- Checkable rules (run from `web/`, each must print nothing):

  ```bash
  SCREENS=$(grep -rlE "" app components features --include=*.tsx | grep -v "components/ui/")
  grep -nE "#[0-9a-fA-F]{3,6}\b" $SCREENS                       # hex colour
  grep -nE "(bg|text|border|ring)-(red|green|blue|gray|slate|zinc|neutral|white|black)-?" $SCREENS
  grep -nE "(text|bg|rounded|shadow|p|m|w|h)-\[" $SCREENS        # arbitrary values
  grep -nE "gradient|backdrop-blur|\bblur-|shadow-(md|lg|xl|2xl)" $SCREENS
  grep -nE "console\.log" $SCREENS
  ```

## Tests

- Test names describe behaviour: `test_hr_cannot_read_other_org_team`.
- Each access-control rule has a test that tries to break it
  (other user's check-in id, other org's team id, wrong role,
  no cookie, tampered cookie).
- Assert exact response bodies for HR endpoints (the full key
  set), so an added field fails the test.
- Tests are independent and order-free; no shared mutable state.
- No sleeping in tests. Playwright uses locators by role and label
  (`getByRole`, `getByLabel`), never CSS selectors or test-only
  XPaths, and web-first assertions (`await expect(...)`).

## Git

- Default branch: `master`. Its first commit holds only the
  `README` stub, `CLAUDE.md`, `context/` and repo config
  (`.gitignore`, `.editorconfig`, `.gitattributes`). All code
  arrives through pull requests.
- Conventional Commits, lowercase subject, no trailing period,
  header ≤ 72 chars, optional kebab-case scope:
  `feat(checkins): submit draft with server-side score`.
  Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`,
  `test`, `build`, `ci`, `chore`, `revert`.
- One commit per subject, each leaving the tree buildable. Tests
  go in the same commit as the code they cover.
- Never commit `.env`, real credentials, `node_modules`, `.venv`,
  build output or Playwright reports.

## Pull Requests

Small PRs, one per unit in the PR plan (`ai-workflow-rules.md`),
reviewed and merged one at a time.

- **Sequential, not stacked:** every PR branches from the current
  `master` and targets `master`. The author reviews it, merges it
  once `ci` is green, and only then the next branch is created
  from the updated `master`.
- **One side per PR:** a PR changes the backend (`api/`) or the
  frontend (`web/`) or root repo files — never more than one. A
  feature that needs both is two PRs: backend first, then
  frontend.
- **Branch names:** `<type>/<nn>-<topic>`, e.g.
  `feat/04-checkins-api`.
- **Size:** aim for under ~400 changed lines excluding generated
  files and lockfiles. Larger means split it.
- **Self-contained:** each PR builds, passes `ci`, and includes
  the tests for what it adds. No PR leaves a broken or
  half-wired feature for the next one.
- **Title:** Conventional Commits, same rules as commits
  (`feat(checkins): draft and submit api`).
- **Description** (`.github/pull_request_template.md`):

  ```markdown
  ## What changes
  <!-- 1–3 lines: what and why. -->

  ## How to test
  <!-- Commands and manual steps; what you should see. -->

  ## Notes
  <!-- Decisions, trade-offs or follow-ups specific to this PR, or "None". -->
  ```

- **Entry PR:** the last PR (delivery) carries the full
  description the brief requires — what works and what is
  unfinished; decisions, assumptions and trade-offs; validation
  performed; known limitations, including privacy; time spent;
  AI tools used, for which parts and how their output was checked
  — and an ordered list linking every earlier (merged) PR. It stays
  open, unmerged, and is the link sent to the reviewers.
- **Self-review before opening:** read the whole diff on GitHub,
  run the verification commands, remove debug code and
  unrelated changes.
- **Merging:** only with `ci` green and the branch up to date with
  `master` (enforced by the `master` rule in `architecture.md`).
  Merge method: rebase merge, so each PR keeps its commits (one per subject).
- A fix found after a PR is merged goes in a new small PR (or in
  the next one when it belongs to it), never in a force-push to
  `master`.

## File Organization

- `api/src/wellbeing/<domain>/` — `router.py`, `service.py`,
  `schemas.py`, plus pure logic modules (`scoring.py`,
  `aggregation.py`).
- `api/src/wellbeing/` root — `main.py`, `config.py`, `db.py`,
  `errors.py`, `models.py`, `seed.py`.
- `api/migrations/` — Alembic revisions.
- `api/tests/` — `unit/` (pure functions), `api/` (HTTP +
  database), `conftest.py` and `factories.py`.
- `web/app/` — routes only: thin `page.tsx` / `layout.tsx`,
  `providers.tsx`, `globals.css`.
- `web/features/<domain>/` — feature components and the
  query/mutation hooks for that domain.
- `web/components/ui/` — shadcn-generated components (edited
  only for brand variants).
- `web/components/` — app-wide components (shell, brand,
  feedback states).
- `web/lib/api/` — client, generated schema, error mapping.
- `web/e2e/` — Playwright specs.
