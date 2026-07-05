from datetime import datetime

from django.utils import timezone
from rest_framework.exceptions import APIException, NotAuthenticated
from rest_framework.permissions import BasePermission


class SessionLocked(APIException):
    status_code = 423
    default_detail = "Сессия заблокирована, введите ПИН-код"
    default_code = "locked"


def session_is_unlocked(session) -> bool:
    raw = session.get("unlocked_until")
    if not raw:
        return False
    try:
        until = datetime.fromisoformat(raw)
    except (TypeError, ValueError):
        return False
    return until > timezone.now()


class IsUnlockedPsychologist(BasePermission):
    def has_permission(self, request, view) -> bool:
        if not getattr(request.user, "is_authenticated", False):
            raise NotAuthenticated()
        if not session_is_unlocked(request.session):
            raise SessionLocked()
        return True
