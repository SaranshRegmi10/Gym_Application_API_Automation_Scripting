"""Workbook-aligned trainer workout/diet plan tests.

Required local .env values: TEST_TRAINER_EMAIL/PASSWORD, TEST_CLIENT_EMAIL/PASSWORD,
TEST_CLIENT_ID, TEST_EXERCISE_ID and TEST_EXERCISE_2_ID.
Use disposable QA accounts and records only.
"""
import json
import os
import time
import pytest
import allure
from services.trainer_plan_services import TrainerPlanServices


def _headers(token):
    return {"Authorization": f"Bearer {token}"}


def _required_id(name):
    value = os.getenv(name)
    if not value:
        pytest.skip(f"Set {name} in local .env for this workbook test.")
    return int(value)


def _exercise_ids():
    first = _required_id("TEST_EXERCISE_ID")
    second = _required_id("TEST_EXERCISE_2_ID")
    return first, second


def _plan_payload(two=True):
    first, second = _exercise_ids()
    exercises = [{"exercise_id": first, "sets": 3, "reps": 12, "rest_time": 60, "notes": "QA plan"}]
    if two:
        exercises.append({"exercise_id": second, "sets": 4, "reps": 10, "rest_time": 45})
    return {"plan_name": f"QA Plan {int(time.time() * 1000)}", "exercises": exercises}


def _create_plan(svc, token):
    response = svc.create_workout_plan(_plan_payload(), _headers(token))
    assert response.status == 201, response.text()
    plan_id = response.json().get("plan_id")
    assert isinstance(plan_id, int), response.text()
    return plan_id


def _create_assignment(svc, token):
    client_id = _required_id("TEST_CLIENT_ID")
    plan_id = _create_plan(svc, token)
    response = svc.assign_workout({"plan_id": plan_id, "client_ids": [client_id]}, _headers(token))
    assert response.status == 200, response.text()
    return plan_id, client_id


def _find_assignment_id(value):
    if isinstance(value, dict):
        for key in ("assignment_id", "workout_assignment_id"):
            candidate = value.get(key)
            if isinstance(candidate, int):
                return candidate
        for nested in value.values():
            found = _find_assignment_id(nested)
            if found is not None:
                return found
    elif isinstance(value, list):
        for item in value:
            found = _find_assignment_id(item)
            if found is not None:
                return found
    return None


def _client_assignment_id(api_client, client_token):
    response = api_client.get("/api/client/workouts", headers=_headers(client_token))
    assert response.status == 200, response.text()
    assignment_id = _find_assignment_id(response.json())
    assert assignment_id is not None, f"No assignment ID found in client workouts: {response.text()}"
    return assignment_id


def _create_diet(svc, token):
    client_id = _required_id("TEST_CLIENT_ID")
    response = svc.create_diet_plan({
        "client_id": client_id,
        "meals": [
            {"meal_name": "Breakfast - Oats & Eggs", "protein": 30, "carbs": 45, "fats": 12, "calories": 400},
            {"meal_name": "Lunch - Chicken & Rice", "protein": 40, "carbs": 55, "fats": 15, "calories": 520},
        ],
    }, _headers(token))
    assert response.status == 201, response.text()
    diet_id = response.json().get("diet_id")
    assert isinstance(diet_id, int), response.text()
    return diet_id


@allure.epic("GA-74 API TESTING")
@allure.feature("Workout Plans - TC_WorkoutPlan_01 to TC_WorkoutPlan_31")
class TestWorkoutPlans:
    @allure.title("TC_WorkoutPlan_01: Trainer creates a plan with two exercises")
    def test_TC_WorkoutPlan_01(self, trainer_plan_services, trainer_token):
        response = trainer_plan_services.create_workout_plan(_plan_payload(), _headers(trainer_token))
        assert response.status == 201, response.text()
        assert response.json().get("message")
        assert isinstance(response.json().get("plan_id"), int)

    @pytest.mark.parametrize("tc_id,payload", [
        ("TC_WorkoutPlan_02", {"exercises": [{"exercise_id": 1, "sets": 3, "reps": 12}]}),
        ("TC_WorkoutPlan_03", {"plan_name": "No exercises"}),
        ("TC_WorkoutPlan_04", {"plan_name": "Empty exercises", "exercises": []}),
        ("TC_WorkoutPlan_05", {"plan_name": "Unknown exercise", "exercises": [{"exercise_id": 999999, "sets": 3, "reps": 12}]}),
        ("TC_WorkoutPlan_06", {"plan_name": "Missing sets", "exercises": [{"exercise_id": 1, "reps": 12}]}),
    ])
    def test_TC_WorkoutPlan_02_to_06_invalid_create(self, trainer_plan_services, trainer_token, tc_id, payload):
        response = trainer_plan_services.create_workout_plan(payload, _headers(trainer_token))
        assert response.status == 400, f"{tc_id}: {response.status} {response.text()}"

    def test_TC_WorkoutPlan_07_create_without_token(self, trainer_plan_services):
        payload = {"plan_name": "Unauthorized plan", "exercises": []}
        response = trainer_plan_services.create_workout_plan(payload)
        assert response.status == 401, response.text()

    def test_TC_WorkoutPlan_08_client_token_for_trainer_endpoint(self, trainer_plan_services, client_token):
        payload = {"plan_name": "Wrong role plan", "exercises": []}
        response = trainer_plan_services.create_workout_plan(payload, _headers(client_token))
        assert response.status in (401, 403), response.text()

    def test_TC_WorkoutPlan_09_trainer_lists_own_plans(self, trainer_plan_services, trainer_token):
        response = trainer_plan_services.list_workout_plans(_headers(trainer_token))
        assert response.status == 200, response.text()
        assert isinstance(response.json(), list)

    def test_TC_WorkoutPlan_10_trainer_views_plan_details(self, trainer_plan_services, trainer_token):
        plan_id = _create_plan(trainer_plan_services, trainer_token)
        response = trainer_plan_services.get_workout_plan(plan_id, _headers(trainer_token))
        assert response.status == 200, response.text()

    def test_TC_WorkoutPlan_11_unknown_plan_details(self, trainer_plan_services, trainer_token):
        response = trainer_plan_services.get_workout_plan(999999, _headers(trainer_token))
        assert response.status == 404, response.text()

    def test_TC_WorkoutPlan_12_and_13_rename_and_verify(self, trainer_plan_services, trainer_token):
        plan_id = _create_plan(trainer_plan_services, trainer_token)
        new_name = f"Renamed QA Plan {int(time.time())}"
        updated = trainer_plan_services.update_workout_plan(plan_id, {"plan_name": new_name}, _headers(trainer_token))
        assert updated.status == 200, updated.text()
        details = trainer_plan_services.get_workout_plan(plan_id, _headers(trainer_token))
        assert details.status == 200, details.text()
        assert new_name in details.text()

    def test_TC_WorkoutPlan_14_and_15_replace_exercises(self, trainer_plan_services, trainer_token):
        plan_id = _create_plan(trainer_plan_services, trainer_token)
        first, _ = _exercise_ids()
        updated = trainer_plan_services.update_workout_plan(
            plan_id, {"exercises": [{"exercise_id": first, "sets": 2, "reps": 8}]}, _headers(trainer_token)
        )
        assert updated.status == 200, updated.text()
        details = trainer_plan_services.get_workout_plan(plan_id, _headers(trainer_token))
        assert details.status == 200, details.text()
        body = details.json()
        exercises = body.get("exercises")
        assert isinstance(exercises, list) and len(exercises) == 1, json.dumps(body)

    def test_TC_WorkoutPlan_16_update_unknown_plan(self, trainer_plan_services, trainer_token):
        response = trainer_plan_services.update_workout_plan(999999, {"plan_name": "Ghost"}, _headers(trainer_token))
        assert response.status == 404, response.text()

    def test_TC_WorkoutPlan_17_assign_plan_to_client(self, trainer_plan_services, trainer_token):
        _create_assignment(trainer_plan_services, trainer_token)

    def test_TC_WorkoutPlan_18_duplicate_assignment_is_skipped(self, trainer_plan_services, trainer_token):
        plan_id, client_id = _create_assignment(trainer_plan_services, trainer_token)
        response = trainer_plan_services.assign_workout({"plan_id": plan_id, "client_ids": [client_id]}, _headers(trainer_token))
        assert response.status == 200, response.text()

    @pytest.mark.parametrize("tc_id,payload", [
        ("TC_WorkoutPlan_19", {"client_ids": [1]}),
        ("TC_WorkoutPlan_20", {"plan_id": 1}),
        ("TC_WorkoutPlan_21", {"plan_id": 999999, "client_ids": [1]}),
    ])
    def test_TC_WorkoutPlan_19_to_21_invalid_assignment(self, trainer_plan_services, trainer_token, tc_id, payload):
        response = trainer_plan_services.assign_workout(payload, _headers(trainer_token))
        assert response.status == 400, f"{tc_id}: {response.status} {response.text()}"

    def test_TC_WorkoutPlan_22_assign_without_token(self, trainer_plan_services):
        response = trainer_plan_services.assign_workout({"plan_id": 1, "client_ids": [1]})
        assert response.status == 401, response.text()

    def test_TC_WorkoutPlan_23_trainer_views_assigned_workout(self, trainer_plan_services, trainer_token, client_token, api_client):
        _create_assignment(trainer_plan_services, trainer_token)
        assignment_id = _client_assignment_id(api_client, client_token)
        response = trainer_plan_services.get_client_workout(
            _required_id("TEST_CLIENT_ID"), assignment_id, _headers(trainer_token)
        )
        assert response.status == 200, response.text()

    def test_TC_WorkoutPlan_24_unknown_assignment(self, trainer_plan_services, trainer_token):
        client_id = _required_id("TEST_CLIENT_ID")
        response = trainer_plan_services.get_client_workout(client_id, 999999, _headers(trainer_token))
        assert response.status == 404, response.text()

    def test_TC_WorkoutPlan_25_customize_assignment(self, trainer_plan_services, trainer_token, client_token, api_client):
        _create_assignment(trainer_plan_services, trainer_token)
        assignment_id = _client_assignment_id(api_client, client_token)
        first, _ = _exercise_ids()
        response = trainer_plan_services.customize_client_workout(
            _required_id("TEST_CLIENT_ID"), assignment_id,
            {"overrides": [{"exercise_id": first, "custom_sets": 2, "custom_reps": 8, "custom_rest_time": 90}]},
            _headers(trainer_token),
        )
        assert response.status == 200, response.text()

    def test_TC_WorkoutPlan_26_client_sees_override(self, trainer_plan_services, trainer_token, client_token, api_client):
        _create_assignment(trainer_plan_services, trainer_token)
        assignment_id = _client_assignment_id(api_client, client_token)
        first, _ = _exercise_ids()
        changed = trainer_plan_services.customize_client_workout(
            _required_id("TEST_CLIENT_ID"), assignment_id,
            {"overrides": [{"exercise_id": first, "custom_sets": 2, "custom_reps": 8}]},
            _headers(trainer_token),
        )
        assert changed.status == 200, changed.text()
        details = trainer_plan_services.get_client_workout(
            _required_id("TEST_CLIENT_ID"), assignment_id, _headers(trainer_token)
        )
        assert details.status == 200, details.text()
        assert "2" in details.text() and "8" in details.text()

    def test_TC_WorkoutPlan_27_customize_without_overrides(self, trainer_plan_services, trainer_token, client_token, api_client):
        _create_assignment(trainer_plan_services, trainer_token)
        assignment_id = _client_assignment_id(api_client, client_token)
        response = trainer_plan_services.customize_client_workout(
            _required_id("TEST_CLIENT_ID"), assignment_id, {}, _headers(trainer_token)
        )
        assert response.status == 400, response.text()

    def test_TC_WorkoutPlan_28_customize_unknown_assignment(self, trainer_plan_services, trainer_token):
        response = trainer_plan_services.customize_client_workout(
            _required_id("TEST_CLIENT_ID"), 999999,
            {"overrides": [{"exercise_id": _required_id("TEST_EXERCISE_ID"), "custom_sets": 2}]},
            _headers(trainer_token),
        )
        assert response.status == 404, response.text()

    def test_TC_WorkoutPlan_29_to_31_delete_and_verify(self, trainer_plan_services, trainer_token):
        plan_id = _create_plan(trainer_plan_services, trainer_token)
        deleted = trainer_plan_services.delete_workout_plan(plan_id, _headers(trainer_token))
        assert deleted.status == 200, deleted.text()
        repeated = trainer_plan_services.delete_workout_plan(plan_id, _headers(trainer_token))
        assert repeated.status == 404, repeated.text()
        details = trainer_plan_services.get_workout_plan(plan_id, _headers(trainer_token))
        assert details.status == 404, details.text()


@allure.epic("GA-74 API TESTING")
@allure.feature("Diet Plans - TC_DietPlan_01 to TC_DietPlan_13")
class TestDietPlans:
    @allure.title("TC_DietPlan_01 create a two-meal plan")
    def test_TC_DietPlan_01(self, trainer_plan_services, trainer_token):
        diet_id = _create_diet(trainer_plan_services, trainer_token)
        assert diet_id > 0

    @pytest.mark.parametrize("tc_id,payload", [
        ("TC_DietPlan_02", {"meals": [{"meal_name": "Breakfast"}]}),
        ("TC_DietPlan_03", {"client_id": 1}),
        ("TC_DietPlan_04", {"client_id": 1, "meals": [{"protein": 20}]}),
        ("TC_DietPlan_05", {"client_id": 999999, "meals": [{"meal_name": "QA meal"}]}),
    ])
    def test_TC_DietPlan_02_to_05_invalid_create(self, trainer_plan_services, trainer_token, tc_id, payload):
        response = trainer_plan_services.create_diet_plan(payload, _headers(trainer_token))
        assert response.status == 400, f"{tc_id}: {response.status} {response.text()}"

    def test_TC_DietPlan_06_create_without_token(self, trainer_plan_services):
        response = trainer_plan_services.create_diet_plan({"client_id": 1, "meals": [{"meal_name": "Breakfast"}]})
        assert response.status == 401, response.text()

    def test_TC_DietPlan_07_client_token_for_trainer_endpoint(self, trainer_plan_services, client_token):
        client_id = _required_id("TEST_CLIENT_ID")
        response = trainer_plan_services.create_diet_plan(
            {"client_id": client_id, "meals": [{"meal_name": "Breakfast"}]}, _headers(client_token)
        )
        assert response.status in (401, 403), response.text()

    def test_TC_DietPlan_08_trainer_lists_own_diet_plans(self, trainer_plan_services, trainer_token):
        response = trainer_plan_services.list_diet_plans(_headers(trainer_token))
        assert response.status == 200, response.text()
        assert isinstance(response.json(), list)

    def test_TC_DietPlan_09_trainer_views_client_diet_plans(self, trainer_plan_services, trainer_token):
        _create_diet(trainer_plan_services, trainer_token)
        response = trainer_plan_services.get_client_diet_plans(_required_id("TEST_CLIENT_ID"), _headers(trainer_token))
        assert response.status == 200, response.text()
        assert isinstance(response.json(), list)
        assert len(response.json()) >= 1

    def test_TC_DietPlan_10_unknown_client_diet_plans(self, trainer_plan_services, trainer_token):
        response = trainer_plan_services.get_client_diet_plans(999999, _headers(trainer_token))
        assert response.status == 200, response.text()
        assert response.json() == []

    def test_TC_DietPlan_11_to_13_delete_and_verify(self, trainer_plan_services, trainer_token):
        diet_id = _create_diet(trainer_plan_services, trainer_token)
        client_id = _required_id("TEST_CLIENT_ID")
        deleted = trainer_plan_services.delete_diet_plan(diet_id, _headers(trainer_token))
        assert deleted.status == 200, deleted.text()
        repeated = trainer_plan_services.delete_diet_plan(diet_id, _headers(trainer_token))
        assert repeated.status == 404, repeated.text()
        remaining = trainer_plan_services.get_client_diet_plans(client_id, _headers(trainer_token))
        assert remaining.status == 200, remaining.text()
        assert all(item.get("diet_id") != diet_id for item in remaining.json())
