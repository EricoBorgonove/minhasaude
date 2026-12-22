"""Idempotency-Key em POST com efeito persistente (D5/ADR-013).

- Sem cabeçalho: comportamento normal.
- Mesma chave e mesmo conteúdo do mesmo titular, em até 24 h: devolve a resposta original.
- Mesma chave com conteúdo diferente: 409 idempotency_conflict.
- Só respostas 2xx são guardadas; erros podem ser repetidos com a mesma chave.
"""

import hashlib
import json
import uuid
from datetime import timedelta

from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response

from .models import IdempotencyRecord

TTL = timedelta(hours=24)
REPLAY_HEADER = "Idempotent-Replayed"


class IdempotencyKeyInvalid(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "idempotency_key_invalid"
    default_detail = "Idempotency-Key deve ser um UUID."


class IdempotencyConflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_code = "idempotency_conflict"
    default_detail = "Esta chave de idempotência já foi usada com outro conteúdo."


def _fingerprint(request) -> str:
    body = json.dumps(request.data, sort_keys=True, default=str, ensure_ascii=False)
    raw = f"{request.method}|{request.path}|{body}"
    return hashlib.sha256(raw.encode()).hexdigest()


def _replay(record: IdempotencyRecord, fingerprint: str) -> Response:
    if record.fingerprint != fingerprint:
        raise IdempotencyConflict()
    return Response(
        record.response_body, status=record.response_status, headers={REPLAY_HEADER: "true"}
    )


def idempotent(request, handler) -> Response:
    """Executa `handler()` uma única vez por (titular, chave); a gravação é atômica com o efeito."""
    raw_key = request.headers.get("Idempotency-Key")
    if raw_key is None:
        return handler()
    try:
        key = uuid.UUID(raw_key)
    except ValueError as exc:
        raise IdempotencyKeyInvalid() from exc

    owner = request.user
    fingerprint = _fingerprint(request)
    live = IdempotencyRecord.objects.filter(
        owner=owner, key=key, created_at__gte=timezone.now() - TTL
    )
    existing = live.first()
    if existing:
        return _replay(existing, fingerprint)

    try:
        with transaction.atomic():
            IdempotencyRecord.objects.filter(owner=owner, key=key).delete()  # expirado
            response = handler()
            if status.is_success(response.status_code):
                IdempotencyRecord.objects.create(
                    owner=owner,
                    key=key,
                    fingerprint=fingerprint,
                    response_status=response.status_code,
                    response_body=json.loads(json.dumps(response.data, default=str)),
                )
            return response
    except IntegrityError:
        # Corrida: outra requisição com a mesma chave gravou primeiro; o efeito desta foi desfeito.
        return _replay(live.get(), fingerprint)


def purge_expired(now=None) -> int:
    cutoff = (now or timezone.now()) - TTL
    deleted, _ = IdempotencyRecord.objects.filter(created_at__lt=cutoff).delete()
    return deleted
