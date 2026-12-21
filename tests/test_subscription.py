import time
import allure
import pytest
from services.subscription_services import SubscriptionServices


def _extract_subscription_id(body: dict):
    data = body.get("subscription") or body.get("plan") or body.get("data") or body
    return data.get("subscription_id") or data.get("plan_id") or data.get("id")


@allure.epic("Batch 4 - Subscription Management")
class TestSubscriptions:

    @allure.title("TC_Subscription_01: Admin can create a subscription plan")
    def test_create_subscription_success(
        self,
        subscription_services: SubscriptionServices,
        admin_token: str,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        payload = {
            "name": f"QA Plan {int(time.time())}",
            "price": 1500,
            "duration_days": 30,
        }
        res = subscription_services.create_subscription(payload=payload, headers=headers)
        print(f"\n[TC_Subscription_01] Status: {res.status} | Body: {res.text()}")
        assert res.status in (200, 201), f"Expected 200/201, got {res.status}"

    @allure.title("TC_Subscription_02 to 05: Validation and token protection")
    @pytest.mark.parametrize(
        "tc_id, payload, use_token, bad_token, expected",
        [
            ("TC_Subscription_02", {}, True, False, (400, 422)),
            ("TC_Subscription_03", {"name": "Missing Price"}, True, False, (400, 422)),
            ("TC_Subscription_04", {"name": "No Token", "price": 1000, "duration_days": 30}, False, False, (401, 403)),
            ("TC_Subscription_05", {"name": "Bad Token", "price": 1000, "duration_days": 30}, False, True, (401, 403)),
        ],
    )
    def test_create_subscription_negative(
        self,
        subscription_services: SubscriptionServices,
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

        res = subscription_services.create_subscription(payload=payload, headers=headers)
        print(f"\n[{tc_id}] Status: {res.status} | Body: {res.text()}")
        assert res.status in expected, f"{tc_id} expected {expected}, got {res.status}"

    @allure.title("TC_Subscription_06: List subscriptions")
    def test_list_subscriptions(
        self,
        subscription_services: SubscriptionServices,
        admin_token: str,
    ):
        res = subscription_services.get_subscriptions(
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        print(f"\n[TC_Subscription_06] Status: {res.status} | Body: {res.text()}")
        assert res.status == 200, f"Expected 200, got {res.status}"

    @allure.title("TC_Subscription_07 to 09: Update subscription and reject invalid ID")
    def test_update_subscription(
        self,
        subscription_services: SubscriptionServices,
        admin_token: str,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        create_res = subscription_services.create_subscription(
            payload={
                "name": f"UpdPlan_{int(time.time())}",
                "price": 1200,
                "duration_days": 30,
            },
            headers=headers,
        )
        assert create_res.status in (200, 201), f"Setup failed: {create_res.text()}"
        sub_id = _extract_subscription_id(create_res.json())
        assert sub_id is not None, f"No subscription ID in response: {create_res.text()}"

        updated_name = f"UpdatedPlan_{int(time.time())}"
        upd_res = subscription_services.update_subscription(
            sub_id, {"name": updated_name, "price": 2000, "duration_days": 60}, headers=headers
        )
        print(f"\n[TC_Subscription_07] Status: {upd_res.status} | Body: {upd_res.text()}")
        assert upd_res.status == 200, f"Expected 200, got {upd_res.status}"

        list_res = subscription_services.get_subscriptions(headers=headers)
        assert updated_name in list_res.text(), "Updated subscription not found in GET list"

        bad_id = subscription_services.update_subscription(
            "99999999", {"name": "Ghost"}, headers=headers
        )
        print(f"\n[TC_Subscription_09] Status: {bad_id.status} | Body: {bad_id.text()}")
        assert bad_id.status in (400, 404), f"Expected 400/404, got {bad_id.status}"

    @allure.title("TC_Subscription_10 to 11: Delete subscription and reject invalid ID")
    def test_delete_subscription(
        self,
        subscription_services: SubscriptionServices,
        admin_token: str,
    ):
        headers = {"Authorization": f"Bearer {admin_token}"}
        name = f"DelPlan_{int(time.time())}"
        create_res = subscription_services.create_subscription(
            payload={"name": name, "price": 999, "duration_days": 15},
            headers=headers,
        )
        assert create_res.status in (200, 201), f"Setup failed: {create_res.text()}"
        sub_id = _extract_subscription_id(create_res.json())
        assert sub_id is not None, f"No subscription ID in response: {create_res.text()}"

        del_res = subscription_services.delete_subscription(sub_id, headers=headers)
        print(f"\n[TC_Subscription_10] Status: {del_res.status} | Body: {del_res.text()}")
        assert del_res.status in (200, 204), f"Expected 200/204, got {del_res.status}"

        bad_del = subscription_services.delete_subscription("99999999", headers=headers)
        print(f"\n[TC_Subscription_11] Status: {bad_del.status} | Body: {bad_del.text()}")
        assert bad_del.status in (400, 404), f"Expected 400/404, got {bad_del.status}"