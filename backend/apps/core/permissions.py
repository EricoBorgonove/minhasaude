from rest_framework.permissions import BasePermission


class IsVerifiedUser(BasePermission):
    """Padrão do projeto: sessão válida E e-mail verificado (AC-02.2)."""

    message = "Confirme seu e-mail para acessar seus dados."
    code = "email_not_verified"

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, "email_verified_at", None))
