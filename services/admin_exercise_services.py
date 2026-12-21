from typing import Any, Dict, Optional
from playwright.sync_api import APIResponse
from client.api_client import APIClient


class AdminExerciseServices:
    """Handles CRUD API calls to /api/admin/exercises."""

    def __init__(self, api_client: APIClient):
        self.client = api_client
        self.endpoint = "/api/admin/exercises"

    def create_exercise(
        self,
        payload: Dict[str, Any],
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.post(self.endpoint, data=payload, headers=headers)

    def get_exercises(self, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.get(self.endpoint, headers=headers)

    def update_exercise(
        self,
        exercise_id: Any,
        payload: Dict[str, Any],
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.put(f"{self.endpoint}/{exercise_id}", data=payload, headers=headers)

    def delete_exercise(
        self,
        exercise_id: Any,
        headers: Optional[Dict[str, str]] = None,
    ) -> APIResponse:
        return self.client.delete(f"{self.endpoint}/{exercise_id}", headers=headers)