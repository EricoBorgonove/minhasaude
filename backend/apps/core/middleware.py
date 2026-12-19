"""Middlewares transversais: request_id, cabeçalhos da API e log de requisição."""

import logging
import time

from .request_context import (
    normalize_request_id,
    reset_request_id,
    set_request_id,
)

API_PREFIX = "/api/"
API_CSP = "default-src 'none'; frame-ancestors 'none'"

request_logger = logging.getLogger("apps.request")


class RequestIdMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request_id = normalize_request_id(request.headers.get("X-Request-ID"))
        request.request_id = request_id
        token = set_request_id(request_id)
        try:
            response = self.get_response(request)
        finally:
            reset_request_id(token)
        response["X-Request-ID"] = request_id
        return response


class ApiSecurityHeadersMiddleware:
    """Respostas da API nunca são cacheadas nem interpretadas como documento ativo."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.path.startswith(API_PREFIX):
            response["Cache-Control"] = "no-store"
            response["Content-Security-Policy"] = API_CSP
        return response


class RequestLogMiddleware:
    """Registra rota normalizada (padrão da URL), nunca path bruto, query ou corpo."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        started = time.perf_counter()
        response = self.get_response(request)
        match = getattr(request, "resolver_match", None)
        request_logger.info(
            "request",
            extra={
                "method": request.method,
                "route": match.route if match else "<unmatched>",
                "status": response.status_code,
                "duration_ms": round((time.perf_counter() - started) * 1000, 2),
            },
        )
        return response
