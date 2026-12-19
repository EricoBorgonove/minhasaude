"""Dados sintéticos: o comando seed_dev só roda em desenvolvimento."""

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError


def test_seed_dev_refuses_outside_debug(settings):
    settings.DEBUG = False
    with pytest.raises(CommandError, match="desenvolvimento"):
        call_command("seed_dev")


@pytest.mark.django_db
def test_seed_dev_runs_registered_seeders_in_debug(settings, monkeypatch):
    settings.DEBUG = True
    calls = []
    monkeypatch.setattr(
        "apps.core.management.commands.seed_dev.SEEDERS", [lambda faker: calls.append(faker)]
    )
    call_command("seed_dev", "--seed", "42")
    assert len(calls) == 1
    assert calls[0].locales == ["pt_BR"]
