from typing import Any, Dict, Optional
from playwright.sync_api import APIResponse
from client.api_client import APIClient


class AdminClientServices:
    """Handles all API calls to /api/admin/clients and /api/admin/assign-trainer."""

    def __init__(self, api_client: APIClient):
        self.client = api_client
        self.endpoint = "/api/admin/clients"
        self.assign_endpoint = "/api/admin/assign-trainer"

    def create_client(
        self,
        payload: Dict[str, Any],
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.post(self.endpoint, data=payload, headers=headers)

    def get_clients(
        self,
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.get(self.endpoint, headers=headers)

    def update_client(
        self,
        user_id: Any,
        payload: Dict[str, Any],
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.put(f"{self.endpoint}/{user_id}", data=payload, headers=headers)

    def assign_trainer(
        self,
        payload: Dict[str, Any],
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.post(self.assign_endpoint, data=payload, headers=headers)

    def delete_client(
        self,
        user_id: Any,
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.delete(f"{self.endpoint}/{user_id}", headers=headers)