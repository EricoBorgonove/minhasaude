"""Popula o banco de DESENVOLVIMENTO com dados sintéticos (nunca dados reais).

Cada tarefa de domínio registra seu seeder em SEEDERS; a T01 entrega apenas a
infraestrutura e a trava de ambiente.
"""

from collections.abc import Callable

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from faker import Faker

SEEDERS: list[Callable[[Faker], None]] = []


class Command(BaseCommand):
    help = "Gera dados sintéticos para desenvolvimento local."

    def add_arguments(self, parser):
        parser.add_argument("--seed", type=int, default=20261219, help="Semente determinística.")

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError(
                "seed_dev só pode ser executado em ambiente de desenvolvimento (DEBUG=true)."
            )
        faker = Faker("pt_BR")
        faker.seed_instance(options["seed"])
        with transaction.atomic():
            for seeder in SEEDERS:
                seeder(faker)
        self.stdout.write(self.style.SUCCESS(f"{len(SEEDERS)} seeder(s) executado(s)."))
