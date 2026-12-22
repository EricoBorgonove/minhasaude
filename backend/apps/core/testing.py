"""Utilitários de teste compartilhados (somente testes; não importar em código de produção)."""

from rest_framework.test import APIClient

API = "/api/v1"
SYNTHETIC_PASSWORD = "Sintetica-Forte-2026!"


class CsrfClient(APIClient):
    """Cliente que se comporta como o navegador: obtém o cookie csrftoken e envia X-CSRFToken."""

    def __init__(
        self, *args, user_agent="Mozilla/5.0 (Macintosh) Chrome/131.0 Safari/537.36", **kwargs
    ):
        super().__init__(*args, enforce_csrf_checks=True, HTTP_USER_AGENT=user_agent, **kwargs)

    def csrf(self) -> str:
        if "csrftoken" not in self.cookies:
            self.get(f"{API}/auth/providers")
        return self.cookies["csrftoken"].value

    @staticmethod
    def _if_match(version):
        return {} if version is None else {"HTTP_IF_MATCH": f'"{version}"'}

    def post_json(self, path, data=None, *, idempotency_key=None, **extra):
        if idempotency_key is not None:
            extra["HTTP_IDEMPOTENCY_KEY"] = str(idempotency_key)
        return self.post(
            f"{API}{path}", data or {}, format="json", HTTP_X_CSRFTOKEN=self.csrf(), **extra
        )

    def patch_json(self, path, data=None, *, version=None, **extra):
        return self.patch(
            f"{API}{path}",
            data or {},
            format="json",
            HTTP_X_CSRFTOKEN=self.csrf(),
            **self._if_match(version),
            **extra,
        )

    def delete_json(self, path, *, version=None, **extra):
        return self.delete(
            f"{API}{path}", HTTP_X_CSRFTOKEN=self.csrf(), **self._if_match(version), **extra
        )

    def api_get(self, path, **extra):
        return self.get(f"{API}{path}", **extra)

    def login_as(self, user, password=SYNTHETIC_PASSWORD):
        response = self.post_json("/auth/login", {"email": user.email, "password": password})
        assert response.status_code == 200, response.content
        return response
