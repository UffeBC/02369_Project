# Marias Bageri project roadmap

Here we use this roadmap to track both our 21 planned tasks and what is actually delivered in the repository. We keep the task numbers aligned with our status report and backlog, while the status notes explain the current code, tests, validation and documentation state.

## How to update this roadmap

- We tick a code task when the implementation has been reviewed, merged into `main`, and verified with the relevant checks.
- We tick a requirements or process task when the agreed evidence is recorded in the report and accepted by the group.
- **Implemented** means the repository contains the feature; **Pending validation** means stakeholder or acceptance evidence is still missing; **Documentation pending** means the work may exist but is not yet documented well enough for the report.
- Every progress note includes a date, a **Who did what** line, evidence, and the next action when work remains.

## Sprint 1 — Requirements and foundation

- [ ] **1. Stakeholder requirements** (Talha) — Interview Marias Bageri and document its current workflow and needs. **Status:** Documentation pending — add the stakeholder workflow and interview evidence to the report.
- [ ] **2. User stories and acceptance criteria** (All) — Agree on the user stories and define observable completion criteria for each feature.
- [ ] **3. Scrum planning** (Uffe) — Create the product backlog, prioritize it, and organize the work into sprints. **Status:** Documentation pending — include the backlog, sprint organization and adaptations.
- [ ] **4. Software architecture** (Uffe) — Document how the React frontend, FastAPI backend, and SQLite database fit together.
- [x] **5. GitHub setup** (Uffe) — Set up the shared repository and its frontend, backend, and database structure.
- [ ] **6. Integration and deployment setup** (All) — Document and verify how the components run together, how integration is checked, and how the application is deployed or started. **Status:** Verification/documentation pending.
- [ ] **7. Database design** (Morten + Talha) — Agree on the data model needed for products, production, sell-outs, and leftovers.
- [ ] **8. Database implementation** (Morten) — Implement and verify persistence for the agreed data model, including a safe approach when the schema changes.
- [ ] **9. Product catalogue** (Morten) — Add, edit, remove, and retrieve products with appropriate validation.

## Sprint 2 — Daily bakery records

- [x] **10. Production input interface** (Talha + Azad) — Let employees record the quantity produced for each product on a given day. **Status:** Complete — the form is merged into `main`, including editing an existing daily quantity.
- [x] **11. Production backend** (Talha + Azad) — Save and retrieve production records through the API; support the agreed MVP rule of one daily total per product. **Status:** Complete — the production API and daily upsert behavior are merged into `main`.
- [x] **12. Production testing** (Talha + Azad) — Verify production recording, input validation, and error handling. **Status:** Complete — the production API tests are merged into `main`.
- [x] **13. Sell-out interface** (Talha) — Let employees mark a product as sold out. **Status:** Complete — the interface is merged into `main`.
- [x] **14. Sell-out backend** (Azad + Talha) — Store sell-out events with an automatically recorded timestamp. **Status:** Complete — the sell-out API is merged into `main`.
- [x] **15. Sell-out testing** (Azad + Talha) — Verify sell-out recording, timestamps, and handling of incorrect or duplicate entries. **Status:** Complete — the isolated API tests are merged into `main`.
- [x] **16. Leftover input interface** (Mahmoud) — Provide a closing-time form for recording remaining product quantities. **Status:** Complete — the interface is merged into `main`.
- [x] **17. Leftover backend** (Mahmoud) — Store and retrieve leftover quantities. **Status:** Complete — the leftover API and daily upsert behavior are merged into `main`.
- [x] **18. Leftover testing** (Mahmoud) — Verify leftover recording, validation, and database integration. **Status:** Complete — the leftover API tests are merged into `main`.

## Sprint 3 — Insights and validation

- [x] **19. Statistics backend** (Azad) — Calculate product statistics comparing production, sell-outs, and leftovers by product and weekday. **Status:** Implemented and merged — `/api/statistics/weekdays` is available in `main`; the backend statistics test suite passes.
- [x] **20. Dashboard frontend** (Islam) — Show waste and sell-out patterns using clear graphs and tables. **Status:** Implemented and merged — the dashboard and weekday comparison are in `main`; frontend tests, lint and build pass.
- [ ] **21. Dashboard testing and validation** (Islam) — Check calculations against sample data and validate the dashboard with the bakery. **Status:** Pending validation — sample checks pass, but bakery feedback still needs to be recorded.

## Current repository snapshot — 2026-12-03

- **Main:** `origin/main` is at `9d1ee18`; there are no open pull requests.
- **Merged delivery:** PR #18 (dashboard), PR #19 (leftover recording), PR #20 (roadmap update), and PR #21 (weekday statistics) are merged.
- **Verification:** The current `main` passes 20 backend tests and 7 frontend tests. Frontend lint and production build also pass.
- **Report readiness:** Tasks 1–4, 6–9 still need their requirements, architecture, database and integration evidence collected in the report. Task 21 still needs real stakeholder validation.
- **Documentation follow-up:** `README.md` still contains starter-version wording and should be updated to match the delivered workflows.

## Decisions and follow-ups

- **Our production MVP:** We record one total quantity per product per day. We can revisit batch-level recording if the bakery workflow requires it.
- **Database schema changes:** Before we merge schema changes that affect existing local databases, we agree on and verify a migration or database reset procedure.

## Progress notes

We add dated notes here when we change scope, ownership, or completion status.
Every dated note includes a **Who did what** line so our individual contributions stay clear.

### 2026-12-03 — Repository delivery status refreshed

- **Status:** Updated
- **Tasks:** 1–21
- **Who did what:** Talha audited the latest `origin/main`, synchronized the local `main`, checked the merged pull requests, ran the current test/build checks, and updated this roadmap to describe repository delivery separately from report evidence.
- **What changed:** Tasks 19 and 20 now record their merged implementation status. Task 21 remains open because bakery validation is still missing. The leads now follow the group task table, and documentation/validation gaps are explicitly recorded for tasks 1–4 and 6–9.
- **Verification:** `origin/main` is `9d1ee18`; no pull requests are open; backend tests pass with 20 tests; frontend tests pass with 7 tests; frontend lint and production build pass.
- **Evidence:** [PR #18](https://github.com/UffeBC/02369_Project/pull/18), [PR #19](https://github.com/UffeBC/02369_Project/pull/19), [PR #20](https://github.com/UffeBC/02369_Project/pull/20), and [PR #21](https://github.com/UffeBC/02369_Project/pull/21).
- **Next action:** Add the remaining stakeholder, architecture, database and integration evidence to the report, record bakery feedback for task 21, and update the README wording.

### 2026-11-19 — Daily production editing merged

- **Status:** Completed
- **Tasks:** 10 and 11
- **Who did what:** Talha implemented and tested PR #9. Azad performed the peer review, after which the team merged it into `main`.
- **What we completed:** PR #9 was reviewed and merged into `main`. Employees can now edit an already recorded production quantity for a product and date. The backend keeps the MVP rule of one total per product per day by updating the existing record.
- **Verification:** The frontend build and lint pass. The backend starts correctly, and `GET /api/products` and `GET /api/production` both return HTTP 200.
- **Evidence:** [PR #9](https://github.com/UffeBC/02369_Project/pull/9), merged commit `a5c0084`.

### 2026-11-19 — Leftover-recording integration follow-up (historical)

- **Status:** Superseded — the conflict was resolved and the work was later merged.
- **Who did what:** Mahmoud implemented the leftover-recording branch. Talha checked it against the latest `main` and documented the merge conflict.
- **What we found:** Mahmoud's leftover-recording branch contains the leftover interface, backend routes, and tests, but it conflicts with the latest `frontend/src/App.tsx` after PR #9 was merged.
- **Resolution:** PR #19 merged the leftover implementation, and PR #20 marked tasks 16–18 complete in the roadmap.

### 2026-11-19 — Sell-out backend started — Talha

- **Status:** In progress
- **Tasks:** 14 and 15
- **Who did what:** Talha implemented the sell-out model, routes, tests, and documentation. The rest of the team still needs to review the design.
- **What we started:** Added the sell-out record model and `GET`/`POST /api/sellouts` endpoints. The backend records the timestamp automatically and rejects a duplicate sell-out for the same product on the same day.
- **Verification:** `PYTHONPATH=. .venv/bin/pytest -q tests/test_sellouts.py` passed with 3 tests after installing `backend/requirements-dev.txt`. At that stage, review and merge were still pending; the completion note below records the final state.

### 2026-11-19 — Sell-out backend merged — Talha

- **Status:** Completed
- **Tasks:** 14 and 15
- **Who did what:** Talha implemented the sell-out model, routes, duplicate handling, tests, and dependency setup. The team resolved the roadmap conflict and merged the feature into `main`.
- **What we completed:** Employees can record a product sell-out with an automatic timestamp. The API rejects unknown products and duplicate same-day entries.
- **Verification:** Three sell-out API tests pass, the frontend build and lint pass, and PR #11 was merged as commit `ade8bdb`.
- **Evidence:** [PR #11](https://github.com/UffeBC/02369_Project/pull/11).

### 2026-11-19 — Sell-out interface started — Talha

- **Status:** In progress
- **Tasks:** 13
- **Who did what:** Talha implemented the React sell-out list, loading state, duplicate-safe button behavior, and user feedback.
- **What we started:** Employees can load today's sell-out records and mark an available product as sold out. The interface shows completed sell-outs and disables marking for past or future dates.
- **Verification:** The frontend TypeScript build and lint pass. Review and merge are still pending.

### 2026-11-19 — Sell-out interface completed — Talha

- **Status:** Completed
- **Tasks:** 13
- **Who did what:** Talha implemented and pushed the React sell-out interface, then incorporated it into `main` through the reviewed pull request.
- **What we completed:** Employees can load saved sell-out records, mark an available product as sold out for today, and receive loading, success, duplicate, and error feedback. Past and future dates cannot be used for new sell-out entries.
- **Verification:** The frontend TypeScript build and lint pass, and PR #13 was merged as commit `a31c428`.
- **Evidence:** [PR #13](https://github.com/UffeBC/02369_Project/pull/13).

### 2026-11-19 — Production tests completed — Azad

- **Status:** Completed
- **Tasks:** 12
- **Who did what:** Azad wrote the shared backend test fixtures and the production API tests. PR #15 was merged into `main`.
- **What we completed:** Added an isolated in-memory test setup and 10 production tests covering create, update/upsert, validation, unknown product, zero quantity, separate products and dates, and the list endpoint.
- **Verification:** `cd backend && .venv/bin/pytest -q` passes with 13 tests (10 new production tests and the 3 existing sell-out tests). PR #15 was merged as commit `d2ac54b`.
- **Evidence:** [PR #15](https://github.com/UffeBC/02369_Project/pull/15).

### 2026-11-26 — Weekday dashboard and sample-data checks — Islam

- **Status:** Task 20 is implemented and merged. The sample checks for task 21 pass. Bakery feedback is pending.
- **Tasks:** 20 and 21
- **Who did what:** Islam is responsible for the weekday comparison and its calculation tests. The view uses the group's existing daily log and chart calculations.
- **What changed:** On the overview, we can pick one product or the whole bakery and compare weekdays. Each row shows how many units were left, what share of the bake that represents, and how often staff marked a sell-out. A blank sales entry leaves that bake out of the unsold figures.
- **Verification:** In Demo, select **Croissant m. smør**. The Monday row matches the sample records: 29 unsold out of 206 baked (14.1%) and 6 recorded sell-outs. All 7 dashboard tests pass, including 4 new weekday checks. The frontend lint, build and demo build pass.
- **Evidence:** [Dashboard tests](frontend/tests/dashboard.test.ts). Run `npm test` from `frontend` with Node 24.
- **Next action:** Ask someone at the bakery to pick a product and find the weekday it sold out most often. Check what they would call unsold items that get used the next day. Record their feedback here before closing task 21.
