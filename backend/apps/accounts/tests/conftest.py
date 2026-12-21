import pytest
from django.core.cache import cache
from rest_framework.test import APIClient

from .factories import SYNTHETIC_PASSWORD, UserFactory

API = "/api/v1"


class CsrfClient(APIClient):
    """Cliente que se comporta como o navegador: obtém o cookie csrftoken e envia X-CSRFToken."""

    def __init__(
        self, *args, user_agent="Mozilla/5.0 (Macintosh) Chrome/131.0 Safari/537.36", **kwargs
    ):
        super().__init__(*args, enforce_csrf_checks=True, HTTP_USER_AGENT=user_agent, **kwargs)

    def csrf(self) -> str:
        if "csrftoken" not in self.cookies:
            self.get(f"{API}/auth/providers")
        return self.cookies["csrftoken"].value

    def post_json(self, path, data=None, **extra):
        return self.post(
            f"{API}{path}", data or {}, format="json", HTTP_X_CSRFTOKEN=self.csrf(), **extra
        )

    def api_get(self, path, **extra):
        return self.get(f"{API}{path}", **extra)

    def login_as(self, user, password=SYNTHETIC_PASSWORD):
        response = self.post_json("/auth/login", {"email": user.email, "password": password})
        assert response.status_code == 200, response.content
        return response


@pytest.fixture(autouse=True)
def _clear_cache():
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def browser():
    return CsrfClient()


@pytest.fixture
def make_browser():
    return CsrfClient


@pytest.fixture
def user(db):
    return UserFactory()


@pytest.fixture
def other_user(db):
    return UserFactory()
