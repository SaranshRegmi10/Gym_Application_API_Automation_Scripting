from typing import Any,Dict,Optional
from playwright.sync_api import APIResponse
from client.api_client import APIClient

class AdminTrainerServices:
    """Handles all API calls to /api/admin/trainers endpoints"""

    def __init__(self,api_client:APIClient):
        self.client = api_client
        self.endpoint = "/api/admin/trainers"

    def create_trainer(
        self,
        payload: Dict[str, Any],
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        """Sends POST /api/admin/trainers to create a new trainer."""
        return self.client.post(self.endpoint, data=payload, headers=headers)

    def get_trainer(self,headers: Optional[Dict[str,str]]=None,)->APIResponse:
        """Send GET /api/admin/trainers to list all trainers."""
        return self.client.get(self.endpoint,headers=headers)

    def update_trainer(
            self,
            user_id:Any,
            payload: Dict[str,Any],
            headers: Optional[Dict[str, str]] = None,
    )-> APIResponse:
        """Sends PUT /api/admin/trainers/{user_id} to update a trainer"""
        return self.client.put(f"{self.endpoint}/{user_id}",data=payload,headers=headers)

    def delete_trainer(self,user_id:Any,headers:Optional[Dict[str,str]]=None,)->APIResponse:
        """Sends DELETE /api/admin/trainers/{user_id} to delete a trainer"""
        return self.client.delete(f"{self.endpoint}/{user_id}",headers=headers)