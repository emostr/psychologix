import secrets

from django.db import models

from apps.assessments.models import Test
from apps.classes.models import SchoolClass


def generate_code() -> str:
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(alphabet) for _ in range(10))


class Assignment(models.Model):
    test = models.ForeignKey(Test, related_name="assignments", on_delete=models.CASCADE)
    school_class = models.ForeignKey(
        SchoolClass, related_name="assignments", on_delete=models.CASCADE
    )
    deadline = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["test"]),
            models.Index(fields=["school_class"]),
        ]

    def __str__(self) -> str:
        return f"{self.test.title} → {self.school_class.name}"


class AccessCode(models.Model):
    assignment = models.ForeignKey(
        Assignment, related_name="access_codes", on_delete=models.CASCADE
    )
    code = models.CharField(max_length=16, unique=True, default=generate_code)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["assignment"])]

    def __str__(self) -> str:
        return self.code


class TestSubmission(models.Model):
    assignment = models.ForeignKey(
        Assignment, related_name="submissions", on_delete=models.CASCADE
    )
    school_class = models.ForeignKey(
        SchoolClass, related_name="submissions", on_delete=models.CASCADE
    )
    test = models.ForeignKey(Test, related_name="submissions", on_delete=models.CASCADE)

    answers = models.JSONField(default=list)
    score = models.IntegerField(null=True, blank=True)
    interpretation = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]
        indexes = [
            models.Index(fields=["assignment"]),
            models.Index(fields=["school_class"]),
            models.Index(fields=["test"]),
        ]

    def __str__(self) -> str:
        return f"Ответ {self.id} ({self.test_id})"
