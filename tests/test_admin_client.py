import time
import allure
import pytest
from services.admin_trainer_services import AdminTrainerServices
from services.admin_client_services import AdminClientServices


def _extract_user_id(body:dict):
    """Safely grabs user_id from a created client/trainer response"""
    data = body.get("client") or body.get("trainer") or body.get("data") or body
    return data.get("user_id") or data.get("id") or data.get("userId")

@allure.epic("Batch 2 - Admin User & Trainer Management")
@allure.feature("TS_AdminClient_01 - Create Client")
class TestAdminClients:

    @allure.title("TC_AdminClient_01: Verify admin can create a client")
    def test_create_client_success(
        self,
        admin_client_services: AdminClientServices,
        admin_token: str,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        unique_email = f"client_{int(time.time())}@gym.com"

        payload = {
            "name": "QA Test Client",
            "email": unique_email,
            "phone": "9800000010",
        }

        with allure.step("Send POST /api/admin/clients with valid admin token"):
            response = admin_client_services.create_client(payload=payload, headers=headers)

        with allure.step("Verify status code is 201 (or 200) and inspect response body"):
            body = response.json()
            print(f"\n[TC_AdminClient_01] Status: {response.status} | Body: {body}")
            assert response.status in (200, 201), f"Expected 200/201, got {response.status}"

    # --- TS_AdminClient_02: Validation, Duplicate & Missing Token ---
    @allure.title("TC_AdminClient_02: Reject duplicate client email")
    def test_create_client_duplicate_email(
        self,
        admin_client_services: AdminClientServices,
        admin_token: str
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {
            "name": "Duplicate Test Client",
            "email": f"dup_client_{int(time.time())}@gym.com",
            "phone": "9800000011"
        }

        with allure.step("Create Client first time"):
            first_res = admin_client_services.create_client(payload=payload,headers=headers)
            assert first_res.status in (200,201), (
                f"Stepup failed: {first_res.status} {first_res.text()}"
            )

        with allure.step("Send same email again and expect 400 or 409"):
            second_res = admin_client_services.create_client(payload=payload,headers=headers)
            print(f"\n[TC_AdminClient_02] Status: {second_res.status} | Body: {second_res.text()}")
            assert second_res.status in (400, 409), f"Expected 400/409, got {second_res.status}"


    @allure.title("TS_AdminClient_02: Reject missing or invalid client data")
    @pytest.mark.parametrize(
        "tc_id,payload,expected_status",
        [
            ("TC_AdminClient_03", {}, (400, 422)),
            ("TC_AdminClient_04", {"name": "No Email"}, (400, 422)),
            pytest.param("TC_AdminClient_05",{"name": "Bad Email", "email": "not-an-email"},(400, 422),marks=pytest.mark.xfail(
            reason="Known bug: API accepts invalid email format instead of returning 400/422"
    ),
),
        ],
    )
    def test_create_client_invalid_data(    
        self,
        admin_client_services: AdminClientServices,
        admin_token: str,
        tc_id: str,
        payload: dict,
        expected_status: tuple
    ):
        headers = {"Authorization":f"Bearer {admin_token}"}
        with allure.step(f"{tc_id}: SEND POST /api/admin/clients with {payload}"):
            response = admin_client_services.create_client(payload=payload,headers=headers)
            print(f"\n[{tc_id}] Status: {response.status} | Body: {response.text()}")
            assert response.status in expected_status, (
                f"{tc_id} expected {expected_status}, got {response.status}"
            )
    @allure.title("TC_AdminClient_06: Reject creating client without token")
    def test_create_client_no_token(self,admin_client_services:AdminClientServices):
        payload = {
            "name": "Unauthorized Client",
            "email": f"unauth_client_{int(time.time())}@gym.com",
            "phone": "9843556670"
        }
        with allure.step("SEND POST /api/admin/clients without Authorization header"):
            response = admin_client_services.create_client(payload=payload,headers=None)
            print(f"\n[TC_AdminClient_06] Status: {response.status} | Body: {response.text()}")
            assert response.status in (401, 403), f"Expected 401/403, got {response.status}"

    @allure.title("TC_AdminClient_07: List all clients")
    def test_get_clients_sucess(
        self,
        admin_client_services: AdminClientServices,
        admin_token: str
    ):
        headers = {"Authorization":f"Bearer {admin_token}"}
        with allure.step("SEND GET /api/admin/clients with valid admin token"):
            response = admin_client_services.get_clients(headers=headers)
            body = response.json()
            print(f"\n[TC_AdminClient_07] Status: {response.status} | Body: {body}")
            assert response.status == 200, f"Expected 200,got {response.status}"


    @allure.title("TC_AdminClient_08 & 09: Update existing client and reject invalid ID")
    def test_update_client_and_invalid_id(
        self,
        admin_client_services: AdminClientServices,
        admin_token: str
    ):
        headers = {"Authorization":f"Bearer {admin_token}"}
        payload = {
            "name": "Update Target Client",
            "email": f"upd_client_{int(time.time())}@gym.com",
            "phone": "9800000013",
        }

        create_res = admin_client_services.create_client(payload=payload,headers=headers)
        assert create_res.status in (200,201), (
            f"Setup failed: {create_res.status} {create_res.text()}"
        )
        user_id = _extract_user_id(create_res.json())
        assert user_id is not None, f"Could not find client ID in response: {create_res.text()}"

        update_payload = {"name":"Update Client Name", "phone": "9874468306" }
        with allure.step(f"TC_AdminClient_08: Update client {user_id}"):
            upd_res = admin_client_services.update_client(user_id,payload=update_payload,headers=headers)
            print(f"\n[TC_AdminClient_08] Status: {upd_res.status} | Body:{upd_res.text()}")
            assert upd_res.status == 200, f"Expected 200, get {upd_res.status}"

        with allure.step("TC_AdminClient_09: Update non-existing client ID"):
            bad_res = admin_client_services.update_client("99999999", update_payload, headers=headers)
            print(f"\n[TC_AdminClient_09] Status: {bad_res.status} | Body: {bad_res.text()}")
            assert bad_res.status in (400, 404), f"Expected 400/404, got {bad_res.status}"

    # --- TS_AdminClient_04: Assign Trainer to Client ---
    @allure.title("TC_AdminClient_10 & 11: Assign trainer to client and reject invalid IDs")
    @pytest.mark.skip(reason="Deferred: POST /api/admin/assign-trainer returned 404, revisiting later")
    def test_assign_trainer_and_invalid_ids(
        self,
        admin_client_services: AdminClientServices,
        admin_trainer_services: AdminTrainerServices,
        admin_token: str,
    ):
        headers = {"Authorization":f"Bearer {admin_token}"}
        ts = int(time.time())

        client_res = admin_client_services.create_client(
            payload={
                "name": "Assign Target Client",
                "email": f"assign_client_{ts}@gym.com",
                "phone": "9800000014",
            },
            headers=headers,
        )
        assert client_res.status in (200,201), f"Client setup failed: {client_res.text()}"
        client_id = _extract_user_id(client_res.json())

        trainer_res = admin_trainer_services.create_trainer(
            payload={
                "name": "Assign Target Trainer",
                "email": f"assign_trainer_{ts}@gym.com",
                "phone": "9800000015",
                "specialization": "General Fitness",
            },
            headers=headers,
        )
        assert trainer_res.status in (200, 201), f"Trainer setup failed: {trainer_res.text()}"
        trainer_id = _extract_user_id(trainer_res.json())

        with allure.step(f"TC_AdminClient_10: Assign trainer {trainer_id} to client {client_id}"):
            assign_payload = {"client_id": client_id, "trainer_id": trainer_id}
            res = admin_client_services.assign_trainer(payload=assign_payload, headers=headers)
            print(f"\n[TC_AdminClient_10] Status: {res.status} | Body: {res.text()}")
            assert res.status in (200, 201), f"Expected 200/201, got {res.status}"

        with allure.step("TC_AdminClient_11: Reject assigning with non-existent IDs"):
            bad_res = admin_client_services.assign_trainer(
                payload={"client_id": 99999999, "trainer_id": 99999999},
                headers=headers,
            )
            print(f"\n[TC_AdminClient_11] Status: {bad_res.status} | Body: {bad_res.text()}")
            assert bad_res.status in (400, 404), f"Expected 400/404, got {bad_res.status}"

    # --- TS_AdminClient_05: Delete Client ---
    @allure.title("TC_AdminClient_12 & 13: Delete existing client and reject invalid ID")
    def test_delete_client_and_invalid_id(
        self,
        admin_client_services: AdminClientServices,
        admin_token: str,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        create_res = admin_client_services.create_client(
            payload={
                "name": "Delete Target Client",
                "email": f"del_client_{int(time.time())}@gym.com",
                "phone": "9800000016",
            },
            headers=headers,
        )
        assert create_res.status in (200, 201), (
            f"Setup failed: {create_res.status} {create_res.text()}"
        )
        user_id = _extract_user_id(create_res.json())
        assert user_id is not None, f"Could not find client ID in response: {create_res.text()}"

        with allure.step(f"TC_AdminClient_12: Delete client {user_id}"):
            del_res = admin_client_services.delete_client(user_id, headers=headers)
            print(f"\n[TC_AdminClient_12] Status: {del_res.status} | Body: {del_res.text()}")
            assert del_res.status in (200, 204), f"Expected 200/204, got {del_res.status}"

        with allure.step("TC_AdminClient_13: Delete non-existent client ID"):
            bad_res = admin_client_services.delete_client("99999999", headers=headers)
            print(f"\n[TC_AdminClient_13] Status: {bad_res.status} | Body: {bad_res.text()}")
            assert bad_res.status in (400, 404), f"Expected 400/404, got {bad_res.status}"