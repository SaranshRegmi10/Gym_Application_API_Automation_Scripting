import time
import allure
from services.health_services import HealthServices


@allure.epic("Batch 1 - Health and Auth Core")
@allure.feature("TS_Health_01 - Health endpoint")
class TestHealth:
    @allure.title("TC_Health_01: GET /api/health returns a healthy response")
    def test_health_check_success(self, health_services: HealthServices):
        started = time.perf_counter()
        response = health_services.check_health()
        elapsed_ms = (time.perf_counter() - started) * 1000

        assert response.status == 200, f"Expected 200, got {response.status}: {response.text()}"
        body = response.json()
        assert body.get("status") == "OK", f"Unexpected health payload: {body}"
        assert isinstance(body.get("timestamp"), str) and body["timestamp"], (
            f"Expected a non-empty ISO timestamp: {body}"
        )
        assert elapsed_ms < 1000, f"Health endpoint took {elapsed_ms:.1f} ms (limit: 1000 ms)"

    @allure.title("TC_Health_02: POST /api/health is rejected")
    def test_health_check_post_unsupported(self, health_services: HealthServices):
        response = health_services.post_health_unsupported()
        assert response.status in (404, 405), (
            f"Expected unsupported-method response 404/405, got {response.status}: {response.text()}"
        )
