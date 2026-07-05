from rest_framework import serializers

from apps.assessments.models import Test

from .models import Assignment, TestSubmission


class AssignmentSerializer(serializers.ModelSerializer):
    test_title = serializers.CharField(source="test.title", read_only=True)
    class_name = serializers.CharField(source="school_class.name", read_only=True)
    codes_left = serializers.IntegerField(source="access_codes.count", read_only=True)
    submissions_count = serializers.IntegerField(source="submissions.count", read_only=True)

    class Meta:
        model = Assignment
        fields = [
            "id",
            "test",
            "test_title",
            "school_class",
            "class_name",
            "deadline",
            "codes_left",
            "submissions_count",
            "created_at",
        ]


class AssignmentCreateSerializer(serializers.Serializer):
    test = serializers.PrimaryKeyRelatedField(
        queryset=Test.objects.filter(deleted_at__isnull=True)
    )
    class_ids = serializers.ListField(
        child=serializers.IntegerField(), allow_empty=False
    )
    deadline = serializers.DateTimeField(required=False, allow_null=True)


class PrintSerializer(serializers.Serializer):
    assignment_ids = serializers.ListField(
        child=serializers.IntegerField(), allow_empty=False
    )


class PublicChoiceSerializer(serializers.Serializer):
    text = serializers.CharField()


class PublicQuestionSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    text = serializers.CharField()
    type = serializers.CharField()
    options = serializers.SerializerMethodField()

    def get_options(self, obj):
        options = obj.options if isinstance(obj.options, dict) else {}
        choices = options.get("choices", []) if isinstance(options, dict) else []
        public = {}
        if choices:
            public["choices"] = [{"text": c.get("text", "")} for c in choices]
        for key in ("min", "max", "min_label", "max_label"):
            if key in options:
                public[key] = options[key]
        return public


class AnswerItemSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    option_index = serializers.IntegerField(required=False, allow_null=True)
    option_indexes = serializers.ListField(
        child=serializers.IntegerField(), required=False
    )
    scale_value = serializers.IntegerField(required=False, allow_null=True)
    text_value = serializers.CharField(required=False, allow_blank=True)


class SubmitSerializer(serializers.Serializer):
    answers = AnswerItemSerializer(many=True)


class SubmissionSerializer(serializers.ModelSerializer):
    test_title = serializers.CharField(source="test.title", read_only=True)
    class_name = serializers.CharField(source="school_class.name", read_only=True)

    class Meta:
        model = TestSubmission
        fields = [
            "id",
            "test",
            "test_title",
            "school_class",
            "class_name",
            "answers",
            "score",
            "interpretation",
            "submitted_at",
        ]
