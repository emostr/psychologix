from rest_framework import serializers

from .models import PortfolioEntry, PrivateNote, TrackedStudent


class PrivateNoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrivateNote
        fields = ["id", "student", "text", "created_at", "updated_at"]


class PortfolioEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = PortfolioEntry
        fields = ["id", "student", "type", "content", "created_at"]


class TrackedStudentSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    class_name = serializers.CharField(source="school_class.name", read_only=True, default=None)
    notes_count = serializers.SerializerMethodField()

    class Meta:
        model = TrackedStudent
        fields = [
            "id",
            "first_name",
            "last_name",
            "full_name",
            "school_class",
            "class_name",
            "date_of_birth",
            "notes_count",
            "created_at",
        ]

    def get_notes_count(self, obj) -> int:
        return obj.private_notes.count()
