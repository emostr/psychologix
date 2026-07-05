from datetime import timedelta

import pyotp
from django.conf import settings
from django.middleware.csrf import get_token
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Psychologist
from .permissions import IsUnlockedPsychologist, session_is_unlocked
from .serializers import (
    ChangePasswordSerializer,
    ChangePinSerializer,
    FirstLoginCompleteSerializer,
    FirstLoginStartSerializer,
    LoginSerializer,
    ProfileSerializer,
    SettingsSerializer,
    UnlockSerializer,
)

ISSUER = "Психолоджикс"


def _unlock(session) -> None:
    until = timezone.now() + timedelta(seconds=settings.PIN_UNLOCK_INTERVAL_SECONDS)
    session["unlocked_until"] = until.isoformat()


class CsrfView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    def get(self, request):
        get_token(request)
        return Response({"detail": "ok"})


class StatusView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    def get(self, request):
        psychologist = Psychologist.current()
        initialized = psychologist is not None and psychologist.is_initialized
        authenticated = bool(request.session.get("psychologist_id"))
        unlocked = authenticated and session_is_unlocked(request.session)
        data = {
            "initialized": initialized,
            "authenticated": authenticated,
            "unlocked": unlocked,
            "user": None,
        }
        if authenticated and psychologist is not None:
            data["user"] = ProfileSerializer(psychologist).data
        return Response(data)


class FirstLoginStartView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    def post(self, request):
        if Psychologist.current() and Psychologist.current().is_initialized:
            return Response(
                {"detail": "Аккаунт уже создан"}, status=status.HTTP_400_BAD_REQUEST
            )
        serializer = FirstLoginStartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        login = serializer.validated_data["login"]
        secret = pyotp.random_base32()
        request.session["pending_login"] = login
        request.session["pending_totp_secret"] = secret
        uri = pyotp.TOTP(secret).provisioning_uri(name=login, issuer_name=ISSUER)
        return Response({"secret": secret, "otpauth_uri": uri})


class FirstLoginCompleteView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    def post(self, request):
        if Psychologist.current() and Psychologist.current().is_initialized:
            return Response(
                {"detail": "Аккаунт уже создан"}, status=status.HTTP_400_BAD_REQUEST
            )
        login = request.session.get("pending_login")
        secret = request.session.get("pending_totp_secret")
        if not login or not secret:
            return Response(
                {"detail": "Сначала начните первый вход"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = FirstLoginCompleteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if not pyotp.TOTP(secret).verify(data["totp_code"], valid_window=1):
            return Response(
                {"totp_code": "Неверный код из приложения"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        psychologist = Psychologist.current() or Psychologist()
        psychologist.login = login
        psychologist.set_password(data["password"])
        psychologist.set_pin(data["pin"])
        psychologist.totp_secret = secret
        psychologist.is_initialized = True
        psychologist.save()

        request.session.pop("pending_login", None)
        request.session.pop("pending_totp_secret", None)
        request.session["psychologist_id"] = psychologist.pk
        _unlock(request.session)
        return Response(ProfileSerializer(psychologist).data)


class LoginView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        psychologist = Psychologist.current()
        invalid = Response(
            {"detail": "Неверный логин, пароль или код"},
            status=status.HTTP_401_UNAUTHORIZED,
        )
        if not psychologist or not psychologist.is_initialized:
            return invalid
        if psychologist.login != data["login"]:
            return invalid
        if not psychologist.check_password(data["password"]):
            return invalid
        if not pyotp.TOTP(psychologist.totp_secret).verify(data["totp_code"], valid_window=1):
            return invalid

        request.session.cycle_key()
        request.session["psychologist_id"] = psychologist.pk
        _unlock(request.session)
        return Response(ProfileSerializer(psychologist).data)


class UnlockView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        if not request.session.get("psychologist_id"):
            return Response(status=status.HTTP_401_UNAUTHORIZED)
        serializer = UnlockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        psychologist = Psychologist.current()
        if not psychologist or not psychologist.check_pin(serializer.validated_data["pin"]):
            return Response(
                {"detail": "Неверный ПИН-код"}, status=status.HTTP_400_BAD_REQUEST
            )
        _unlock(request.session)
        return Response({"detail": "ok"})


class LogoutView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        request.session.flush()
        return Response({"detail": "ok"})


class SettingsView(APIView):
    permission_classes = [IsUnlockedPsychologist]

    def get(self, request):
        return Response(ProfileSerializer(request.user).data)

    def patch(self, request):
        serializer = SettingsSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class ChangePasswordView(APIView):
    permission_classes = [IsUnlockedPsychologist]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if not request.user.check_password(data["current_password"]):
            return Response(
                {"current_password": "Текущий пароль неверен"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.set_password(data["new_password"])
        request.user.save(update_fields=["password_hash", "updated_at"])
        return Response({"detail": "ok"})


class ChangePinView(APIView):
    permission_classes = [IsUnlockedPsychologist]

    def post(self, request):
        serializer = ChangePinSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if not request.user.check_password(data["current_password"]):
            return Response(
                {"current_password": "Текущий пароль неверен"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.set_pin(data["new_pin"])
        request.user.save(update_fields=["pin_hash", "updated_at"])
        return Response({"detail": "ok"})
