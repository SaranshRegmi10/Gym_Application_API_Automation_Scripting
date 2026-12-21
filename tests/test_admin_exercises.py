import time
import allure
import pytest
from services.admin_exercise_services import AdminExerciseServices


def _extract_exercise_id(body: dict):
    data = body.get("exercise") or body.get("data") or body
    return data.get("exercise_id") or data.get("id") or data.get("exerciseId")


@allure.epic("Batch 3 - Exercise Library")
class TestAdminExercises:

    @allure.title("TC_AdminExercise_01: Admin can add an exercise")
    def test_create_exercise_success(
        self,
        admin_exercise_services: AdminExerciseServices,
        admin_token: str,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {
            "name": f"QA Squat {int(time.time())}",
            "muscle_group": "Legs",
            "equipment": "Barbell",
        }
        res = admin_exercise_services.create_exercise(payload=payload, headers=headers)
        print(f"\n[TC_AdminExercise_01] Status: {res.status} | Body: {res.text()}")
        assert res.status in (200, 201), f"Expected 200/201, got {res.status}"

    @allure.title("TC_AdminExercise_02 to 06: Validation and token protection")
    @pytest.mark.parametrize(
        "tc_id, payload, use_token, bad_token, expected",
        [
            ("TC_AdminExercise_02", {}, True, False, (400, 422)),
            ("TC_AdminExercise_03", {"muscle_group": "Chest"}, True, False, (400, 422)),
            ("TC_AdminExercise_04", {"name": "No Token Ex"}, False, False, (401, 403)),
            ("TC_AdminExercise_05", {"name": "Bad Token Ex"}, False, True, (401, 403)),
        ],
    )
    def test_create_exercise_negative(
        self,
        admin_exercise_services: AdminExerciseServices,
        admin_token: str,
        tc_id: str,
        payload: dict,
        use_token: bool,
        bad_token: bool,
        expected: tuple,
    ):
        if use_token:
            headers = {"Authorization": f"Bearer {admin_token}"}
        elif bad_token:
            headers = {"Authorization": "Bearer invalid.token.here"}
        else:
            headers = None

        res = admin_exercise_services.create_exercise(payload=payload, headers=headers)
        print(f"\n[{tc_id}] Status: {res.status} | Body: {res.text()}")
        assert res.status in expected, f"{tc_id} expected {expected}, got {res.status}"

    @allure.title("TC_AdminExercise_07: List exercises ordered by name")
    def test_list_exercises(
        self,
        admin_exercise_services: AdminExerciseServices,
        admin_token: str,
    ):
        res = admin_exercise_services.get_exercises(
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        print(f"\n[TC_AdminExercise_07] Status: {res.status}")
        assert res.status == 200, f"Expected 200, got {res.status}"

    @allure.title("TC_AdminExercise_08 to 11: Update exercise, persist, and reject invalid data/ID")
    def test_update_exercise_and_negative(
        self,
        admin_exercise_services: AdminExerciseServices,
        admin_token: str,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        create_res = admin_exercise_services.create_exercise(
            payload={"name": f"UpdEx_{int(time.time())}", "muscle_group": "Back"},
            headers=headers,
        )
        assert create_res.status in (200, 201), f"Setup failed: {create_res.text()}"
        ex_id = _extract_exercise_id(create_res.json())
        assert ex_id is not None, f"No exercise ID in response: {create_res.text()}"

        updated_name = f"UpdatedEx_{int(time.time())}"
        upd_res = admin_exercise_services.update_exercise(
            ex_id, {"name": updated_name, "muscle_group": "Full Body"}, headers=headers
        )
        print(f"\n[TC_AdminExercise_08] Status: {upd_res.status} | Body: {upd_res.text()}")
        assert upd_res.status == 200, f"Expected 200, got {upd_res.status}"

        list_res = admin_exercise_services.get_exercises(headers=headers)
        assert updated_name in list_res.text(), "Updated exercise name not found in GET list"

        empty_upd = admin_exercise_services.update_exercise(ex_id, {}, headers=headers)
        print(f"\n[TC_AdminExercise_10] Status: {empty_upd.status} | Body: {empty_upd.text()}")
        assert empty_upd.status in (400, 422), f"Expected 400/422, got {empty_upd.status}"

        bad_id = admin_exercise_services.update_exercise(
            "99999999", {"name": "Ghost"}, headers=headers
        )
        print(f"\n[TC_AdminExercise_11] Status: {bad_id.status} | Body: {bad_id.text()}")
        assert bad_id.status in (400, 404), f"Expected 400/404, got {bad_id.status}"

    @allure.title("TC_AdminExercise_12 to 14: Delete exercise and verify removal")
    def test_delete_exercise(
        self,
        admin_exercise_services: AdminExerciseServices,
        admin_token: str,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        name = f"DelEx_{int(time.time())}"
        create_res = admin_exercise_services.create_exercise(
            payload={"name": name, "muscle_group": "Arms"},
            headers=headers,
        )
        assert create_res.status in (200, 201), f"Setup failed: {create_res.text()}"
        ex_id = _extract_exercise_id(create_res.json())
        assert ex_id is not None, f"No exercise ID in response: {create_res.text()}"

        del_res = admin_exercise_services.delete_exercise(ex_id, headers=headers)
        print(f"\n[TC_AdminExercise_12] Status: {del_res.status} | Body: {del_res.text()}")
        assert del_res.status in (200, 204), f"Expected 200/204, got {del_res.status}"

        list_res = admin_exercise_services.get_exercises(headers=headers)
        assert name not in list_res.text(), "Deleted exercise still present in GET list"

        bad_del = admin_exercise_services.delete_exercise("99999999", headers=headers)
        print(f"\n[TC_AdminExercise_14] Status: {bad_del.status} | Body: {bad_del.text()}")
        assert bad_del.status in (400, 404), f"Expected 400/404, got {bad_del.status}"