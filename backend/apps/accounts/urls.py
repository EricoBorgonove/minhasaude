from django.urls import path

from . import views

urlpatterns = [
    path("auth/providers", views.ProvidersView.as_view(), name="auth-providers"),
    path("auth/register", views.RegisterView.as_view(), name="auth-register"),
    path("auth/verify-email", views.VerifyEmailView.as_view(), name="auth-verify-email"),
    path(
        "auth/verify-email/resend",
        views.ResendVerificationView.as_view(),
        name="auth-verify-resend",
    ),
    path("auth/login", views.LoginView.as_view(), name="auth-login"),
    path("auth/logout", views.LogoutView.as_view(), name="auth-logout"),
    path("auth/password/forgot", views.PasswordForgotView.as_view(), name="auth-password-forgot"),
    path("auth/password/reset", views.PasswordResetView.as_view(), name="auth-password-reset"),
    path("auth/oauth/pending", views.OAuthPendingView.as_view(), name="auth-oauth-pending"),
    path(
        "auth/oauth/<str:provider>/start", views.OAuthStartView.as_view(), name="auth-oauth-start"
    ),
    path(
        "auth/oauth/<str:provider>/callback",
        views.OAuthCallbackView.as_view(),
        name="auth-oauth-callback",
    ),
    path("auth/me", views.MeView.as_view(), name="auth-me"),
    path("auth/sessions", views.SessionListView.as_view(), name="auth-sessions"),
    path(
        "auth/sessions/<str:id>/revoke",
        views.SessionRevokeView.as_view(),
        name="auth-sessions-revoke",
    ),
]
