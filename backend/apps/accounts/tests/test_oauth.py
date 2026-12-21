"""OAuth/OIDC Google e Apple (AC-02.3) com provedor simulado: state, nonce, PKCE e vinculação."""

import base64
import hashlib
import time
from urllib.parse import parse_qs, urlencode, urlparse

import pytest
from joserfc import jwt
from joserfc.jwk import ECKey, KeySet, RSAKey

from apps.accounts import oauth
from apps.accounts.models import SocialIdentity, User

from .factories import UserFactory

pytestmark = pytest.mark.django_db

IDP_KEY = RSAKey.generate_key(2048, parameters={"kid": "idp-sintetico"}, private=True)
APPLE_TEAM_KEY = ECKey.generate_key("P-256", private=True)


@pytest.fixture(autouse=True)
def _providers(settings, monkeypatch):
    settings.REGISTRATION_OPEN = True
    settings.PRIVACY_POLICY_VERSION = "2026-12-21-preliminar"
    settings.GOOGLE_CLIENT_ID = "google-client-sintetico"
    settings.GOOGLE_CLIENT_SECRET = "google-secret-sintetico"
    settings.APPLE_CLIENT_ID = "br.com.borgonove.saude.web"
    settings.APPLE_TEAM_ID = "TEAMSINT01"
    settings.APPLE_KEY_ID = "KEYSINT01"
    settings.APPLE_PRIVATE_KEY = APPLE_TEAM_KEY.as_pem(private=True).decode()
    monkeypatch.setattr(
        oauth.OIDCProvider, "fetch_jwks", lambda self: KeySet([IDP_KEY]).as_dict(private=False)
    )


class FakeIdP:
    """Emite id_tokens assinados e registra a troca de código (sem rede)."""

    def __init__(self, monkeypatch):
        self.claims = {}
        self.exchanges = []
        monkeypatch.setattr(
            oauth.OIDCProvider,
            "post_token",
            lambda provider, data: self._post_token(provider, data),
        )

    def _post_token(self, provider, data):
        self.exchanges.append({"provider": provider.id, **data})
        claims = {
            "iss": provider.issuers[0],
            "aud": provider.client_id,
            "iat": int(time.time()),
            "exp": int(time.time()) + 300,
            "nonce": self.nonce,
            **self.claims,
        }
        return {"id_token": jwt.encode({"alg": "RS256", "kid": "idp-sintetico"}, claims, IDP_KEY)}


@pytest.fixture
def idp(monkeypatch):
    return FakeIdP(monkeypatch)


def start(browser, provider="google", next_path=None):
    url = f"/api/v1/auth/oauth/{provider}/start" + (f"?next={next_path}" if next_path else "")
    response = browser.get(url)
    assert response.status_code == 302, response.content
    return parse_qs(urlparse(response["Location"]).query), response


def callback(browser, idp, provider="google", claims=None, state=None, nonce=None, method="get"):
    params, _ = start(browser, provider)
    idp.nonce = nonce or params["nonce"][0]
    idp.claims = claims or {}
    data = {"code": "codigo-sintetico", "state": state or params["state"][0]}
    path = f"/api/v1/auth/oauth/{provider}/callback"
    response = browser.get(path, data) if method == "get" else browser.post(path, data)
    assert response.status_code in (302, 303), response.content
    return response["Location"], params


def test_providers_lists_availability(browser, settings):
    settings.APPLE_CLIENT_ID = ""
    body = browser.api_get("/auth/providers").json()
    assert body == {
        "providers": [
            {"id": "password", "available": True},
            {"id": "google", "available": True},
            {"id": "apple", "available": False},
        ],
        "registration_open": True,
        "privacy_version": settings.PRIVACY_POLICY_VERSION,
    }


def test_unavailable_provider_redirects_with_error(browser, settings):
    settings.GOOGLE_CLIENT_ID = ""
    response = browser.get("/api/v1/auth/oauth/google/start")
    assert response.status_code == 302
    assert response["Location"].endswith("/login?oauth_error=provider_unavailable")


def test_unknown_provider_is_404(browser):
    assert browser.get("/api/v1/auth/oauth/facebook/start").status_code == 404


def test_google_start_uses_state_nonce_and_pkce(browser):
    params, response = start(browser)
    assert response["Location"].startswith("https://accounts.google.com/o/oauth2/v2/auth?")
    assert params["client_id"] == ["google-client-sintetico"]
    assert params["redirect_uri"] == [
        "https://saude.example.test/api/v1/auth/oauth/google/callback"
    ]
    assert params["code_challenge_method"] == ["S256"]
    assert len(params["state"][0]) >= 32 and len(params["nonce"][0]) >= 32
    assert params["scope"] == ["openid email"]
    cookie = response.cookies["ms_oauth_flow"]
    assert cookie["httponly"] and cookie["secure"] and cookie["samesite"] == "None"


def test_pkce_verifier_matches_challenge(browser, idp):
    _, params = callback(
        browser, idp, claims={"sub": "g-1", "email": "pkce@example.test", "email_verified": True}
    )
    verifier = idp.exchanges[0]["code_verifier"]
    digest = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    )
    assert params["code_challenge"] == [digest]


def test_invalid_state_is_rejected(browser, idp):
    location, _ = callback(
        browser,
        idp,
        state="estado-forjado",
        claims={"sub": "g", "email": "a@example.test", "email_verified": True},
    )
    assert location.endswith("/login?oauth_error=invalid_state")
    assert idp.exchanges == []


def test_invalid_nonce_is_rejected(browser, idp):
    location, _ = callback(
        browser,
        idp,
        nonce="nonce-forjado",
        claims={"sub": "g", "email": "a@example.test", "email_verified": True},
    )
    assert location.endswith("/login?oauth_error=invalid_token")
    assert User.objects.count() == 0


def test_unverified_provider_email_never_creates_or_links(browser, idp, user):
    location, _ = callback(
        browser, idp, claims={"sub": "g-2", "email": user.email, "email_verified": False}
    )
    assert location.endswith("/login?oauth_error=email_not_verified")
    assert not SocialIdentity.objects.exists()


def test_new_google_user_goes_to_signup_then_completes_without_password(browser, idp):
    location, _ = callback(
        browser, idp, claims={"sub": "g-3", "email": "Nova@Example.test", "email_verified": True}
    )
    assert location.endswith("/register?oauth=google")
    pending = browser.api_get("/auth/oauth/pending").json()
    assert pending == {"provider": "google", "email": "nova@example.test"}
    response = browser.post_json(
        "/auth/register",
        {
            "birth_date": "1990-01-01",
            "privacy_version": "2026-12-21-preliminar",
            "health_data_consent": True,
        },
    )
    assert response.status_code == 200
    assert response.json()["status"] == "logged_in"
    user = User.objects.get()
    assert user.is_verified and not user.has_usable_password()
    assert SocialIdentity.objects.get().subject == "g-3"
    me = browser.api_get("/auth/me").json()
    assert me["providers"] == ["google"] and me["has_password"] is False
    assert browser.api_get("/auth/oauth/pending").status_code == 404


def test_existing_verified_account_is_linked_when_provider_verifies_email(browser, idp, user):
    location, _ = callback(
        browser, idp, claims={"sub": "g-4", "email": user.email.upper(), "email_verified": True}
    )
    assert location == "https://saude.example.test/settings/sessions"
    assert SocialIdentity.objects.get().user == user
    assert browser.api_get("/auth/me").status_code == 200


def test_existing_unverified_account_is_not_linked(browser, idp):
    local = UserFactory(unverified=True)
    location, _ = callback(
        browser, idp, claims={"sub": "g-5", "email": local.email, "email_verified": True}
    )
    assert location.endswith("/login?oauth_error=account_exists_unverified")
    assert not SocialIdentity.objects.exists()
    assert browser.api_get("/auth/me").status_code == 401


def test_known_identity_logs_in_and_respects_safe_next(browser, idp, user):
    SocialIdentity.objects.create(user=user, provider="google", subject="g-6")
    params, _ = start(browser, next_path="//evil.example/x")
    idp.nonce = params["nonce"][0]
    idp.claims = {"sub": "g-6", "email": "outro@example.test", "email_verified": True}
    response = browser.get(
        "/api/v1/auth/oauth/google/callback", {"code": "c", "state": params["state"][0]}
    )
    assert response["Location"] == "https://saude.example.test/settings/sessions"


def test_registration_closed_blocks_new_oauth_accounts(browser, idp, settings):
    settings.REGISTRATION_OPEN = False
    location, _ = callback(
        browser, idp, claims={"sub": "g-7", "email": "x@example.test", "email_verified": True}
    )
    assert location.endswith("/login?oauth_error=registration_closed")


def test_apple_uses_form_post_and_signed_client_secret(browser, idp):
    params, response = start(browser, "apple")
    assert response["Location"].startswith("https://appleid.apple.com/auth/authorize?")
    assert params["response_mode"] == ["form_post"]
    idp.nonce = params["nonce"][0]
    idp.claims = {"sub": "a-1", "email": "relay@privaterelay.appleid.com", "email_verified": "true"}
    # A Apple envia application/x-www-form-urlencoded (response_mode=form_post).
    cb = browser.post(
        "/api/v1/auth/oauth/apple/callback",
        urlencode({"code": "c", "state": params["state"][0]}),
        content_type="application/x-www-form-urlencoded",
    )
    assert cb.status_code == 303
    assert cb["Location"].endswith("/register?oauth=apple")
    secret = idp.exchanges[0]["client_secret"]
    token = jwt.decode(secret, ECKey.import_key(APPLE_TEAM_KEY.as_dict(private=False)))
    assert token.header["kid"] == "KEYSINT01"
    assert token.claims["iss"] == "TEAMSINT01"
    assert token.claims["sub"] == "br.com.borgonove.saude.web"
    assert token.claims["aud"] == "https://appleid.apple.com"


def test_google_callback_does_not_accept_post(browser):
    assert (
        browser.post("/api/v1/auth/oauth/google/callback", {"code": "c", "state": "s"}).status_code
        == 405
    )


def test_provider_error_parameter_is_handled(browser):
    params, _ = start(browser)
    response = browser.get(
        "/api/v1/auth/oauth/google/callback",
        {"error": "access_denied", "state": params["state"][0]},
    )
    assert response["Location"].endswith("/login?oauth_error=access_denied")
