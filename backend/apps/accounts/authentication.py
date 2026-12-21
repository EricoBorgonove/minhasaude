from rest_framework.authentication import CSRFCheck, SessionAuthentication
from rest_framework.exceptions import PermissionDenied

SAFE_METHODS = ("GET", "HEAD", "OPTIONS", "TRACE")


class CsrfSessionAuthentication(SessionAuthentication):
    """Sessão Django com duas diferenças em relação ao DRF padrão:

    - CSRF exigido em todo método mutável, inclusive anônimo (login/cadastro), conforme contrato;
    - ausência de login responde 401 (o DRF padrão responderia 403).
    """

    def authenticate(self, request):
        if request.method not in SAFE_METHODS:
            self._enforce_csrf_always(request)
        user = getattr(request._request, "user", None)
        if not user or not user.is_active:
            return None
        return (user, None)

    def _enforce_csrf_always(self, request):
        def dummy_get_response(_request):  # pragma: no cover - exigido pela API do middleware
            return None

        check = CSRFCheck(dummy_get_response)
        check.process_request(request)
        reason = check.process_view(request, None, (), {})
        if reason:
            raise PermissionDenied(
                detail="Falha na verificação CSRF. Recarregue a página.", code="csrf_failed"
            )

    def authenticate_header(self, request):
        return 'Session realm="api"'
