"""Identificador de requisição propagado para logs e respostas de erro."""

import uuid
from contextvars import ContextVar

_request_id: ContextVar[str | None] = ContextVar("request_id", default=None)


def get_request_id() -> str | None:
    return _request_id.get()


def set_request_id(value: str):
    return _request_id.set(value)


def reset_request_id(token) -> None:
    _request_id.reset(token)


def normalize_request_id(raw: str | None) -> str:
    """Aceita apenas UUID (ou 32 hex do Nginx); qualquer outro valor é substituído."""
    if raw and len(raw) <= 64:
        try:
            return str(uuid.UUID(raw))
        except ValueError:
            pass
    return str(uuid.uuid4())
