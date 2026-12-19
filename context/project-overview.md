# Employee & HR Wellbeing Portal

Take-home exercise for the Entrelacs Full-Stack Web Developer
role. Fictional assessment with no clinical or diagnostic
meaning; synthetic data only.

## Overview

A small web application where employees complete a three-question
wellbeing check-in and see their own score, and HR users see
aggregated, privacy-preserving results for their organization in
one fixed reporting month. The goal is to show requirements
turned into working, tested, reviewable code within a 4-hour
timebox: a sound end-to-end flow, correct access control and
clear communication matter more than the number of screens.

## Goals

1. An employee can save a partial check-in, resume it after a
   reload or a new sign-in, submit it, and see their answers and
   server-computed score.
2. An HR user sees, for their organization and for each of its
   teams, the average score, respondents and participation for
   the reporting month, with the average withheld below 5
   respondents.
3. No user can read data outside their entitlement, including by
   changing request parameters or calling the API directly.
4. Automated tests prove the access rules, scoring, aggregation,
   suppression and one interface journey.
5. The reviewer can start everything with `docker compose up`
   and follow the README.

## Core User Flows

### Employee

1. Signs in with a seeded account.
2. Starts a check-in (or resumes the existing draft).
3. Answers some questions; each answer is autosaved (or saved with
   "Save draft").
4. Reloads or signs in again; the saved answers are back.
5. Answers the rest and submits.
6. Sees the submitted answers and score; the check-in is now
   read-only. Can view past submitted check-ins and start a new
   one.

### HR

1. Signs in with a seeded HR account.
2. Sees the organization overview for the reporting month
   (December 2026).
3. Picks a team in the filter and sees that team's numbers.
4. Sees "Insufficient responses" instead of the average where a
   group has fewer than 5 respondents, and "No eligible
   employees" where a team has no employees.

## Features

### Authentication and access

- Email + password sign-in for seeded accounts; sign-out.
- Two roles: employee and HR; two fictional organizations.
- Permissions enforced in the API from the authenticated session.

### Check-in

- Questions, each answered 0–10 (higher is more positive):
  1. How connected do you feel to the people around you?
  2. How supported do you feel at work?
  3. How manageable does your workload feel?
- Draft autosaves on every answer, plus a "Save draft" button;
  resume; submit with all three required.
- Score = mean × 10, rounded half-up to one decimal, on the server.
- Submitted check-ins cannot be edited.
- History of own submitted check-ins and a result page.

### HR dashboard

- Fixed reporting month, organization overview, team filter.
- Average score (1 decimal), respondents, participation (%).
- Latest submitted check-in per employee in the month; drafts
  ignored.
- Average withheld by the API under 5 respondents.
- No individual data or identifiers in HR responses.

### Interface and reliability

- Responsive (375px to desktop), accessible labels and keyboard
  use.
- Loading, empty, validation-error and request-failure states.
- Duplicate-submission protection (client and server).
- Entered answers preserved when saving fails.

## Scope

### In Scope

- Everything above, the seed, Docker Compose setup, automated
  tests, README, and a pull request with the required
  description.

### Out of Scope

- Public registration, password recovery, email delivery.
- Month selector or historical trends; charts.
- User, team or organization management screens.
- Dark mode, internationalization.
- Rate limiting, account lockout, audit log, production
  deployment (noted as limitations in the PR).

## Assumptions and Decisions

These resolve ambiguities in the brief. Each goes into the PR
description.

1. **Reporting month** is December 2026 (`REPORTING_MONTH=2026-12`),
   with boundaries in UTC on `submitted_at`: from
   2026-12-01 00:00 UTC (inclusive) to 2027-01-01 00:00 UTC
   (exclusive). An employee in a timezone ahead of or behind UTC
   may see a check-in near midnight on the 1st or 31st count in
   the neighbouring month; accepted for this exercise.
2. **One draft at a time** per employee. After submitting, the
   employee can start a new check-in; repeat submissions in the
   same month are allowed and only the latest counts in reports.
3. **The average uses each respondent's stored score** (already
   rounded to one decimal), then rounds the mean half-up to one
   decimal. Rounding is half-up (not Python's banker's rounding),
   using `Decimal`.
4. **Participation** is shown with one decimal (e.g. 62.5%).
5. **HR users are not eligible respondents** and do not take
   check-ins.
6. **Other users' resources return 404**, not 403, so their
   existence is not revealed. A wrong role returns 403.
7. **Drafts autosave, and a "Save draft" button is also shown.**
   Every answer change saves the draft, so a reload never loses
   answers. The button saves immediately and is the retry after a
   failed save; it makes the brief's "save an incomplete check-in"
   visible. A status next to it says when the draft was last
   saved ("Autosaved at 14:02" / "Saved at 14:02").
8. **Sessions** use an HttpOnly cookie on the same origin (a Next.js
   rewrite forwards `/api` to FastAPI), not a token in `localStorage`, so scripts cannot read it.
9. **Threshold 5 applies to respondents**, per the brief, for both
   the organization view and each team.

## Known Privacy Limitations (for the PR)

- **Differencing:** comparing the organization average with the
  visible team averages can reveal the average of a withheld team
  (e.g. org minus the only other team).
- **Small groups at the threshold:** with exactly 5 respondents,
  a person who knows 4 colleagues' scores can derive the fifth.
- **Participation and counts are always shown**, so in small
  teams HR can infer who did not respond.
- **Repeat submissions:** changes in the average between visits
  can reveal one person's new score.
- Mitigations not implemented: complementary suppression,
  minimum team size for any figure, noise or rounding to bands,
  query auditing.

## Success Criteria

1. `docker compose up` on a clean machine starts db, api and web
   with migrations and seed applied; the README lists the demo
   accounts.
2. The employee flow (save → reload → resume → submit → see
   score) works at 375px and desktop, with keyboard only.
3. The HR dashboard shows correct numbers for every seeded team,
   including withheld, zero-response and zero-eligible cases.
4. Backend tests cover: cross-user, cross-role and cross-org
   access; scoring; latest-check-in rule; suppression; HR
   response key set. All pass.
5. One Playwright test covers the employee journey and passes.
6. The work arrives as small, CI-green PRs (backend and frontend
   never mixed), and the entry PR (#12) describes what works,
   what is unfinished, decisions,
   validation, limitations, time spent and AI usage.
