import os
import pytest
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright,APIRequestContext
from client.api_client import APIClient
from services.health_services import HealthServices
from services.auth_services import AuthService
from services.admin_trainer_services import AdminTrainerServices
from services.admin_client_services import AdminClientServices
from services.admin_dashboard_services import AdmiDashboardServices
from services.auth_profile_services import AuthProfileServices
from services.admin_exercise_services import AdminExerciseServices
from services.subscription_services import SubscriptionServices

load_dotenv()  # Load environment variables from .env file

Base_URL = os.getenv("BASE_URL")

@pytest.fixture(scope="session")
def playwright_context():
    """Starts Playwright's HTTP engine once for the entire test session."""
    with sync_playwright() as p:
        context = p.request.new_context(
            base_url=Base_URL,
            extra_http_headers={"Content-Type": "application/json"}
        )
        yield context
        context.dispose()  # Clean up after all tests are done

@pytest.fixture(scope="session")
def api_client(playwright_context: APIRequestContext):
    """Wraps Playwright's context in our custom APIClient"""
    return APIClient(request_context=playwright_context, base_url=Base_URL)

@pytest.fixture(scope="session")
def health_services(api_client: APIClient):
    """Provides a ready-to-use HealthServices instance for tests."""
    return HealthServices(api_client=api_client)

@pytest.fixture
def auth_services(api_client:APIClient):
    """Provides a ready-to-use AuthServices helper to any test that asks for it"""
    return AuthService(api_client=api_client)

@pytest.fixture(scope="session")
def admin_token(api_client: APIClient)-> str:
    """Logs in once as Admin and returns the JWT token for protected endpoints."""
    auth_services = AuthService(api_client)
    payload = {
        'email': os.getenv("TEST_EMAIL"),
        'password': os.getenv("TEST_PASSWORD"),
    }
    response = auth_services.login(payload)
    assert response.status == 200, f"Admin Login failed in fixture! Got {response.status}:{response.text()}"
    body = response.json()
    return body["token"] 

@pytest.fixture(scope="session")
def admin_trainer_services(api_client:APIClient)-> AdminTrainerServices:
    """Provides a ready-to-use AdminTrainerService helper to any test."""
    return AdminTrainerServices(api_client=api_client)

@pytest.fixture(scope="session")
def admin_client_services(api_client:APIClient)-> AdminClientServices:
    """Provides a ready-to-use AdminClientService helper to any test"""
    return AdminClientServices(api_client=api_client)

@pytest.fixture(scope="session")
def admin_dashboard_services(api_client:APIClient)-> AdminClientServices:
    """Provides a ready-to-use AdminDashboardService helper to any test"""
    return AdmiDashboardServices(api_client)

@pytest.fixture(scope="session")
def auth_profile_services(api_client: APIClient) -> AuthProfileServices:
    return AuthProfileServices(api_client)

@pytest.fixture(scope="session")
def admin_exercise_services(api_client: APIClient) -> AdminExerciseServices:
    return AdminExerciseServices(api_client)

@pytest.fixture(scope="session")
def subscription_services(api_client: APIClient) -> SubscriptionServices:
    return SubscriptionServices(api_client)