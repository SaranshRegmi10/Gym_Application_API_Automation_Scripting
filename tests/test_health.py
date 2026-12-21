import allure
from tests.conftest import health_services
from services.health_services import HealthServices

@allure.feature("Batch-1:Health Check API Tests")
@allure.feature("TS_HEALTH_001: Health Check")

class TestHealth:

    @allure.title("TC_Health_01: Verify GET /api/health returns 200 OK")
    def test_health_check_success(self,health_services:HealthServices):
        with allure.step("Send GET request to /api/health"):
            response = health_services.check_health()

        with allure.step("Verify response code is 200 OK"):
            assert response.status == 200, f"Expected status code 200, but got {response.status}"

    @allure.title("TC_Health_02: Verify POST /api/health rejects unsupported method")
    def test_health_check_post_unsupported(self,health_services:HealthServices):
        with allure.step("Send POST request to /api/health"):
            response = health_services.post_health_unsupported()

        with allure.step("Verify status code is 404 Method Not Allowed"):
            assert response.status == 404, f"Expected 404, got {response.status}"