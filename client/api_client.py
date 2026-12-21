from typing import Any, Dict, Optional
from playwright.sync_api import APIRequestContext, APIResponse


class APIClient:
    """Central wrapper around Playwright's APIRequestContext for all HTTP methods."""

    def __init__(self, request_context: APIRequestContext, base_url: str):
        self.request = request_context
        self.base_url = base_url.rstrip("/")

    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.request.get(f"{self.base_url}/{endpoint.lstrip('/')}", params=params, headers=headers)

    def post(self, endpoint: str, data: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.request.post(f"{self.base_url}/{endpoint.lstrip('/')}", data=data, headers=headers)

    def put(self, endpoint: str, data: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.request.put(f"{self.base_url}/{endpoint.lstrip('/')}", data=data, headers=headers)

    def patch(self, endpoint: str, data: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.request.patch(f"{self.base_url}/{endpoint.lstrip('/')}", data=data, headers=headers)

    def delete(self, endpoint: str, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.request.delete(f"{self.base_url}/{endpoint.lstrip('/')}", headers=headers)