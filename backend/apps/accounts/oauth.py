"""OpenID Connect para Google e Apple (AC-02.3).

Segurança:
- state + nonce aleatórios (32 bytes) e PKCE S256 quando o provedor suporta;
- estado do fluxo em cookie assinado, HttpOnly, Secure, SameSite=None, escopo do caminho OAuth
  e validade de 10 min (a Apple responde por POST entre sites, sem cookies Lax);
- id_token validado: assinatura (JWKS do provedor), iss, aud, exp, iat e nonce;
- somente URLs fixas do provedor são chamadas (sem SSRF).
"""

import base64
import hashlib
import secrets
import time
from dataclasses import dataclass
from urllib.parse import urlencode

import requests
from django.conf import settings
from django.core import signing
from django.core.cache import cache
from joserfc import jwt
from joserfc.errors import JoseError
from joserfc.jwk import ECKey, KeySet

FLOW_COOKIE = "ms_oauth_flow"
FLOW_COOKIE_PATH = "/api/v1/auth/oauth/"
FLOW_TTL_SECONDS = 600
HTTP_TIMEOUT = 10
JWKS_CACHE_SECONDS = 3600


class OAuthError(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class OIDCProvider:
    id: str
    authorize_url: str
    token_url: str
    jwks_url: str
    issuers: tuple[str, ...]
    scope: str
    pkce: bool
    response_mode: str | None = None

    # --- configuração ---------------------------------------------------------------
    @property
    def client_id(self) -> str:
        return getattr(settings, f"{self.id.upper()}_CLIENT_ID", "")

    def is_available(self) -> bool:
        return bool(self.client_id and self.client_secret_configured())

    def client_secret_configured(self) -> bool:
        return bool(getattr(settings, f"{self.id.upper()}_CLIENT_SECRET", ""))

    def client_secret(self) -> str:
        return getattr(settings, f"{self.id.upper()}_CLIENT_SECRET", "")

    @property
    def redirect_uri(self) -> str:
        return f"{settings.PUBLIC_BASE_URL}/api/v1/auth/oauth/{self.id}/callback"

    # --- autorização ----------------------------------------------------------------
    def authorization_url(self, state: str, nonce: str, code_verifier: str | None) -> str:
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": self.scope,
            "state": state,
            "nonce": nonce,
        }
        if self.response_mode:
            params["response_mode"] = self.response_mode
        if self.pkce and code_verifier:
            params["code_challenge"] = pkce_challenge(code_verifier)
            params["code_challenge_method"] = "S256"
        return f"{self.authorize_url}?{urlencode(params)}"

    # --- troca de código e validação --------------------------------------------------
    def post_token(self, data: dict) -> dict:
        response = requests.post(
            self.token_url, data=data, timeout=HTTP_TIMEOUT, headers={"Accept": "application/json"}
        )
        if response.status_code != 200:
            raise OAuthError("token_exchange_failed")
        return response.json()

    def fetch_jwks(self) -> dict:
        response = requests.get(self.jwks_url, timeout=HTTP_TIMEOUT)
        response.raise_for_status()
        return response.json()

    def jwks(self) -> KeySet:
        data = cache.get(f"oauth_jwks_{self.id}")
        if data is None:
            try:
                data = self.fetch_jwks()
            except (requests.RequestException, ValueError) as exc:
                raise OAuthError("provider_unreachable") from exc
            cache.set(f"oauth_jwks_{self.id}", data, JWKS_CACHE_SECONDS)
        return KeySet.import_key_set(data)

    def exchange_code(self, code: str, code_verifier: str | None) -> str:
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": self.redirect_uri,
            "client_id": self.client_id,
            "client_secret": self.client_secret(),
        }
        if self.pkce and code_verifier:
            data["code_verifier"] = code_verifier
        try:
            payload = self.post_token(data)
        except requests.RequestException as exc:
            raise OAuthError("provider_unreachable") from exc
        id_token = payload.get("id_token")
        if not id_token:
            raise OAuthError("invalid_token")
        return id_token

    def verify_id_token(self, id_token: str, nonce: str) -> dict:
        try:
            token = jwt.decode(id_token, self.jwks(), algorithms=["RS256", "ES256"])
            registry = jwt.JWTClaimsRegistry(
                iss={"essential": True, "values": list(self.issuers)},
                aud={"essential": True, "value": self.client_id},
                sub={"essential": True},
                exp={"essential": True},
                iat={"essential": True},
                nonce={"essential": True, "value": nonce},
            )
            registry.validate(token.claims)
        except (JoseError, ValueError) as exc:
            raise OAuthError("invalid_token") from exc
        return dict(token.claims)


@dataclass(frozen=True)
class AppleProvider(OIDCProvider):
    """A Apple exige client_secret em JWT ES256 assinado com a chave da equipe."""

    def client_secret_configured(self) -> bool:
        return bool(settings.APPLE_TEAM_ID and settings.APPLE_KEY_ID and settings.APPLE_PRIVATE_KEY)

    def client_secret(self) -> str:
        now = int(time.time())
        key = ECKey.import_key(settings.APPLE_PRIVATE_KEY)
        claims = {
            "iss": settings.APPLE_TEAM_ID,
            "iat": now,
            "exp": now + 300,
            "aud": "https://appleid.apple.com",
            "sub": self.client_id,
        }
        return jwt.encode({"alg": "ES256", "kid": settings.APPLE_KEY_ID}, claims, key)


PROVIDERS: dict[str, OIDCProvider] = {
    "google": OIDCProvider(
        id="google",
        authorize_url="https://accounts.google.com/o/oauth2/v2/auth",
        token_url="https://oauth2.googleapis.com/token",  # noqa: S106 - URL pública, não segredo
        jwks_url="https://www.googleapis.com/oauth2/v3/certs",
        issuers=("https://accounts.google.com", "accounts.google.com"),
        scope="openid email",
        pkce=True,
    ),
    "apple": AppleProvider(
        id="apple",
        authorize_url="https://appleid.apple.com/auth/authorize",
        token_url="https://appleid.apple.com/auth/token",  # noqa: S106 - URL pública, não segredo
        jwks_url="https://appleid.apple.com/auth/keys",
        issuers=("https://appleid.apple.com",),
        scope="email",
        # A Apple não documenta PKCE para web; state + nonce + client_secret assinado.
        pkce=False,
        response_mode="form_post",
    ),
}


def pkce_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode()).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode()


def safe_next(value: str | None, default: str = "/settings/sessions") -> str:
    """Somente caminhos locais: evita open redirect."""
    if not value or not value.startswith("/") or value.startswith("//") or "\\" in value:
        return default
    return value


def new_flow(provider: OIDCProvider, next_path: str | None) -> tuple[str, str]:
    flow = {
        "p": provider.id,
        "state": secrets.token_urlsafe(32),
        "nonce": secrets.token_urlsafe(32),
        "verifier": secrets.token_urlsafe(64) if provider.pkce else None,
        "next": safe_next(next_path),
    }
    url = provider.authorization_url(flow["state"], flow["nonce"], flow["verifier"])
    return url, signing.dumps(flow, salt="accounts.oauth_flow")


def read_flow(cookie_value: str | None, provider_id: str, state: str | None) -> dict:
    if not cookie_value or not state:
        raise OAuthError("invalid_state")
    try:
        flow = signing.loads(cookie_value, salt="accounts.oauth_flow", max_age=FLOW_TTL_SECONDS)
    except signing.BadSignature as exc:
        raise OAuthError("invalid_state") from exc
    if flow.get("p") != provider_id or not secrets.compare_digest(str(flow.get("state")), state):
        raise OAuthError("invalid_state")
    return flow


def email_verified(claims: dict) -> bool:
    value = claims.get("email_verified")
    return value is True or (isinstance(value, str) and value.lower() == "true")
