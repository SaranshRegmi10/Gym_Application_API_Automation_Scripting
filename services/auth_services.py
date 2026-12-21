from typing import Any,Dict,Optional
from playwright.sync_api import APIResponse
from client.api_client import APIClient

class AuthService:
    """Handles all API calls to /api/auth/* endpoints"""

    def __init__(self,api_client:APIClient):
        self.client = api_client
        self.login_endpoint = "/api/auth/login"
        self.profile_endpoint = "/api/auth/profile"

    def login(self,payload:Dict[str,Any])->APIResponse:
        """Send Post /api/auth/login with the given JSON body"""
        return self.client.post(
            self.login_endpoint,data=payload
        )

    def get_profile(self,headers:Optional[Dict[str,str]]=None)->APIResponse:
        """Sends GET /api/auth/profile with optional Authorization headers."""
        return self.client.get(self.profile_endpoint,headers=headers)