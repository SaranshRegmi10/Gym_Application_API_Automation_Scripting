import pytest
import allure
from services.auth_services import AuthService


@allure.epic("Batch 1 - Health & Auth Core")
@allure.feature("TS_Profile_01 & TS_Profile_02 - Profile")
class TestProfile:

    # --- TS_Profile_01: Valid Token ---
    @allure.title("TC_Profile_01: Verify profile is returned for authenticated admin")
    def test_get_profile_success(self, auth_services: AuthService, admin_token: str):
        headers = {"Authorization": f"Bearer {admin_token}"}

        with allure.step("Send GET /api/auth/profile with valid Bearer token"):
            response = auth_services.get_profile(headers=headers)

        with allure.step("Verify status 200 and profile data returned"):
            body = response.json()
            print("\n[TC_Profile_01] Profile JSON:", body)
            assert response.status == 200, f"Expected 200, got {response.status}"

    # --- TS_Profile_02: Protected Route (Missing / Invalid Tokens) ---
    @allure.title("TS_Profile_02: Verify profile rejects missing or invalid tokens")
    @pytest.mark.parametrize(
        "tc_id, headers",
        [
            ("TC_Profile_02", None),                                           # No Authorization header
            ("TC_Profile_03", {"Authorization": "Bearer invalid_token_123"}),  # Fake/invalid token
            ("TC_Profile_04", {"Authorization": "Bearer "}),                   # Empty Bearer token
            ("TC_Profile_05", {"Authorization": "invalid_format_no_bearer"}),  # Missing 'Bearer ' prefix
        ],
    )
    def test_get_profile_unauthorized(self, auth_services: AuthService, tc_id, headers):
        with allure.step(f"{tc_id}: Send GET /api/auth/profile with headers={headers}"):
            response = auth_services.get_profile(headers=headers)

        with allure.step("Verify request is rejected with 401 (or 403)"):
            print(f"\n[{tc_id}] Status: {response.status} | Body: {response.text()}")
            assert response.status in (401, 403), f"{tc_id} expected 401/403, got {response.status}"