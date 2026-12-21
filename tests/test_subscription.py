"""Workbook-driven subscription API tests (TC_Subscription_01..23).

Set TEST_CLIENT_ID and TEST_TRAINER_ID in the local .env to IDs of QA
accounts created for this run. These tests create and delete QA subscriptions.
"""
import os
from datetime import date, timedelta
import allure
import pytest
from services.subscription_services import SubscriptionServices


def _auth(token):
    return {"Authorization": f"Bearer {token}"}


def _ids():
    client_id = os.getenv("TEST_CLIENT_ID")
    trainer_id = os.getenv("TEST_TRAINER_ID")
    if not client_id or not trainer_id:
        pytest.skip("Set TEST_CLIENT_ID and TEST_TRAINER_ID in .env using QA records.")
    return int(client_id), int(trainer_id)


def _dates(offset=30):
    start = date.today()
    return start.isoformat(), (start + timedelta(days=offset)).isoformat()


def _subscription_id(response):
    body = response.json()
    value = body.get("subscription_id")
    assert isinstance(value, int), f"Expected numeric subscription_id: {body}"
    return value


@allure.epic("GA-74 API TESTING")
@allure.feature("TS_Subscription_01 to TS_Subscription_08")
class TestSubscriptions:
    def test_TC_Subscription_01_create_pt_subscription(self, subscription_services, admin_token):
        client_id, trainer_id = _ids()
        start, end = _dates()
        response = subscription_services.create_subscription(
            {"client_id": client_id, "trainer_id": trainer_id, "start_date": start, "end_date": end},
            _auth(admin_token),
        )
        assert response.status == 201, response.text()
        assert isinstance(_subscription_id(response), int)
        body = response.json()
        assert body.get("message")

    @pytest.mark.parametrize("tc_id,missing", [
        ("TC_Subscription_02", "client_id"),
        ("TC_Subscription_03", "trainer_id"),
        ("TC_Subscription_04", "start_date"),
        ("TC_Subscription_05", "end_date"),
    ])
    def test_TC_Subscription_02_to_05_required_fields(self, subscription_services, admin_token, tc_id, missing):
        client_id, trainer_id = _ids()
        start, end = _dates()
        payload = {"client_id": client_id, "trainer_id": trainer_id, "start_date": start, "end_date": end}
        payload.pop(missing)
        response = subscription_services.create_subscription(payload, _auth(admin_token))
        assert response.status == 400, f"{tc_id}: {response.status} {response.text()}"

    def test_TC_Subscription_06_end_before_start_rejected(self, subscription_services, admin_token):
        client_id, trainer_id = _ids()
        start, end = _dates(-1)
        response = subscription_services.create_subscription(
            {"client_id": client_id, "trainer_id": trainer_id, "start_date": start, "end_date": end},
            _auth(admin_token),
        )
        assert response.status == 400, response.text()

    def test_TC_Subscription_07_invalid_date_format_rejected(self, subscription_services, admin_token):
        client_id, trainer_id = _ids()
        response = subscription_services.create_subscription(
            {"client_id": client_id, "trainer_id": trainer_id, "start_date": "21-12-2026", "end_date": "not-a-date"},
            _auth(admin_token),
        )
        assert response.status == 400, response.text()

    def test_TC_Subscription_08_unknown_client_and_trainer_rejected(self, subscription_services, admin_token):
        start, end = _dates()
        response = subscription_services.create_subscription(
            {"client_id": 999999999, "trainer_id": 999999999, "start_date": start, "end_date": end},
            _auth(admin_token),
        )
        assert response.status in (400, 404), response.text()

    def test_TC_Subscription_09_create_without_token_rejected(self, subscription_services):
        client_id, trainer_id = _ids()
        start, end = _dates()
        response = subscription_services.create_subscription(
            {"client_id": client_id, "trainer_id": trainer_id, "start_date": start, "end_date": end}
        )
        assert response.status in (401, 403), response.text()

    def test_TC_Subscription_10_client_upgraded_and_trainer_assigned(self, subscription_services, api_client, admin_token):
        client_id, trainer_id = _ids()
        start, end = _dates()
        created = subscription_services.create_subscription(
            {"client_id": client_id, "trainer_id": trainer_id, "start_date": start, "end_date": end},
            _auth(admin_token),
        )
        assert created.status == 201, created.text()
        response = api_client.get("/api/admin/clients", headers=_auth(admin_token))
        assert response.status == 200, response.text()
        body = response.json()
        rows = body if isinstance(body, list) else body.get("clients", body.get("data", []))
        client = next((row for row in rows if row.get("user_id", row.get("id")) == client_id), None)
        assert client is not None, f"Client {client_id} not found in admin client list"
        assert client.get("membership_type") == "gold"
        assert client.get("trainer_id") == trainer_id

    def test_TC_Subscription_11_list_subscriptions(self, subscription_services, admin_token):
        response = subscription_services.get_subscriptions(_auth(admin_token))
        assert response.status == 200, response.text()
        assert isinstance(response.json(), (dict, list))

    def test_TC_Subscription_12_list_without_token_rejected(self, subscription_services):
        response = subscription_services.get_subscriptions()
        assert response.status in (401, 403), response.text()

    def test_TC_Subscription_13_extend_end_date(self, subscription_services, admin_token):
        client_id, trainer_id = _ids()
        start, end = _dates()
        created = subscription_services.create_subscription(
            {"client_id": client_id, "trainer_id": trainer_id, "start_date": start, "end_date": end},
            _auth(admin_token),
        )
        assert created.status == 201, created.text()
        sub_id = _subscription_id(created)
        new_end = (date.today() + timedelta(days=60)).isoformat()
        updated = subscription_services.update_subscription(sub_id, {"end_date": new_end}, _auth(admin_token))
        assert updated.status == 200, updated.text()
        assert updated.json().get("message")

    def test_TC_Subscription_14_and_15_set_expired_and_verify(self, subscription_services, admin_token):
        client_id, trainer_id = _ids()
        start, end = _dates()
        created = subscription_services.create_subscription(
            {"client_id": client_id, "trainer_id": trainer_id, "start_date": start, "end_date": end},
            _auth(admin_token),
        )
        assert created.status == 201, created.text()
        sub_id = _subscription_id(created)
        updated = subscription_services.update_subscription(sub_id, {"status": "expired"}, _auth(admin_token))
        assert updated.status == 200, updated.text()
        listing = subscription_services.get_subscriptions(_auth(admin_token))
        assert listing.status == 200, listing.text()
        assert str(sub_id) in listing.text()
        assert "expired" in listing.text().lower()

    def test_TC_Subscription_16_invalid_status_rejected(self, subscription_services, admin_token):
        client_id, trainer_id = _ids()
        start, end = _dates()
        created = subscription_services.create_subscription(
            {"client_id": client_id, "trainer_id": trainer_id, "start_date": start, "end_date": end},
            _auth(admin_token),
        )
        assert created.status == 201, created.text()
        sub_id = _subscription_id(created)
        response = subscription_services.update_subscription(sub_id, {"status": "paused"}, _auth(admin_token))
        assert response.status == 400, response.text()

    def test_TC_Subscription_17_unknown_subscription_rejected(self, subscription_services, admin_token):
        response = subscription_services.update_subscription(999999999, {"status": "expired"}, _auth(admin_token))
        assert response.status in (400, 404), response.text()

    def test_TC_Subscription_18_update_without_token_rejected(self, subscription_services):
        response = subscription_services.update_subscription(1, {"status": "expired"})
        assert response.status in (401, 403), response.text()

    def test_TC_Subscription_19_and_20_past_due_subscription_auto_expires(self, subscription_services, admin_token):
        client_id, trainer_id = _ids()
        past_start = (date.today() - timedelta(days=10)).isoformat()
        past_end = (date.today() - timedelta(days=1)).isoformat()
        created = subscription_services.create_subscription(
            {"client_id": client_id, "trainer_id": trainer_id, "start_date": past_start, "end_date": past_end},
            _auth(admin_token),
        )
        assert created.status == 201, created.text()
        sub_id = _subscription_id(created)
        listing = subscription_services.get_subscriptions(_auth(admin_token))
        assert listing.status == 200, listing.text()
        assert str(sub_id) in listing.text()
        assert "expired" in listing.text().lower()

    def test_TC_Subscription_21_delete_subscription(self, subscription_services, admin_token):
        client_id, trainer_id = _ids()
        start, end = _dates()
        created = subscription_services.create_subscription(
            {"client_id": client_id, "trainer_id": trainer_id, "start_date": start, "end_date": end},
            _auth(admin_token),
        )
        assert created.status == 201, created.text()
        sub_id = _subscription_id(created)
        deleted = subscription_services.delete_subscription(sub_id, _auth(admin_token))
        assert deleted.status in (200, 204), deleted.text()

    def test_TC_Subscription_22_delete_same_subscription_again(self, subscription_services, admin_token):
        client_id, trainer_id = _ids()
        start, end = _dates()
        created = subscription_services.create_subscription(
            {"client_id": client_id, "trainer_id": trainer_id, "start_date": start, "end_date": end},
            _auth(admin_token),
        )
        assert created.status == 201, created.text()
        sub_id = _subscription_id(created)
        first_delete = subscription_services.delete_subscription(sub_id, _auth(admin_token))
        assert first_delete.status in (200, 204), first_delete.text()
        second_delete = subscription_services.delete_subscription(sub_id, _auth(admin_token))
        assert second_delete.status in (400, 404), second_delete.text()

    def test_TC_Subscription_23_delete_past_dated_subscription(self, subscription_services, admin_token):
        client_id, trainer_id = _ids()
        start = (date.today() - timedelta(days=10)).isoformat()
        end = (date.today() - timedelta(days=1)).isoformat()
        created = subscription_services.create_subscription(
            {"client_id": client_id, "trainer_id": trainer_id, "start_date": start, "end_date": end},
            _auth(admin_token),
        )
        assert created.status == 201, created.text()
        sub_id = _subscription_id(created)
        deleted = subscription_services.delete_subscription(sub_id, _auth(admin_token))
        assert deleted.status in (200, 204), deleted.text()
