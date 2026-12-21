# Gym API automation coverage audit

## Source of truth

The supplied `GA_74_GYM_API_TS_TC.xlsx` workbook contains 77 test scenarios and 217 individual test-case worksheets. Every individual worksheet ID was matched to exactly one scenario reference after expanding ranges such as `TC_WorkoutPlan_02 to TC_WorkoutPlan_08` (217/217 mapped; no orphan worksheets or unresolved IDs).

The supplied OpenAPI 3.0.3 specification describes 47 paths and 61 HTTP operations, uses `http://localhost:5000` as its server URL, and declares JWT bearer authentication with admin, trainer, and client role flows represented in the test plan.

## Existing repository audit (before this branch's changes)

Existing automated modules cover health, login/profile, admin trainer/client/dashboard/exercise, and subscription workflows. The source workbook additionally specifies coverage for change-password and profile updates; role authorization; trainer/client dashboards and read-only exercise access; workout plans and assignments; client progress; diet plans; meal review; role-specific notifications; workout and meal logging; measurements; and achievements. Those areas must be implemented and traced to their source test-case IDs before claiming full coverage. A specific contract mismatch was found: the current `services/subscription_services.py` and `tests/test_subscription.py` target `/api/admin/subscriptions`, while the supplied OpenAPI specification defines `/api/subscriptions` and `/api/subscriptions/{subscriptionId}`. This existing test module must be reconciled with the specification and detailed workbook cases before it can be considered valid coverage.

## Work completed on this branch\n\n- Corrected `services/subscription_services.py` to use the OpenAPI-defined `/api/subscriptions` route (instead of the unsupported `/api/admin/subscriptions` route).\n- Reworked `tests/test_subscription.py` around the workbook contract: `client_id`, `trainer_id`, `start_date`, and `end_date`; validation, authorization, client upgrade/trainer assignment, update/expiry, and deletion checks are represented for `TC_Subscription_01` through `TC_Subscription_23`. Some related IDs share a workflow test where the workbook explicitly tests a state transition across requests.\n- Added `.env.example`; local subscription tests require `TEST_CLIENT_ID` and `TEST_TRAINER_ID` for disposable QA records.\n\nThese tests have been committed but have **not yet been executed against the user's local server**. A passing code review is not a passing test run.\n\n## Execution prerequisites

1. Start the Gym API backend locally and verify `http://localhost:5000/api/health`.
2. Install dependencies: `python -m pip install -r requirements-dev.txt`.
3. Install Playwright's browser-independent HTTP runtime: `playwright install` is not normally required for `APIRequestContext`, but installing Playwright itself is required.
4. Copy `.env.example` to `.env` locally (never commit it), then set `BASE_URL=http://localhost:5000`, valid QA admin `TEST_EMAIL` and `TEST_PASSWORD`, and existing disposable QA `TEST_CLIENT_ID` and `TEST_TRAINER_ID` values.
5. Run `pytest` from the repository root. Existing tests create users/plans and therefore should run against a disposable QA database, not production.

## Security and repository hygiene

The default branch currently contains a `.env` file. Treat any credentials in a committed environment file as exposed: remove the file from version control, rotate any real credentials it contained, and keep local `.env` files ignored. Do not publish tokens, passwords, or database connection strings in test reports.

## Completion criteria

Do not report 100% coverage until every one of the 217 worksheet IDs is represented by an automated test or explicitly classified as blocked/not automatable, with a traceability mapping to the source scenario and test-case ID. Live pass/fail results must be produced by running the suite against the user's running QA server; code review alone is not an execution result.


## Additional workbook automation added

- Subscription test module: subscription workflow cases are implemented against `/api/subscriptions` and the workbook payload shape.
- Workout plans: `tests/test_trainer_plans.py` includes cases `TC_WorkoutPlan_01` through `TC_WorkoutPlan_31` for creation/validation, role access, listing/details, update/replacement, assignment, customization, and deletion.
- Diet plans: the same module includes `TC_DietPlan_01` through `TC_DietPlan_13` for creation/validation, role access, listing, client lookup, and deletion.
- Trainer/client login fixtures are provided in `tests/conftest.py`. Configure the corresponding role credentials and QA client/exercise IDs in the local `.env`; do not commit that file.
- These modules are code additions only. They remain unverified until run against the user's backend; any API response differences must be reconciled with the implementation and workbook before marking a case passed.
