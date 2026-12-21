import time
import allure
from client.api_client import APIClient
from services.admin_dashboard_services import AdmiDashboardServices
from services.admin_client_services import AdminClientServices
from services.admin_trainer_services import AdminTrainerServices

def _extract_temp_password(body:dict):
    data = body.get("trainer") or body.get("client") or body.get("data") or body
    return(
        body.get("temporary_password")
        or body.get("temp_password")
        or body.get("tempPassword")
        or body.get("password")
        or data.get("temporary_password")
        or data.get("temp_password")
        or data.get("tempPassword")
    )

def _login_and_get_token(api_client:APIClient,email:str,password:str) -> str:
    res = api_client.post(
        "/api/auth/login",
        data={"email":email,"password":password},
    )
    assert res.status == 200, f"Login failed for {email}: {res.status} {res.text()}"
    body = res.json()
    token = body.get("token") or body.get("access_token") or (body.get("data") or {}).get("token")
    assert token, f"No token in login response for {email}: {body}"
    return token

@allure.epic("Batch-2 : Admin Dashboard and Role Authorization")
@allure.feature("TS_AdminDashboard_01 and TS_AdminAuth_01")

class TestAdminDashboardAndAuth:

    @allure.title("TC_AdminDash_01: Admin can view dashboard")
    def test_admin_dashboard_sucesss(
        self,
        admin_dashboard_services:AdmiDashboardServices,
        admin_token: str
    ):
        headers = {"Authorization":f"Bearer {admin_token}"}
        with allure.step("SEND GET /api/admin/dashboard with valid admin token"):
            res = admin_dashboard_services.get_dashboard(headers=headers)
            print(f"\n[TC_AdminDash_01] Status: {res.status} | Body: {res.text()}")
            assert res.status == 200, f"Expected 200, got {res.status}"

    @allure.title("TC_AdminDash_02: Dashboard is rejected without a token")
    def test_admin_dashboard_no_token(
        self,
        admin_dashboard_services: AdmiDashboardServices,
    ):
        with allure.step("Send GET /api/admin/dashboard without Authorization header"):
            res = admin_dashboard_services.get_dashboard(headers=None)
            print(f"\n[TC_AdminDash_02] Status: {res.status} | Body: {res.text()}")
            assert res.status in (401, 403), f"Expected 401/403, got {res.status}"

    @allure.title("TC_AdminAuth_01: Trainer token cannot access admin endpoints")
    def test_trainer_cannot_access_admin_endpoints(
        self,
        api_client: APIClient,
        admin_trainer_services: AdminTrainerServices,
        admin_dashboard_services: AdmiDashboardServices,
        admin_token: str,
    ):
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        email = f"rbac_trainer_{int(time.time())}@gym.com"
        create_res = admin_trainer_services.create_trainer(
            payload={
                "name": "RBAC Test Trainer",
                "email": email,
                "phone": "9800000021",
                "specialization": "Strength",
            },
            headers=admin_headers,
        )
        assert create_res.status in (200, 201), f"Trainer setup failed: {create_res.text()}"
        body = create_res.json()
        temp_pwd = _extract_temp_password(body)
        assert temp_pwd, f"Could not find temporary password in response: {body}"

        trainer_token = _login_and_get_token(api_client, email, temp_pwd)
        trainer_headers = {"Authorization": f"Bearer {trainer_token}"}

        with allure.step("Send GET /api/admin/dashboard with trainer token"):
            res = admin_dashboard_services.get_dashboard(headers=trainer_headers)
            print(f"\n[TC_AdminAuth_01] Status: {res.status} | Body: {res.text()}")
            assert res.status in (401, 403), f"Expected 401/403, got {res.status}"

    @allure.title("TC_AdminAuth_02: Client token cannot access admin endpoints")
    def test_client_cannot_access_admin_endpoints(
        self,
        api_client: APIClient,
        admin_client_services: AdminClientServices,
        admin_dashboard_services: AdmiDashboardServices,
        admin_token: str,
    ):
        admin_headers = {"Authorization": f"Bearer {admin_token}"}
        email = f"rbac_client_{int(time.time())}@gym.com"
        create_res = admin_client_services.create_client(
            payload={
                "name": "RBAC Test Client",
                "email": email,
                "phone": "9800000022",
            },
            headers=admin_headers,
        )
        assert create_res.status in (200, 201), f"Client setup failed: {create_res.text()}"
        body = create_res.json()
        temp_pwd = _extract_temp_password(body)
        assert temp_pwd, f"Could not find temporary password in response: {body}"

        client_token = _login_and_get_token(api_client, email, temp_pwd)
        client_headers = {"Authorization": f"Bearer {client_token}"}

        with allure.step("Send GET /api/admin/dashboard with client token"):
            res = admin_dashboard_services.get_dashboard(headers=client_headers)
            print(f"\n[TC_AdminAuth_02] Status: {res.status} | Body: {res.text()}")
            assert res.status in (401, 403), f"Expected 401/403, got {res.status}"