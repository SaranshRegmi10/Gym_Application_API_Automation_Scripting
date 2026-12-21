from typing import Dict,Optional
from playwright.sync_api import APIResponse
from client.api_client import APIClient

class AdmiDashboardServices:
    """Handles API calls to /api/admin/dashboard"""

    def __init__(self,api_client:APIClient):
        self.client = api_client
        self.endpoint = "/api/admin/dashboard"

    def get_dashboard(
            self,
            headers: Optional[Dict[str,str]] = None,
    ) -> APIResponse:
        return self.client.get(self.endpoint,headers=headers)