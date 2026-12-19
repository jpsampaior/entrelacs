# Employee & HR Wellbeing Portal: delivery

This is the delivery summary for the exercise; the pull request that adds this file stays open for review and carries the same text. The work was built in small, CI-green PRs (#1–#16 and #18, all rebase-merged into `master`), listed below. PR #17 shows the whole implementation as one diff against the specification-only first commit (`review/base`).

## Run it

```bash
docker compose up --build --wait
```

Open http://localhost:3000. Password for every demo account: `demo-local-only` (local-only demo value, also in `.env.example`; no credential for a real service is in the repository).

- HR: `hr@acme.test`, `hr@globex.test`
- Employees: `ada.almeida@acme.test` (has history), `nico.novak@acme.test` (Support, open drafts), `edda.eklund@globex.test` (no check-ins)

The README has the full list of accounts and seeded scenarios, test commands, structure and how it works.

## What works

**Employee**
- Sign in, then three questions from 0 to 10 on a segmented radio scale (mouse, touch, arrow keys). The options below the chosen answer fill in, and a progress bar counts the answered questions.
- Every answer autosaves the draft. "Save draft" is also shown and is the retry after a failed save. Reload or sign in again and the draft comes back.
- Submit is enabled only when all three are answered. The server validates, scores (`mean × 10`, half-up, 1 decimal) and closes the draft. The result page shows the score in a ring and each answer on a 0–10 bar, read-only.
- History of own submitted check-ins, and a new check-in after submitting.

**HR**
- Overview for December 2026 by organization, plus a team filter kept in the URL (`/reports?team=<id>`).
- Three numbers per scope: average score, respondents (of eligible) and participation (%).
- "Insufficient responses (fewer than 5)" replaces the average under 5 respondents. The API withholds it, not the UI.
- "No eligible employees" shows for a team with no employees.

**Both**
- Entrelacs look: the official logo and favicon, navy app bar with navigation, pink primary actions, cream cards, Roman numerals on the questions, a split sign-in screen.
- Responsive from 375px to desktop, with loading, empty, validation, request-failure and success states.

**Unfinished:** nothing in scope is left open. The privacy mitigations and branch protection under Known limitations were not done.

## PRs

| GitHub | Side | What |
| --- | --- | --- |
| #1 | repo | CI (change detection, `ci` aggregate), husky, commitlint, `db` service, `.env.example` |
| #2 | api | FastAPI scaffold: settings, `{code, message}` errors, `/health`, Dockerfile |
| #3, #4 | repo | fixes: pin `setup-uv`; web lint-staged runs from `web/` |
| #5 | web | Next.js 16 scaffold, brand tokens, generated API types, `/api` rewrite, Dockerfile |
| #6 | api | data model, hand-written migration, constraint tests, scoring, seed |
| #7 | repo | `DEMO_PASSWORD` for the seed |
| #8 | api | session auth (login, logout, me) and role guards |
| #9 | api | fix: pytest runs inside the API image |
| #10 | web | login page, route guards, app shell |
| #11 | api | check-in draft, submit, history, detail |
| #12 | web | check-in form with autosave, result, history |
| #13 | api | report aggregation and suppression, HR routes |
| #14 | web | HR dashboard with team filter |
| #15 | web | Playwright employee journey and the `e2e` CI job |
| #16 | repo | README, progress tracker, merge method in the spec |
| #17 | review | the whole implementation as one diff (`review/submission` into `review/base`) |
| #18 | web | brand redesign of every screen, after the timebox |

Backend, frontend and repo changes never share a PR; #18 also updates the `context/` docs that describe the UI. GitHub numbers differ from the plan numbers in `context/ai-workflow-rules.md` because small fix PRs were inserted.

## Decisions and assumptions

1. **Reporting month** is December 2026 (`REPORTING_MONTH=2026-12`), in UTC, from `[2026-12-01, 2027-01-01)`. A check-in near midnight on a month boundary may count in the neighbouring month for a user outside UTC.
2. **Latest check-in counts.** Repeat submissions in a month are allowed, and only each employee's latest counts. Drafts never count. HR users are never eligible.
3. **Average** is the mean of stored scores (each already 1 decimal), rounded half-up with `Decimal`. Participation also has 1 decimal.
4. **Threshold 5 applies to respondents**, for both the organization and each team.
5. **404 hides other users' resources.** Another employee's check-in, or another organization's team, returns 404. A wrong role returns 403.
6. **Session** is an HttpOnly, SameSite=Lax cookie on one origin (the Next.js rewrite forwards `/api`). There is no token in JS. The identity is reloaded from the DB on every request.
7. **One draft per employee**, enforced by a partial unique index. Saves are one `INSERT … ON CONFLICT`. Submit uses `SELECT … FOR UPDATE`, so a repeat or concurrent submit gets 409.
8. **Next.js is frontend only.** Data loads in the browser with TanStack Query, so FastAPI is the single backend and security boundary. The route guards only improve navigation.
9. **Pure rule modules.** `scoring.py` and `aggregation.py` are unit-tested without a database. The SQL returns only the eligible count and the list of scores.
10. **Merge method.** PRs were rebase-merged, not squashed, to keep one commit per subject. The spec was updated to match.
11. **Primary buttons are pink**, as on entrelacs.ai, in a darker shade (`#D81B4C`): white on the site's `#E62154` is 4.46:1, below WCAG AA. Errors always pair red with an icon, text and a tinted background, so they stay distinct from the brand pink.

## Validation

- **Backend:** 86 pytest tests covering scoring, aggregation and rounding, draft and submit lifecycle, cross-user, cross-role and cross-organization access, the latest-check-in rule, month boundaries, suppression, the exact HR response key set, DB constraints, migrations and the seeded numbers. Ruff and pyright strict are clean.
- **Frontend:** typecheck, ESLint, Prettier, the style grep checks in `context/code-standards.md` and build. The generated API types are checked against the API in CI.
- **E2E:** Playwright covers sign in → autosave → reload → resume → keyboard → submit → result 76.7 → history, at desktop and 375px. It passed unchanged after the redesign.
- **CI:** every check above runs per changed side, and `e2e` runs the Compose stack.
- **Clean clone, following only the README:** `docker compose up --build --wait` brought up db, api and web healthy. Then `docker compose run --rm api uv run pytest` passed 86 tests, `npm run test:e2e` passed, and the HR numbers were checked through the API.
- **Manual:** every screen in the browser at 375px and desktop, as employee and HR, including the withheld, zero-response and zero-eligible cases and sign-out, before and after the redesign.

## Known limitations

**Privacy**
- **Differencing:** the organization average minus visible team averages can reveal a withheld team's average.
- **Exactly 5 respondents:** someone who knows 4 colleagues' scores can derive the fifth.
- **Counts are always shown,** so in small teams HR can infer who did not respond.
- **Repeat submissions:** a change in the average between visits can reveal one person's new score.
- No mitigation is implemented: no complementary suppression, minimum team size, noise or query auditing.

**Other**
- The month is fixed by configuration; there are no trends or charts (out of scope).
- There are no user, team or organization management screens (out of scope).
- Branch protection on `master` (required `ci`, no force push) is not configured.
- The seed resets all data on every `api` container start.
- GitGuardian flags `wellbeing-local-only`, the local-only Postgres default that an early commit wrote in `docker-compose.yml` (since moved to `.env.example`). It is a demo value, not a real secret; history was not rewritten.

## Time

Work started at 15:15 UTC. The last feature PR (#15) merged at 16:51 UTC and the README PR (#16) at 17:08 UTC; times come from GitHub. Wall-clock time includes installing WSL, reinstalling Docker Desktop and a reboot. The brand redesign (#18) was done afterwards, at the author's request, outside the 4-hour timebox. The full log is in `context/progress-tracker.md`.

## AI usage

**Claude Code (Opus 5.5)** drafted the specification in `context/` from the brief and the author's previous projects. It then implemented every PR under the author's direction: scope, PR split, one commit per subject, merge after green CI, and stopping to review.

For the redesign (#18) it read the brand's colours, fonts and logo from entrelacs.ai, built static HTML mockups that the author approved, and only then changed `web/`. The Hallmark design skill's rules and its `sloplint` linter were used to check the mockups for generic, generated-looking patterns.

**How the output was checked:**
- The automated checks above, run locally, in the API image and in CI.
- A manual pass in the browser at both widths.
- The author testing the auth flow before the check-in work continued, and approving the redesign mockups before any code changed.

**Bugs these checks found and fixed:**
- Sign-out did not redirect.
- `select().distinct(col)` is deprecated in SQLAlchemy 2.1.
- pytest could not write inside the non-root API image.
- `setup-uv` has no floating major tag.
- Redesign: the logo was missing from the Docker image (`public/` was not copied), the hover style hid the chosen answer, and the answer scale was clipped at 375px.

The running log is under "AI Usage Log" in `context/progress-tracker.md`.
