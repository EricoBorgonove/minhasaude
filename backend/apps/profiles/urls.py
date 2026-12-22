from django.urls import path
from rest_framework.routers import SimpleRouter

from . import views

router = SimpleRouter(trailing_slash=False)
router.register("heights", views.HeightRecordViewSet, basename="heights")
router.register("conditions", views.HealthConditionViewSet, basename="conditions")
router.register("allergies", views.AllergyViewSet, basename="allergies")
router.register("clinical-history", views.ClinicalHistoryViewSet, basename="clinical-history")
router.register("emergency-contacts", views.EmergencyContactViewSet, basename="emergency-contacts")

urlpatterns = [path("profile", views.ProfileView.as_view(), name="profile"), *router.urls]
