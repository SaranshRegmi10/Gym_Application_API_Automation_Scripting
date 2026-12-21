import time
import allure
from services.admin_client_services import AdminClientServices
from services.admin_trainer_services import AdminTrainerServices
from services.auth_profile_services import AuthProfileServices


def _extract_temp_password(body: dict):
    data = body.get("trainer") or body.get("client") or body.get("data") or body
    return (
        body.get("temporary_password")
        or body.get("temp_password")
        or body.get("tempPassword")
        or body.get("password")
        or data.get("temporary_password")
        or data.get("temp_password")
        or data.get("tempPassword")
    )


def _extract_token(body: dict):
    return body.get("token") or body.get("access_token") or (body.get("data") or {}).get("token")


def _create_trainer_and_login(admin_trainer_services, auth_profile_services, admin_token):
    email = f"flow_trainer_{int(time.time() * 1000)}@gym.com"
    res = admin_trainer_services.create_trainer(
        payload={
            "name": "Flow Test Trainer",
            "email": email,
            "phone": "9800000031",
            "specialization": "Cardio",
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status in (200, 201), f"Trainer setup failed: {res.text()}"
    temp_pwd = _extract_temp_password(res.json())
    assert temp_pwd, f"No temporary password in trainer response: {res.text()}"
    login_res = auth_profile_services.login(email, temp_pwd)
    assert login_res.status == 200, f"Trainer login failed: {login_res.text()}"
    return email, temp_pwd, _extract_token(login_res.json())


def _create_client_and_login(admin_client_services, auth_profile_services, admin_token):
    email = f"flow_client_{int(time.time() * 1000)}@gym.com"
    res = admin_client_services.create_client(
        payload={
            "name": "Flow Test Client",
            "email": email,
            "phone": "9800000032",
        },
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert res.status in (200, 201), f"Client setup failed: {res.text()}"
    temp_pwd = _extract_temp_password(res.json())
    assert temp_pwd, f"No temporary password in client response: {res.text()}"
    login_res = auth_profile_services.login(email, temp_pwd)
    assert login_res.status == 200, f"Client login failed: {login_res.text()}"
    return email, temp_pwd, _extract_token(login_res.json())


@allure.epic("Batch 3 - Auth Flows & Profile Management")
class TestAuthProfileFlows:

    @allure.title("TC_Login_09 & 10: Trainer and client can log in with temporary password")
    def test_temp_password_login(
        self,
        admin_trainer_services: AdminTrainerServices,
        admin_client_services: AdminClientServices,
        auth_profile_services: AuthProfileServices,
        admin_token: str,
    ):
        _, _, trainer_token = _create_trainer_and_login(
            admin_trainer_services, auth_profile_services, admin_token
        )
        assert trainer_token, "Trainer token missing"

        _, _, client_token = _create_client_and_login(
            admin_client_services, auth_profile_services, admin_token
        )
        assert client_token, "Client token missing"

    @allure.title("TC_ChangePwd_01 to 03: Reject wrong current pwd, missing field, and no token")
    def test_change_password_validation(
        self,
        admin_trainer_services: AdminTrainerServices,
        auth_profile_services: AuthProfileServices,
        admin_token: str,
    ):
        _, _, token = _create_trainer_and_login(
            admin_trainer_services, auth_profile_services, admin_token
        )
        headers = {"Authorization": f"Bearer {token}"}

        r1 = auth_profile_services.change_password(
            {"current_password": "WrongPassword!", "new_password": "NewPass@123"},
            headers=headers,
        )
        print(f"\n[TC_ChangePwd_01] Status: {r1.status} | Body: {r1.text()}")
        assert r1.status in (400, 401), f"Expected 400/401, got {r1.status}"

        r2 = auth_profile_services.change_password({"current_password": "only"}, headers=headers)
        print(f"\n[TC_ChangePwd_02] Status: {r2.status} | Body: {r2.text()}")
        assert r2.status in (400, 422), f"Expected 400/422, got {r2.status}"

        r3 = auth_profile_services.change_password(
            {"current_password": "any", "new_password": "NewPass@123"},
            headers=None,
        )
        print(f"\n[TC_ChangePwd_03] Status: {r3.status} | Body: {r3.text()}")
        assert r3.status in (401, 403), f"Expected 401/403, got {r3.status}"

    @allure.title("TC_ChangePwd_04 to 06: Password change takes effect (new works, old fails)")
    def test_change_password_success_and_effect(
        self,
        admin_trainer_services: AdminTrainerServices,
        auth_profile_services: AuthProfileServices,
        admin_token: str,
    ):
        email, old_pwd, token = _create_trainer_and_login(
            admin_trainer_services, auth_profile_services, admin_token
        )
        new_pwd = "NewPass@123!"

        r_change = auth_profile_services.change_password(
            {"current_password": old_pwd, "new_password": new_pwd},
            headers={"Authorization": f"Bearer {token}"},
        )
        print(f"\n[TC_ChangePwd_04] Status: {r_change.status} | Body: {r_change.text()}")
        assert r_change.status == 200, f"Expected 200, got {r_change.status}"

        r_new = auth_profile_services.login(email, new_pwd)
        print(f"\n[TC_ChangePwd_05] Status: {r_new.status}")
        assert r_new.status == 200, f"New password login failed: {r_new.status}"

        r_old = auth_profile_services.login(email, old_pwd)
        print(f"\n[TC_ChangePwd_06] Status: {r_old.status}")
        assert r_old.status == 401, f"Old password should fail with 401, got {r_old.status}"

    @allure.title("TC_Profile_06: Trainer can view own profile")
    def test_trainer_view_own_profile(
        self,
        admin_trainer_services: AdminTrainerServices,
        auth_profile_services: AuthProfileServices,
        admin_token: str,
    ):
        email, _, token = _create_trainer_and_login(
            admin_trainer_services, auth_profile_services, admin_token
        )
        res = auth_profile_services.get_profile(headers={"Authorization": f"Bearer {token}"})
        print(f"\n[TC_Profile_06] Status: {res.status} | Body: {res.text()}")
        assert res.status == 200, f"Expected 200, got {res.status}"
        assert email in res.text()

    @allure.title("TC_UpdateProfile_01 to 04: Trainer & client update profile and no-token rejected")
    def test_update_profile_and_no_token(
        self,
        admin_trainer_services: AdminTrainerServices,
        admin_client_services: AdminClientServices,
        auth_profile_services: AuthProfileServices,
        admin_token: str,
    ):
        _, _, t_token = _create_trainer_and_login(
            admin_trainer_services, auth_profile_services, admin_token
        )
        t_headers = {"Authorization": f"Bearer {t_token}"}
        r_t_upd = auth_profile_services.update_profile(
            {"name": "Updated Flow Trainer", "phone": "9800000091"}, headers=t_headers
        )
        print(f"\n[TC_UpdateProfile_01] Status: {r_t_upd.status} | Body: {r_t_upd.text()}")
        assert r_t_upd.status == 200, f"Expected 200, got {r_t_upd.status}"

        r_t_get = auth_profile_services.get_profile(headers=t_headers)
        assert "Updated Flow Trainer" in r_t_get.text()

        _, _, c_token = _create_client_and_login(
            admin_client_services, auth_profile_services, admin_token
        )
        c_headers = {"Authorization": f"Bearer {c_token}"}
        r_c_upd = auth_profile_services.update_profile(
            {"name": "Updated Flow Client", "phone": "9800000092"}, headers=c_headers
        )
        print(f"\n[TC_UpdateProfile_02] Status: {r_c_upd.status} | Body: {r_c_upd.text()}")
        assert r_c_upd.status == 200, f"Expected 200, got {r_c_upd.status}"

        r_c_get = auth_profile_services.get_profile(headers=c_headers)
        assert "Updated Flow Client" in r_c_get.text()

        r_unauth = auth_profile_services.update_profile({"name": "Hack"}, headers=None)
        print(f"\n[TC_UpdateProfile_03] Status: {r_unauth.status} | Body: {r_unauth.text()}")
        assert r_unauth.status in (401, 403), f"Expected 401/403, got {r_unauth.status}"