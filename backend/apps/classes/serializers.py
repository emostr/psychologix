from rest_framework import serializers

from .models import SchoolClass


class SchoolClassSerializer(serializers.ModelSerializer):
    name = serializers.CharField(read_only=True)
    submissions_count = serializers.SerializerMethodField()

    class Meta:
        model = SchoolClass
        fields = [
            "id",
            "number",
            "letter",
            "name",
            "student_count",
            "homeroom_teacher",
            "submissions_count",
            "created_at",
        ]

    def get_submissions_count(self, obj) -> int:
        return obj.submissions.count()

    def validate_number(self, value):
        if not 1 <= value <= 11:
            raise serializers.ValidationError("Номер класса должен быть от 1 до 11")
        return value

    def validate_letter(self, value):
        letter = value.strip().upper()
        if len(letter) != 1 or not ("А" <= letter <= "Я"):
            raise serializers.ValidationError("Буква класса должна быть от А до Я")
        return letter

    def validate(self, attrs):
        number = attrs.get("number", getattr(self.instance, "number", None))
        letter = attrs.get("letter", getattr(self.instance, "letter", None))
        query = SchoolClass.objects.filter(number=number, letter=letter)
        if self.instance:
            query = query.exclude(pk=self.instance.pk)
        if query.exists():
            raise serializers.ValidationError("Такой класс уже существует")
        return attrs
