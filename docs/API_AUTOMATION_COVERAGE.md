# Gym API automation coverage audit

## Source of truth

The supplied `GA_74_GYM_API_TS_TC.xlsx` workbook contains **77 test scenarios** and **217 individual test-case worksheets**. The scenario sheet's displayed total of 231 is not the number of individual worksheets: expanding the scenario ranges yields 217 unique IDs, matching the 217 case sheets. The OpenAPI 3.0.3 specification describes 47 paths and 61 HTTP operations, with JWT bearer authentication and admin, trainer, and client roles.

## Current branch status

The branch contains automation modules for health, login/profile flows, admin trainer/client/dashboard/exercise flows, subscriptions, and trainer workout/diet plans. The latest additions explicitly cover the subscription cases (01-23), workout-plan cases (01-31), and diet-plan cases (01-13), with related IDs grouped into stateful workflow tests where appropriate.

**This is not yet 100% automation of all 217 workbook cases.** A source-code audit found remaining case areas that still need dedicated implementation and/or review, including trainer/client dashboards and exercise access, client progress, meal review, role-specific notifications, client workout/meal logging, measurements, and achievements. Some older admin/profile modules also group multiple IDs into one test and need a case-by-case assertion audit. Do not report full coverage or passing results until every ID has been reviewed and the suite has run against the QA server.

## Important known QA finding: client creation

`tests/test_admin_client.py` includes a positive client-creation test expecting HTTP 200/201. If the API returns HTTP 500 with `FOREIGN KEY constraint failed`, that is a test failure and should be investigated as an application/database defect, provided the request uses valid required fields and foreign-key IDs. Do not weaken the assertion to accept 500. The current test deliberately expects successful creation, so it should expose this bug.

## Environment setup

1. Start the Gym API backend and confirm `http://localhost:5000/api/health` responds.
2. From the repository root, install dependencies:
   ```powershell
   py -m pip install -r requirements-dev.txt
   ```
3. Copy `.env.example` to `.env` and replace the placeholders with your QA account credentials and numeric IDs. Use disposable QA records. Never commit `.env`.
4. Run tests using the Python module form (works even when the standalone `pytest` command is not on PATH):
   ```powershell
   py -m pytest -v
   ```
   Focused commands:
   ```powershell
   py -m pytest tests/test_admin_client.py -v
   py -m pytest tests/test_subscription.py -v
   py -m pytest tests/test_trainer_plans.py -v
   ```
5. Save the complete terminal output. A test is not passed until it has executed against the user's local QA API and returned the expected result.

## Required local environment variables for current role-based modules

| Variable | Purpose |
|---|---|
| `BASE_URL` | API base URL; normally `http://localhost:5000` |
| `TEST_EMAIL`, `TEST_PASSWORD` | Existing admin QA login |
| `TEST_TRAINER_EMAIL`, `TEST_TRAINER_PASSWORD` | Existing trainer QA login |
| `TEST_CLIENT_EMAIL`, `TEST_CLIENT_PASSWORD` | Existing client QA login |
| `TEST_TRAINER_ID` | Existing trainer user ID for subscription workflows |
| `TEST_CLIENT_ID` | Existing client user ID for subscription/workout/diet workflows |
| `TEST_EXERCISE_ID`, `TEST_EXERCISE_2_ID` | Two existing exercise IDs for workout-plan workflows |

The trainer/client account credentials and IDs must refer to records that exist in the same QA database used by the API. If client creation is currently broken, use an already-existing valid QA client ID for tests that need a client; do not invent an ID.

## Security and repository hygiene

Keep `.env` ignored and commit only the placeholder `.env.example`. Credentials committed in earlier Git history should be treated as exposed and rotated if they were real; deleting a file in a later commit does not erase its earlier history.

## Completion criteria

Before claiming complete coverage: map all 217 worksheet IDs to test functions and assertions; review every expected result against the OpenAPI contract and workbook; classify any blocked/non-automatable case explicitly; run the full suite against the QA server; and publish the actual pass/fail/skip report. Code being present is not proof that a test passed.
