from typing import Any, Dict, Optional
from playwright.sync_api import APIResponse
from client.api_client import APIClient


class AuthProfileServices:
    """Handles login, change-password, and profile endpoints."""

    def __init__(self, api_client: APIClient):
        self.client = api_client

    def login(self, email: str, password: str) -> APIResponse:
        return self.client.post("/api/auth/login", data={"email": email, "password": password})

    def change_password(
        self,
        payload: Dict[str, Any],
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.post("/api/auth/change-password", data=payload, headers=headers)

    def get_profile(self, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.get("/api/auth/profile", headers=headers)

    def update_profile(
        self,
        payload: Dict[str, Any],
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.put("/api/auth/profile", data=payload, headers=headers)