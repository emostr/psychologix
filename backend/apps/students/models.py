from django.db import models

from apps.classes.models import SchoolClass


class TrackedStudent(models.Model):
    first_name = models.CharField(max_length=64)
    last_name = models.CharField(max_length=64)
    school_class = models.ForeignKey(
        SchoolClass,
        related_name="tracked_students",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    date_of_birth = models.DateField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name"]

    @property
    def full_name(self) -> str:
        return f"{self.last_name} {self.first_name}".strip()

    def __str__(self) -> str:
        return self.full_name


class PortfolioEntryType(models.TextChoices):
    NOTE = "NOTE", "Заметка"
    TAG = "TAG", "Тег"
    FILE = "FILE", "Файл"


class PortfolioEntry(models.Model):
    student = models.ForeignKey(
        TrackedStudent, related_name="portfolio_entries", on_delete=models.CASCADE
    )
    type = models.CharField(max_length=16, choices=PortfolioEntryType.choices)
    content = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["student"])]


class PrivateNote(models.Model):
    student = models.ForeignKey(
        TrackedStudent, related_name="private_notes", on_delete=models.CASCADE
    )
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["student"])]
