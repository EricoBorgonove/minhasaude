import datetime

import factory
from django.utils import timezone

from apps.accounts.models import User
from apps.core.testing import SYNTHETIC_PASSWORD


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User
        skip_postgeneration_save = True

    email = factory.Sequence(lambda n: f"pessoa{n}@example.test")
    birth_date = datetime.date(1990, 5, 17)
    email_verified_at = factory.LazyFunction(timezone.now)

    @factory.post_generation
    def password(self, create, extracted, **kwargs):
        self.set_password(extracted or SYNTHETIC_PASSWORD)
        if create:
            self.save()

    class Params:
        unverified = factory.Trait(email_verified_at=None)
