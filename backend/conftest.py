import pytest
from faker import Faker


@pytest.fixture(autouse=True, scope="session")
def _deterministic_synthetic_data():
    """Dados de teste são sempre sintéticos e reprodutíveis (pt-BR)."""
    Faker.seed(20261219)
