"""Data-driven execution of every individual case sheet in GA_74_GYM_API_TS_TC.xlsx."""
from __future__ import annotations
import json, os, re, time
from datetime import date, timedelta
from pathlib import Path
from typing import Any
import openpyxl
import pytest
from dotenv import load_dotenv

load_dotenv()
ROOT = Path(__file__).resolve().parents[1]
WORKBOOK_PATH = Path(os.getenv("TEST_CASE_WORKBOOK", ROOT / "GA_74_GYM_API_TS_TC.xlsx"))
EXPECTED_CASE_COUNT = 217

def _cells(sheet, col, start, stop):
    return [str(sheet.cell(r, col).value).strip() for r in range(start, stop + 1)
            if sheet.cell(r, col).value is not None and str(sheet.cell(r, col).value).strip()]

def _load_cases():
    if not WORKBOOK_PATH.exists():
        pytest.skip(
            f"Workbook not found: {WORKBOOK_PATH}. Copy GA_74_GYM_API_TS_TC.xlsx to the repository root "
            "or set TEST_CASE_WORKBOOK in .env.",
            allow_module_level=True,
        )
    book = openpyxl.load_workbook(WORKBOOK_PATH, data_only=True, read_only=True)
    cases = []
    for sheet in book.worksheets:
        if sheet.title == "Test Scenario":
            continue
        case_id, description = sheet["D4"].value, sheet["F4"].value
        if not case_id:
            continue
        data, expected = _cells(sheet, 7, 11, 40), _cells(sheet, 6, 16, 50)
        method_line = next((v for v in data if re.match(r"Method\s*:", v, re.I)), "")
        url_line = next((v for v in data if re.match(r"URL\s*:", v, re.I)), "")
        if not method_line or not url_line:
            raise pytest.UsageError(f"{case_id} is missing Method or URL in the workbook.")
        method = method_line.split(":", 1)[1].strip().split(",")[0].strip().upper()
        url = url_line.split(":", 1)[1].strip()
        body_line = next((v for v in data if re.match(r"Body(?:\s*\(JSON\))?\s*:", v, re.I)), "")
        body_text = body_line.split(":", 1)[1].strip() if body_line else ""
        status_text = " ".join(expected)
        statuses = sorted({int(v) for v in re.findall(r"\b([1-5]\d{2})\b", status_text)})
        if not statuses:
            raise pytest.UsageError(f"{case_id} has no expected HTTP status in the workbook.")
        cases.append({"id": str(case_id), "description": str(description or case_id),
                      "data": data, "expected": expected, "method": method,
                      "url": url, "body_text": body_text, "allowed_statuses": statuses})
    book.close()
    if len(cases) != EXPECTED_CASE_COUNT:
        raise pytest.UsageError(f"Expected 217 case sheets, found {len(cases)} in {WORKBOOK_PATH}.")
    return cases

CASES = _load_cases()
STATE: dict[str, Any] = {}
TOKEN_CACHE: dict[str, str] = {}

def _env_id(alias):
    names = {
        "clId":"TEST_CLIENT_ID", "clientId":"TEST_CLIENT_ID", "clientUserId":"TEST_CLIENT_ID",
        "subClientId":"TEST_CLIENT_ID", "trainerId":"TEST_TRAINER_ID", "trainerUserId":"TEST_TRAINER_ID",
        "subTrainerId":"TEST_TRAINER_ID", "ex1Id":"TEST_EXERCISE_ID", "exerciseId":"TEST_EXERCISE_ID",
        "ex2Id":"TEST_EXERCISE_2_ID", "planId":"TEST_PLAN_ID", "assignmentId":"TEST_ASSIGNMENT_ID",
        "subscriptionId":"TEST_SUBSCRIPTION_ID", "pastSubscriptionId":"TEST_PAST_SUBSCRIPTION_ID",
        "dietId":"TEST_DIET_ID", "mealLogId":"TEST_MEAL_LOG_ID",
        "trNotifId":"TEST_TRAINER_NOTIFICATION_ID", "clNotifId":"TEST_CLIENT_NOTIFICATION_ID",
        "adNotifId":"TEST_ADMIN_NOTIFICATION_ID",
    }
    value = os.getenv(names[alias]) if alias in names else None
    return None if not value or value.startswith("replace_") else value

def _login(api_client, role):
    if role in TOKEN_CACHE:
        return TOKEN_CACHE[role]
    prefix = {"admin":"TEST", "trainer":"TEST_TRAINER", "client":"TEST_CLIENT"}[role]
    email = os.getenv(f"{prefix}_EMAIL")
    password = os.getenv(f"{prefix}_PASSWORD")
    if not email or not password or email.startswith("replace_") or password.startswith("replace_"):
        pytest.skip(f"Configure {prefix}_EMAIL and {prefix}_PASSWORD in .env.")
    response = api_client.post("/api/auth/login", data={"email":email, "password":password})
    assert response.status == 200, f"{role} login failed: {response.status} {response.text()}"
    token = response.json().get("token")
    assert token, f"{role} login response did not contain token."
    TOKEN_CACHE[role] = token
    return token

def _aliases():
    today = date.today()
    values = {
        "baseUrl":os.getenv("BASE_URL","http://localhost:5000").rstrip("/"),
        "trainerEmail":os.getenv("TEST_TRAINER_EMAIL",""),
        "clientEmail":os.getenv("TEST_CLIENT_EMAIL",""),
        "exerciseName":os.getenv("TEST_EXERCISE_NAME","QA Automation Exercise"),
        "planName":os.getenv("TEST_PLAN_NAME","QA Automation Workout Plan"),
        "trainerTempPassword":os.getenv("TEST_TRAINER_PASSWORD",""),
        "clientTempPassword":os.getenv("TEST_CLIENT_PASSWORD",""),
        "subStart":today.isoformat(), "subEnd":(today+timedelta(days=30)).isoformat(),
        "subEnd2":(today+timedelta(days=60)).isoformat(),
        "pastStart":(today-timedelta(days=10)).isoformat(),
        "pastEnd":(today-timedelta(days=1)).isoformat(),
    }
    for alias in ("clId","clientId","clientUserId","subClientId","trainerId","trainerUserId","subTrainerId",
                  "ex1Id","exerciseId","ex2Id","planId","assignmentId","subscriptionId","pastSubscriptionId",
                  "dietId","mealLogId","trNotifId","clNotifId","adNotifId"):
        value = STATE.get(alias) or _env_id(alias)
        if value not in (None,""):
            values[alias] = value
    return values

def _replace(text, aliases, case_id):
    def sub(match):
        key = match.group(1)
        if key not in aliases or aliases[key] in (None,"") or (isinstance(aliases[key], str) and aliases[key].startswith("replace_")):
            pytest.skip(f"{case_id} requires placeholder {{{{{key}}}}}; set its TEST_* value in .env.")
        return str(aliases[key])
    return re.sub(r"\{\{([^}]+)\}\}", sub, text)

def _token_alias(api_client, alias):
    role = "admin" if alias == "adminToken" else "trainer" if alias in ("trToken","trainerToken") else "client"
    return _login(api_client, role)

def _find_id(value):
    keys = {"id","user_id","client_id","trainer_id","exercise_id","plan_id","assignment_id",
            "workout_assignment_id","subscription_id","diet_id","meal_log_id","log_id","notification_id"}
    if isinstance(value, dict):
        for k,v in value.items():
            if k.lower() in keys and isinstance(v,int):
                return v
        for v in value.values():
            found = _find_id(v)
            if found is not None: return found
    if isinstance(value,list):
        for v in value:
            found = _find_id(v)
            if found is not None: return found
    return None

def _remember(case, response):
    if not 200 <= response.status < 300:
        return
    try: payload = response.json()
    except Exception: return
    found = _find_id(payload)
    if found is None: return
    cid, url = case["id"], case["url"].lower()
    if "admintrainer" in cid.lower():
        STATE.update(trainerUserId=found, trainerId=found)
    elif "adminclient" in cid.lower():
        STATE.update(clientUserId=found, clientId=found, clId=found)
    elif "adminexercise" in cid.lower():
        STATE.update(exerciseId=found, ex1Id=found)
    elif "subscription" in cid.lower() and case["method"] == "POST":
        STATE["subscriptionId"] = found
        if "past" in cid.lower(): STATE["pastSubscriptionId"] = found
    elif "workoutplan" in cid.lower() and "/assign" not in url:
        STATE["planId"] = found
    elif "dietplan" in cid.lower():
        STATE["dietId"] = found
    elif "clientdiet" in cid.lower() and "/meals/log" in url:
        STATE["mealLogId"] = found
    elif "workoutplan" in cid.lower() and "/assign" in url:
        STATE["assignmentId"] = found

def _send(client, method, path, body, headers):
    method = method.upper()
    if method == "GET": return client.get(path, headers=headers)
    if method == "POST": return client.post(path, data=body, headers=headers)
    if method == "PUT": return client.put(path, data=body, headers=headers)
    if method == "PATCH": return client.patch(path, data=body, headers=headers)
    if method == "DELETE": return client.delete(path, headers=headers)
    pytest.fail(f"Unsupported method in workbook: {method}")

@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_every_workbook_test_case(case, api_client):
    aliases = _aliases()
    if case["id"] == "TC_Login_01":
        email, password = os.getenv("TEST_EMAIL",""), os.getenv("TEST_PASSWORD","")
        if not email or not password or email.startswith("replace_") or password.startswith("replace_"):
            pytest.skip("Configure TEST_EMAIL and TEST_PASSWORD in .env for the valid admin login case.")
        body = {"email":email, "password":password}
    elif case["body_text"]:
        raw = case["body_text"]
        # Sample credentials in the workbook are replaced by local QA credentials only for valid admin login.
        raw = _replace(raw, aliases, case["id"])
        try: body = json.loads(raw) if raw.lower() != "none" else None
        except json.JSONDecodeError as exc: pytest.fail(f"{case['id']} request body JSON error after substitution: {exc}")
    else:
        body = None

    path = _replace(case["url"], aliases, case["id"])
    headers = {}
    auth_line = next((v for v in case["data"] if "Authorization:" in v and "not sent" not in v.lower()), None)
    if auth_line:
        match = re.search(r"Bearer\s+\{\{([^}]+)\}\}", auth_line)
        if match:
            alias = match.group(1)
            headers["Authorization"] = f"Bearer {_token_alias(api_client, alias)}"
        elif "Bearer " in auth_line:
            headers["Authorization"] = _replace(auth_line, aliases, case["id"]).split("Authorization:",1)[-1].strip()

    started = time.perf_counter()
    response = _send(api_client, case["method"], path, body, headers)
    elapsed_ms = (time.perf_counter()-started)*1000
    assert response.status in case["allowed_statuses"], (
        f"{case['id']} - {case['description']}: expected {case['allowed_statuses']}, "
        f"received {response.status}. Response: {response.text()}"
    )

    if case["id"] == "TC_Health_01" and response.status == 200:
        payload = response.json()
        assert payload.get("status") == "OK" and payload.get("timestamp"), response.text()
        assert elapsed_ms < 1000, f"Health endpoint took {elapsed_ms:.1f} ms."
    if case["id"] == "TC_Login_01" and response.status == 200:
        payload = response.json()
        assert payload.get("token") and isinstance(payload.get("user"),dict), response.text()
        assert payload["user"].get("role") == "admin" and "password" not in payload["user"], response.text()
    if "no token" in " ".join(case["expected"]).lower():
        try: payload = response.json()
        except Exception: payload = {}
        assert not (isinstance(payload,dict) and payload.get("token")), response.text()
    _remember(case, response)
