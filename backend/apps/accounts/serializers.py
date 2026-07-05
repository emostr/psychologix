from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import Psychologist


def check_password_strength(password: str) -> None:
    try:
        validate_password(password)
    except DjangoValidationError as exc:
        raise serializers.ValidationError({"password": list(exc.messages)})


class FirstLoginStartSerializer(serializers.Serializer):
    login = serializers.CharField(max_length=64)


class FirstLoginCompleteSerializer(serializers.Serializer):
    password = serializers.CharField(min_length=8, write_only=True)
    password_confirm = serializers.CharField(write_only=True)
    pin = serializers.RegexField(r"^\d{4,8}$", write_only=True)
    totp_code = serializers.RegexField(r"^\d{6}$")

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Пароли не совпадают"})
        check_password_strength(attrs["password"])
        return attrs


class LoginSerializer(serializers.Serializer):
    login = serializers.CharField(max_length=64)
    password = serializers.CharField(write_only=True)
    totp_code = serializers.RegexField(r"^\d{6}$")


class UnlockSerializer(serializers.Serializer):
    pin = serializers.CharField(write_only=True)


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(min_length=8, write_only=True)
    new_password_confirm = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError({"new_password_confirm": "Пароли не совпадают"})
        try:
            validate_password(attrs["new_password"])
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"new_password": list(exc.messages)})
        return attrs


class ChangePinSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_pin = serializers.RegexField(r"^\d{4,8}$", write_only=True)


class SettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Psychologist
        fields = ["login", "theme", "accent", "notifications"]
        extra_kwargs = {"login": {"required": False}}


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Psychologist
        fields = ["login", "theme", "accent", "notifications"]
