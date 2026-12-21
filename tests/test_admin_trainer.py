import time
import pytest
import allure
from services.admin_trainer_services import AdminTrainerServices


@allure.epic("Batch 2 - Admin User & Trainer Management")
@allure.feature("TS_AdminTrainer_01 to 04 - Trainer Management")
class TestAdminTrainers:

    # --- TS_AdminTrainer_01: Create Trainer (Happy Path) ---
    @allure.title("TC_AdminTrainer_01: Verify admin can create a trainer")
    def test_create_trainer_success(
        self,
        admin_trainer_services: AdminTrainerServices,
        admin_token: str,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        unique_email = f"trainer_{int(time.time())}@gym.com"

        payload = {
            "name": "QA Test Trainer",
            "email": unique_email,
            "phone": "9800000001",
            "specialization": "Strength Training",
        }

        with allure.step("Send POST /api/admin/trainers with valid admin token and trainer data"):
            response = admin_trainer_services.create_trainer(payload=payload, headers=headers)

        with allure.step("Verify status code is 201 (or 200) and response contains trainer data"):
            body = response.json()
            print(f"\n[TC_AdminTrainer_01] Status: {response.status} | Body: {body}")
            assert response.status in (200, 201), f"Expected 200/201, got {response.status}"

    # --- TS_AdminTrainer_02: Validation, Duplicate & Missing Token ---
    @allure.title("TS_AdminTrainer_02: Reject duplicate, missing, or invalid trainer data")
    @pytest.mark.parametrize(
        "tc_id, payload, expected_statuses",
        [
            ("TC_AdminTrainer_03", {}, (400, 422)),
            ("TC_AdminTrainer_04", {"name": "No Email"}, (400, 422)),
            pytest.param(
                "TC_AdminTrainer_05",
                {"name": "Bad Email", "email": "not-an-email"},
                (400, 422),
                # marks=pytest.mark.xfail(
                #     reason="Known bug: API accepts invalid email format and returns 201"
                # ),
            ),
        ],
    )
    def test_create_trainer_invalid_data(
        self,
        admin_trainer_services: AdminTrainerServices,
        admin_token: str,
        tc_id: str,
        payload: dict,
        expected_statuses: tuple,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        with allure.step(f"{tc_id}: Send POST /api/admin/trainers with {payload}"):
            response = admin_trainer_services.create_trainer(payload, headers)
            print(f"\n[{tc_id}] Status: {response.status} | Body: {response.text()}")
            assert response.status in expected_statuses, (
                f"{tc_id} expected {expected_statuses}, got {response.status}"
            )

    @allure.title("TC_AdminTrainer_02: Reject duplicate trainer email")
    def test_create_trainer_duplicate_email(
        self,
        admin_trainer_services: AdminTrainerServices,
        admin_token: str,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        unique_email = f"dup_trainer_{int(time.time())}@gym.com"
        payload = {
            "name": "Duplicate Test Trainer",
            "email": unique_email,
            "phone": "9800000002",
            "specialization": "Cardio",
        }

        with allure.step("Create trainer first time"):
            first_res = admin_trainer_services.create_trainer(payload, headers)
            assert first_res.status in (200, 201), (
                f"Setup failed: {first_res.status} {first_res.text()}"
            )

        with allure.step("Send same email again and expect 400 or 409"):
            second_res = admin_trainer_services.create_trainer(payload, headers)
            print(f"\n[TC_AdminTrainer_02] Status: {second_res.status} | Body: {second_res.text()}")
            assert second_res.status in (400, 409), f"Expected 400/409, got {second_res.status}"

    @allure.title("TC_AdminTrainer_06: Reject creating trainer without token")
    def test_create_trainer_no_token(self, admin_trainer_services: AdminTrainerServices):
        payload = {
            "name": "Unauthorized Trainer",
            "email": f"unauth_{int(time.time())}@gym.com",
            "phone": "9800000003",
            "specialization": "Yoga",
        }
        with allure.step("Send POST /api/admin/trainers without Authorization header"):
            response = admin_trainer_services.create_trainer(payload, headers=None)
            print(f"\n[TC_AdminTrainer_06] Status: {response.status} | Body: {response.text()}")
            assert response.status in (401, 403), f"Expected 401/403, got {response.status}"

    # --- TS_AdminTrainer_03: List & Update Trainers ---
    @allure.title("TC_AdminTrainer_07: List all trainers")
    def test_get_trainers_success(
        self,
        admin_trainer_services: AdminTrainerServices,
        admin_token: str,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        with allure.step("Send GET /api/admin/trainers with valid admin token"):
            response = admin_trainer_services.get_trainer(headers=headers)
            body = response.json()
            print(f"\n[TC_AdminTrainer_07] Status: {response.status} | Body: {body}")
            assert response.status == 200, f"Expected 200, got {response.status}"

    @allure.title("TC_AdminTrainer_08 & 09: Update existing trainer and reject invalid ID")
    def test_update_trainer_and_invalid_id(
        self,
        admin_trainer_services: AdminTrainerServices,
        admin_token: str,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {
            "name": "Update Target Trainer",
            "email": f"upd_trainer_{int(time.time())}@gym.com",
            "phone": "9800000004",
            "specialization": "HIIT",
        }

        create_res = admin_trainer_services.create_trainer(payload, headers)
        assert create_res.status in (200, 201), (
            f"Setup failed: {create_res.status} {create_res.text()}"
        )
        body = create_res.json()
        user_id = body["trainer"]["user_id"]

        with allure.step(f"TC_AdminTrainer_08: Update trainer {user_id}"):
            update_payload = {"name": "Updated Trainer Name", "specialization": "CrossFit"}
            upd_res = admin_trainer_services.update_trainer(user_id, update_payload, headers)
            print(f"\n[TC_AdminTrainer_08] Status: {upd_res.status} | Body: {upd_res.text()}")
            assert upd_res.status == 200, f"Expected 200, got {upd_res.status}"

        with allure.step("TC_AdminTrainer_09: Update non-existent trainer ID"):
            bad_res = admin_trainer_services.update_trainer("99999999", update_payload, headers)
            print(f"\n[TC_AdminTrainer_09] Status: {bad_res.status} | Body: {bad_res.text()}")
            assert bad_res.status in (400, 404), f"Expected 400/404, got {bad_res.status}"

    # --- TS_AdminTrainer_04: Delete Trainer ---
    @allure.title("TC_AdminTrainer_10 & 11: Delete existing trainer and reject invalid ID")
    def test_delete_trainer_and_invalid_id(
        self,
        admin_trainer_services: AdminTrainerServices,
        admin_token: str,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {
            "name": "Delete Target Trainer",
            "email": f"del_trainer_{int(time.time())}@gym.com",
            "phone": "9800000005",
            "specialization": "Pilates",
        }

        create_res = admin_trainer_services.create_trainer(payload, headers)
        assert create_res.status in (200, 201), (
            f"Setup failed: {create_res.status} {create_res.text()}"
        )
        body = create_res.json()
        user_id = body["trainer"]["user_id"]

        with allure.step(f"TC_AdminTrainer_10: Delete trainer {user_id}"):
            del_res = admin_trainer_services.delete_trainer(user_id, headers)
            print(f"\n[TC_AdminTrainer_10] Status: {del_res.status} | Body: {del_res.text()}")
            assert del_res.status in (200, 204), f"Expected 200/204, got {del_res.status}"

        with allure.step("TC_AdminTrainer_11: Delete non-existent trainer ID"):
            bad_res = admin_trainer_services.delete_trainer("99999999", headers)
            print(f"\n[TC_AdminTrainer_11] Status: {bad_res.status} | Body: {bad_res.text()}")
            assert bad_res.status in (400, 404), f"Expected 400/404, got {bad_res.status}"