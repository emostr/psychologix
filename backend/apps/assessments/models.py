from django.db import models


class QuestionType(models.TextChoices):
    SINGLE_CHOICE = "SINGLE_CHOICE", "Один вариант"
    MULTIPLE_CHOICE = "MULTIPLE_CHOICE", "Несколько вариантов"
    SCALE = "SCALE", "Шкала"
    TEXT = "TEXT", "Текст"


class Test(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    instructions = models.TextField(blank=True)
    is_published = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


class Question(models.Model):
    test = models.ForeignKey(Test, related_name="questions", on_delete=models.CASCADE)
    text = models.TextField()
    order = models.PositiveIntegerField(default=0)
    type = models.CharField(max_length=20, choices=QuestionType.choices)
    options = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ["order"]
        indexes = [models.Index(fields=["test"])]

    def __str__(self) -> str:
        return self.text[:50]


class Interpretation(models.Model):
    test = models.ForeignKey(Test, related_name="interpretations", on_delete=models.CASCADE)
    min_score = models.IntegerField()
    max_score = models.IntegerField()
    text = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        indexes = [models.Index(fields=["test"])]

    def __str__(self) -> str:
        return f"{self.min_score}-{self.max_score}"
