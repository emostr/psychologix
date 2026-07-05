from django.contrib.auth.hashers import check_password, make_password
from django.db import models


class Psychologist(models.Model):
    login = models.CharField(max_length=64, unique=True, default="Наземнова")
    password_hash = models.CharField(max_length=255, blank=True)
    pin_hash = models.CharField(max_length=255, blank=True)
    totp_secret = models.CharField(max_length=64, blank=True)
    is_initialized = models.BooleanField(default=False)

    theme = models.CharField(max_length=16, default="system")
    accent = models.CharField(max_length=32, default="indigo")
    notifications = models.CharField(max_length=16, default="popup")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def set_password(self, raw: str) -> None:
        self.password_hash = make_password(raw)

    def check_password(self, raw: str) -> bool:
        return bool(self.password_hash) and check_password(raw, self.password_hash)

    def set_pin(self, raw: str) -> None:
        self.pin_hash = make_password(raw)

    def check_pin(self, raw: str) -> bool:
        return bool(self.pin_hash) and check_password(raw, self.pin_hash)

    @property
    def is_authenticated(self) -> bool:
        return True

    @property
    def is_anonymous(self) -> bool:
        return False

    @classmethod
    def current(cls) -> "Psychologist | None":
        return cls.objects.first()

    def __str__(self) -> str:
        return self.login
