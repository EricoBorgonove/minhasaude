"""Endpoints /api/v1/auth/* (contrato T02 refinado, ADR-012). Views finas sobre services."""

from django.conf import settings
from django.http import HttpResponseRedirect
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.parsers import FormParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import serializers as s
from . import services
from .oauth import (
    FLOW_COOKIE,
    FLOW_COOKIE_PATH,
    FLOW_TTL_SECONDS,
    PROVIDERS,
    OAuthError,
    new_flow,
    read_flow,
)
from .sessions import active_sessions, current_record, end_session, revoke_session
from .throttles import (
    LoginThrottle,
    OAuthThrottle,
    PasswordForgotEmailThrottle,
    PasswordForgotThrottle,
    RegisterThrottle,
    TokenThrottle,
    VerifyResendThrottle,
)

TAGS = ["T02"]
GENERIC_REGISTER_MESSAGE = (
    "Se o e-mail puder ser usado, enviaremos um link de confirmação. "
    "Verifique sua caixa de entrada."
)
GENERIC_FORGOT_MESSAGE = (
    "Se houver uma conta com este e-mail, enviaremos as instruções de redefinição."
)
OAUTH_PROVIDER_ERRORS = {"access_denied", "user_cancelled_authorize"}

PROVIDER_PARAM = OpenApiParameter("provider", str, OpenApiParameter.PATH, enum=list(PROVIDERS))
CALLBACK_QUERY = [
    OpenApiParameter(name, str, OpenApiParameter.QUERY, required=name == "state")
    for name in ("code", "state", "error")
]
REDIRECT = OpenApiResponse(description="Redireciona o navegador (Location).")


def error_responses(*codes):
    return {code: OpenApiResponse(description="Erro padronizado") for code in codes}


class PublicView(APIView):
    permission_classes = (AllowAny,)


@method_decorator(ensure_csrf_cookie, name="dispatch")
class ProvidersView(PublicView):
    @extend_schema(
        operation_id="get_auth_providers",
        tags=TAGS,
        auth=[],
        responses={200: s.ProvidersSerializer},
    )
    def get(self, request):
        providers = [{"id": "password", "available": True}]
        providers += [{"id": p.id, "available": p.is_available()} for p in PROVIDERS.values()]
        return Response(
            {
                "providers": providers,
                "registration_open": settings.REGISTRATION_OPEN,
                "privacy_version": settings.PRIVACY_POLICY_VERSION,
            }
        )


class RegisterView(PublicView):
    throttle_classes = (RegisterThrottle,)

    @extend_schema(
        operation_id="post_auth_register",
        tags=TAGS,
        auth=[],
        request=s.RegisterSerializer,
        responses={200: s.StatusSerializer, **error_responses(400, 403, 409, 429)},
    )
    def post(self, request):
        if not settings.REGISTRATION_OPEN:
            raise services.registration_closed()
        serializer = s.RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if services.pending_oauth_signup(request._request):
            services.complete_oauth_signup(
                request._request,
                birth_date=data["birth_date"],
                privacy_version=data["privacy_version"],
            )
            return Response({"status": "logged_in"})
        missing = {f: ["Campo obrigatório."] for f in ("email", "password") if not data.get(f)}
        if missing:
            raise ValidationError(missing)
        services.ensure_valid_password(data["password"], data["email"], "password")
        services.register_account(
            email=data["email"],
            password=data["password"],
            birth_date=data["birth_date"],
            privacy_version=data["privacy_version"],
        )
        return Response({"status": "pending_verification", "message": GENERIC_REGISTER_MESSAGE})


class VerifyEmailView(PublicView):
    throttle_classes = (TokenThrottle,)

    @extend_schema(
        operation_id="post_auth_verify_email",
        tags=TAGS,
        auth=[],
        request=s.TokenSerializer,
        responses={200: s.StatusSerializer, **error_responses(400, 403, 429)},
    )
    def post(self, request):
        serializer = s.TokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.verify_email(serializer.validated_data["token"])
        return Response({"status": "verified"})


class ResendVerificationView(APIView):
    permission_classes = (IsAuthenticated,)
    throttle_classes = (VerifyResendThrottle,)

    @extend_schema(
        operation_id="post_auth_verify_email_resend",
        tags=TAGS,
        request=None,
        responses={200: s.StatusSerializer, **error_responses(400, 401, 403, 429)},
    )
    def post(self, request):
        services.resend_verification(request.user)
        return Response({"status": "sent"})


class LoginView(PublicView):
    throttle_classes = (LoginThrottle,)

    @extend_schema(
        operation_id="post_auth_login",
        tags=TAGS,
        auth=[],
        request=s.LoginSerializer,
        responses={200: s.MeSerializer, **error_responses(400, 403, 429)},
    )
    def post(self, request):
        serializer = s.LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = services.login_with_password(request._request, **serializer.validated_data)
        return Response(s.MeSerializer(user).data)


class LogoutView(APIView):
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        operation_id="post_auth_logout",
        tags=TAGS,
        request=None,
        responses={204: None, **error_responses(401, 403)},
    )
    def post(self, request):
        end_session(request._request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class PasswordForgotView(PublicView):
    throttle_classes = (PasswordForgotThrottle, PasswordForgotEmailThrottle)

    @extend_schema(
        operation_id="post_auth_password_forgot",
        tags=TAGS,
        auth=[],
        request=s.EmailSerializer,
        responses={200: s.StatusSerializer, **error_responses(400, 403, 429)},
    )
    def post(self, request):
        serializer = s.EmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.request_password_reset(serializer.validated_data["email"])
        return Response({"status": "accepted", "message": GENERIC_FORGOT_MESSAGE})


class PasswordResetView(PublicView):
    throttle_classes = (TokenThrottle,)

    @extend_schema(
        operation_id="post_auth_password_reset",
        tags=TAGS,
        auth=[],
        request=s.PasswordResetSerializer,
        responses={200: s.StatusSerializer, **error_responses(400, 403, 429)},
    )
    def post(self, request):
        serializer = s.PasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = services.validate_reset_token(serializer.validated_data["token"])
        services.ensure_valid_password(
            serializer.validated_data["new_password"], user.email, "new_password"
        )
        services.reset_password(user, serializer.validated_data["new_password"])
        return Response({"status": "password_changed"})


def _provider_or_404(name: str):
    provider = PROVIDERS.get(name)
    if provider is None:
        raise NotFound()
    return provider


def _front_redirect(path: str, status_code: int = 302) -> HttpResponseRedirect:
    response = HttpResponseRedirect(f"{settings.PUBLIC_BASE_URL}{path}")
    response.status_code = status_code
    return response


class OAuthStartView(PublicView):
    throttle_classes = (OAuthThrottle,)

    @extend_schema(
        operation_id="get_auth_oauth_provider_start",
        tags=TAGS,
        auth=[],
        parameters=[
            PROVIDER_PARAM,
            OpenApiParameter("next", str, OpenApiParameter.QUERY, required=False),
        ],
        responses={302: REDIRECT, **error_responses(404, 429)},
    )
    def get(self, request, provider):
        provider = _provider_or_404(provider)
        if not provider.is_available():
            return _front_redirect("/login?oauth_error=provider_unavailable")
        url, flow_cookie = new_flow(provider, request.query_params.get("next"))
        response = HttpResponseRedirect(url)
        response.set_cookie(
            FLOW_COOKIE,
            flow_cookie,
            max_age=FLOW_TTL_SECONDS,
            path=FLOW_COOKIE_PATH,
            secure=True,
            httponly=True,
            samesite="None",
        )
        return response


class OAuthCallbackView(PublicView):
    # O POST (form_post da Apple) vem de outro site: protegido por state/nonce, não por CSRF.
    authentication_classes = ()
    parser_classes = (FormParser,)
    throttle_classes = (OAuthThrottle,)

    @extend_schema(
        operation_id="get_auth_oauth_provider_callback",
        tags=TAGS,
        auth=[],
        parameters=[PROVIDER_PARAM, *CALLBACK_QUERY],
        responses={302: REDIRECT, **error_responses(404, 429)},
    )
    def get(self, request, provider):
        return self._handle(request, _provider_or_404(provider), request.query_params, 302)

    @extend_schema(
        operation_id="post_auth_oauth_provider_callback",
        tags=TAGS,
        auth=[],
        parameters=[PROVIDER_PARAM],
        request={"application/x-www-form-urlencoded": s.OAuthCallbackFormSerializer},
        responses={303: REDIRECT, **error_responses(404, 405, 429)},
    )
    def post(self, request, provider):
        provider = _provider_or_404(provider)
        if provider.response_mode != "form_post":
            return self.http_method_not_allowed(request)
        return self._handle(request, provider, request.data, 303)

    def _handle(self, request, provider, params, status_code):
        try:
            if not provider.is_available():
                raise OAuthError("provider_unavailable")
            flow = read_flow(request.COOKIES.get(FLOW_COOKIE), provider.id, params.get("state"))
            if params.get("error"):
                error = params.get("error")
                raise OAuthError(error if error in OAUTH_PROVIDER_ERRORS else "provider_error")
            if not params.get("code"):
                raise OAuthError("invalid_request")
            id_token = provider.exchange_code(params["code"], flow.get("verifier"))
            claims = provider.verify_id_token(id_token, flow["nonce"])
            target = services.oauth_login(request._request, provider.id, claims, flow["next"])
        except OAuthError as exc:
            target = f"/login?oauth_error={exc.code}"
        response = _front_redirect(target, status_code)
        response.delete_cookie(FLOW_COOKIE, path=FLOW_COOKIE_PATH, samesite="None")
        return response


class OAuthPendingView(PublicView):
    @extend_schema(
        operation_id="get_auth_oauth_pending",
        tags=TAGS,
        auth=[],
        responses={200: s.PendingOAuthSerializer, **error_responses(404)},
    )
    def get(self, request):
        pending = services.pending_oauth_signup(request._request)
        if pending is None:
            raise NotFound()
        return Response({"provider": pending["provider"], "email": pending["email"]})


@method_decorator(ensure_csrf_cookie, name="dispatch")
class MeView(APIView):
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        operation_id="get_auth_me",
        tags=TAGS,
        responses={200: s.MeSerializer, **error_responses(401)},
    )
    def get(self, request):
        return Response(s.MeSerializer(request.user).data)


class SessionListView(APIView):
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        operation_id="get_auth_sessions",
        tags=TAGS,
        responses={200: s.SessionPageSerializer, **error_responses(401)},
    )
    def get(self, request):
        current = current_record(request._request)
        context = {"current_id": current.pk if current else None}
        data = s.UserSessionSerializer(
            active_sessions(request.user), many=True, context=context
        ).data
        return Response({"results": data, "next": None})


class SessionRevokeView(APIView):
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        operation_id="post_auth_sessions_id_revoke",
        tags=TAGS,
        request=None,
        responses={200: s.RevokedSessionSerializer, **error_responses(401, 403, 404)},
    )
    def post(self, request, id):
        record = revoke_session(request.user, id)
        return Response(s.RevokedSessionSerializer(record).data)
