import pytest
from django.core.cache import cache
from faker import Faker

from apps.core.testing import CsrfClient


@pytest.fixture(autouse=True, scope="session")
def _deterministic_synthetic_data():
    """Dados de teste são sempre sintéticos e reprodutíveis (pt-BR)."""
    Faker.seed(20261219)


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
    from apps.accounts.tests.factories import UserFactory

    return UserFactory()


@pytest.fixture
def other_user(db):
    from apps.accounts.tests.factories import UserFactory

    return UserFactory()


@pytest.fixture
def owner(user, browser):
    """Titular verificado e autenticado no `browser`."""
    browser.login_as(user)
    return user


@pytest.fixture
def intruder(other_user, make_browser):
    """Segunda conta verificada, autenticada num navegador separado (isolamento A/B)."""
    client = make_browser()
    client.login_as(other_user)
    return client
