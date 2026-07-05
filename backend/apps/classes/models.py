from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class SchoolClass(models.Model):
    number = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(11)]
    )
    letter = models.CharField(max_length=1)
    student_count = models.PositiveSmallIntegerField(default=0)
    homeroom_teacher = models.CharField(max_length=128, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["number", "letter"], name="unique_class")
        ]
        ordering = ["number", "letter"]

    @property
    def name(self) -> str:
        return f"{self.number}{self.letter}"

    def __str__(self) -> str:
        return self.name
