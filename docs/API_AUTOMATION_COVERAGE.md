# Gym API automation coverage

## Full workbook runner

`tests/test_workbook_all_cases.py` creates one pytest item for each individual test-case worksheet in `GA_74_GYM_API_TS_TC.xlsx` (217 case sheets). It reads the workbook's Method, URL, request headers/body, and expected HTTP status, and reports each test using its original test-case ID.

### One-time setup

1. Copy `GA_74_GYM_API_TS_TC.xlsx` into the repository root (next to `.env.example`). Alternatively, set `TEST_CASE_WORKBOOK` to its absolute path in `.env`.
2. Copy `.env.example` to `.env`.
3. Replace the account credentials and existing database IDs with valid QA values. The runner obtains JWTs by logging in with the configured admin, trainer, and client accounts; do not paste JWTs into `.env`.
4. Ensure the backend is running at `BASE_URL` and use a disposable QA database. Several workbook cases create, update, and delete records.
5. Install dependencies:
   ```powershell
   py -m pip install -r requirements-dev.txt
   ```

### Run all 217 workbook cases

```powershell
py -m pytest tests/test_workbook_all_cases.py -v
```

Run a single case by its workbook ID:

```powershell
py -m pytest tests/test_workbook_all_cases.py -v -k TC_ClientWorkout_05
```

The runner expects exactly 217 individual case sheets. It uses the workbook's expected status codes and adds explicit response checks for the health and successful admin-login cases. Missing credentials or unresolved data placeholders are reported as skipped with the required environment variable named in the reason. IDs created by earlier create requests are remembered during the same sequential pytest run; optional `TEST_*_ID` variables are fallbacks for records that already exist.

## Existing focused modules

The repository also retains focused modules for health, login/profile, admin workflows, subscriptions, workout plans and diet plans. These can be run separately, for example:

```powershell
py -m pytest tests/test_subscription.py tests/test_trainer_plans.py -v
```

## Important validation note

This adds scripts and workbook traceability; it does not claim the tests have passed. Live execution must be performed against your local QA API after you revise `.env`. Review skipped cases and actual responses, especially where a test depends on an existing foreign-key ID or a record created by an earlier case. Do not weaken expected assertions merely to make a test green.

## Security

Keep `.env` local and ignored by Git. Commit only placeholder values in `.env.example`. If any real credentials were previously committed, rotate them because deleting a file in a later commit does not remove it from Git history.
