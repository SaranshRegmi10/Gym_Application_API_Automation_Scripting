import os
import allure
import pytest
from services.auth_services import AuthService


@allure.epic("Batch-1 HEALTH and AUTH CORE")
@allure.feature("TS_Login_01 - Admin Login")

class TestLogin:
    @allure.title("TC_Login_01: Verify admin can log in with valid credentials")
    def test_admin_login_sucess(self,auth_services:AuthService):
        payload = {
            "email": os.getenv("TEST_EMAIL"),
            "password":os.getenv("TEST_PASSWORD")
        }

        with allure.step("Send POST request to /api/auth/login with valid admin credentials"):
            response = auth_services.login(payload)

        with allure.step("Verify status code is 200 and token is returned"):
            body = response.json()
            print("\nLogin Response JSON:",body)
            assert response.status == 200,f"Expected 200, got {response.status}"
            assert "token" in body, f"Expected 'token' key in response, got:{body}"


    @allure.title("TS_Login_02: Verify Login is rejected for wrong password or unknown email")
    @pytest.mark.parametrize(
        "tc_id,email,password",
        [
            ('TC_Login_02',os.getenv("TEST_EMAIL"),"WrongPassword123!"),
            ('TC_Login_06',"nonexistent_user@example.com","SomePassword123!"),
        ],
    )
    def test_login_invalid_credentials(self,auth_services:AuthService,tc_id,email,password):
        payload = {"email":email,"password":password}

        with allure.step(f"{tc_id}:Send POST /api/auth/login with invalid credentials"):
            response = auth_services.login(payload)

        with allure.step("Verify login is rejected with 401 (or 400)"):
            print(f"\n[{tc_id}] Status: {response.status} | Body: {response.text()}")
            assert response.status in (400,401), f"{tc_id} expected 400/401, got {response.status}"

    @allure.title("TS_Login_03: Verify login rejects empty and malformed inputs")
    @pytest.mark.parametrize(
        "tc_id,payload",
        [
            ("TC_Login_03", {}),                                             # Empty body
            ("TC_Login_04", {"email": os.getenv("TEST_EMAIL")}),             # Missing password
            ("TC_Login_05", {"password": os.getenv("TEST_PASSWORD")}),       # Missing email
            ("TC_Login_07", {"email": "not-an-email", "password": "abc"}),   # Malformed email
        ],
    )
    def test_login_input_validation(self,auth_services:AuthService,tc_id,payload):
        with allure.step(f"{tc_id}:Send POST /api/auth/login with payload {payload}"):
            response = auth_services.login(payload)

        with allure.step("Verify request is rejected with 400 or 401"):
            print(f"\n[{tc_id}] Status: {response.status} | Body: {response.text()}")
            assert response.status in (400,401), f"{tc_id} expected 400/401, got {response.status}"

    @allure.title("TC_Login_08: Verify login is not vulnerable to SQL injection")
    def test_login_sql_injection(self, auth_services: AuthService):
        payload = {
            "email": "' OR '1'='1",
            "password": "' OR '1'='1",
        }

        with allure.step("Send POST /api/auth/login with SQL injection payload"):
            response = auth_services.login(payload)

        with allure.step("Verify SQL injection does not log in or return a token"):
            body = response.json()
            print(f"\n[TC_Login_08] Status: {response.status} | Body: {body}")
            assert response.status in (400, 401), f"Expected 400/401, got {response.status}"
            assert "token" not in body, "Security fail: SQL injection returned a token!"