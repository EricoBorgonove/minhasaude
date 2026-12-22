"""Controle otimista por versão: If-Match obrigatório em PATCH/DELETE (D4/ADR-013)."""

import re

from rest_framework import status
from rest_framework.exceptions import APIException

_ETAG = re.compile(r'^\s*(?:W/)?"?(\d+)"?\s*$')


class IfMatchRequired(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "if_match_required"
    default_detail = "Informe a versão do registro no cabeçalho If-Match."


class VersionConflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_code = "version_conflict"
    default_detail = "O registro foi alterado em outro lugar. Recarregue e tente novamente."


def etag(version: int) -> str:
    return f'"{version}"'


def require_version(request, obj) -> None:
    """Confere If-Match com a versão atual; chamar com o objeto travado (select_for_update)."""
    header = request.headers.get("If-Match")
    if not header:
        raise IfMatchRequired()
    match = _ETAG.match(header)
    if not match or int(match.group(1)) != obj.version:
        raise VersionConflict()
