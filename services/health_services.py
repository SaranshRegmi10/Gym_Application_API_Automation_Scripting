from playwright.sync_api import APIResponse
from client.api_client import APIClient

class HealthServices:
    """Handles all API calls to /api/headth"""

    def __init__(self, api_client: APIClient):
        self.client = api_client
        self.endpoint = "api/health"

    def check_health(self) -> APIResponse:
        """Sends GET /api/health to verify server availability"""
        return self.client.get(self.endpoint)

    def post_health_unsupported(self) -> APIResponse:
        """Sends POST /api/health to verify server response to unsupported methods"""
        return self.client.post(self.endpoint)