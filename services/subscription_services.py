from typing import Any, Dict, Optional
from playwright.sync_api import APIResponse
from client.api_client import APIClient


class SubscriptionServices:
    """Handles API calls to /api/admin/subscriptions."""

    def __init__(self, api_client: APIClient):
        self.client = api_client
        self.endpoint = "/api/admin/subscriptions"

    def create_subscription(
        self,
        payload: Dict[str, Any],
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.post(self.endpoint, data=payload, headers=headers)

    def get_subscriptions(self, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.get(self.endpoint, headers=headers)

    def get_subscription_by_id(
        self,
        sub_id: Any,
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.get(f"{self.endpoint}/{sub_id}", headers=headers)

    def update_subscription(
        self,
        sub_id: Any,
        payload: Dict[str, Any],
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.put(f"{self.endpoint}/{sub_id}", data=payload, headers=headers)

    def delete_subscription(
        self,
        sub_id: Any,
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.delete(f"{self.endpoint}/{sub_id}", headers=headers)