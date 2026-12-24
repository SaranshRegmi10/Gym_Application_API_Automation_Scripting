from typing import Any, Dict, Optional
from playwright.sync_api import APIResponse
from client.api_client import APIClient


class TrainerPlanServices:
    """Workout and diet plan API operations defined by the OpenAPI contract."""

    def __init__(self, api_client: APIClient):
        self.client = api_client

    def create_workout_plan(self, payload: Dict[str, Any], headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.post("/api/trainer/workout-plans", data=payload, headers=headers)

    def list_workout_plans(self, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.get("/api/trainer/workout-plans", headers=headers)

    def get_workout_plan(self, plan_id: Any, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.get(f"/api/trainer/workout-plans/{plan_id}", headers=headers)

    def update_workout_plan(self, plan_id: Any, payload: Dict[str, Any], headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.put(f"/api/trainer/workout-plans/{plan_id}", data=payload, headers=headers)

    def delete_workout_plan(self, plan_id: Any, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.delete(f"/api/trainer/workout-plans/{plan_id}", headers=headers)

    def assign_workout(self, payload: Dict[str, Any], headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.post("/api/trainer/workout-plans/assign", data=payload, headers=headers)

    def get_client_workout(self, client_id: Any, assignment_id: Any, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.get(f"/api/trainer/clients/{client_id}/workouts/{assignment_id}", headers=headers)

    def customize_client_workout(self, client_id: Any, assignment_id: Any, payload: Dict[str, Any], headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.put(f"/api/trainer/clients/{client_id}/workouts/{assignment_id}/customize", data=payload, headers=headers)

    def create_diet_plan(self, payload: Dict[str, Any], headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.post("/api/trainer/diet-plans", data=payload, headers=headers)

    def list_diet_plans(self, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.get("/api/trainer/diet-plans", headers=headers)

    def get_client_diet_plans(self, client_id: Any, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.get(f"/api/trainer/diet-plans/{client_id}", headers=headers)

    def delete_diet_plan(self, diet_id: Any, headers: Optional[Dict[str, str]] = None) -> APIResponse:
        return self.client.delete(f"/api/trainer/diet-plans/{diet_id}", headers=headers)
