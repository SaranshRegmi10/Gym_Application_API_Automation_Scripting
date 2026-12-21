# Gym API automation coverage audit

## Source of truth

The supplied `GA_74_GYM_API_TS_TC.xlsx` workbook contains 77 test scenarios and 217 individual test-case worksheets. Every individual worksheet ID was matched to exactly one scenario reference after expanding ranges such as `TC_WorkoutPlan_02 to TC_WorkoutPlan_08` (217/217 mapped; no orphan worksheets or unresolved IDs).

The supplied OpenAPI 3.0.3 specification describes 47 paths and 61 HTTP operations, uses `http://localhost:5000` as its server URL, and declares JWT bearer authentication with admin, trainer, and client role flows represented in the test plan.

## Existing repository audit (before this branch's changes)

Existing automated modules cover health, login/profile, admin trainer/client/dashboard/exercise, and subscription workflows. The source workbook additionally specifies coverage for change-password and profile updates; role authorization; trainer/client dashboards and read-only exercise access; workout plans and assignments; client progress; diet plans; meal review; role-specific notifications; workout and meal logging; measurements; and achievements. Those areas must be implemented and traced to their source test-case IDs before claiming full coverage. A specific contract mismatch was found: the current `services/subscription_services.py` and `tests/test_subscription.py` target `/api/admin/subscriptions`, while the supplied OpenAPI specification defines `/api/subscriptions` and `/api/subscriptions/{subscriptionId}`. This existing test module must be reconciled with the specification and detailed workbook cases before it can be considered valid coverage.

## Execution prerequisites

1. Start the Gym API backend locally and verify `http://localhost:5000/api/health`.
2. Install dependencies: `python -m pip install -r requirements-dev.txt`.
3. Install Playwright's browser-independent HTTP runtime: `playwright install` is not normally required for `APIRequestContext`, but installing Playwright itself is required.
4. Create a local `.env` (never commit it) with `BASE_URL=http://localhost:5000`, `TEST_EMAIL`, and `TEST_PASSWORD` for a valid admin account.
5. Run `pytest` from the repository root. Existing tests create users/plans and therefore should run against a disposable QA database, not production.

## Security and repository hygiene

The default branch currently contains a `.env` file. Treat any credentials in a committed environment file as exposed: remove the file from version control, rotate any real credentials it contained, and keep local `.env` files ignored. Do not publish tokens, passwords, or database connection strings in test reports.

## Completion criteria

Do not report 100% coverage until every one of the 217 worksheet IDs is represented by an automated test or explicitly classified as blocked/not automatable, with a traceability mapping to the source scenario and test-case ID. Live pass/fail results must be produced by running the suite against the user's running QA server; code review alone is not an execution result.
