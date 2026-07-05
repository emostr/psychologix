from django.db import transaction
from rest_framework import serializers

from .models import Interpretation, Question, Test


class QuestionSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)

    class Meta:
        model = Question
        fields = ["id", "text", "order", "type", "options"]


class InterpretationSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)

    class Meta:
        model = Interpretation
        fields = ["id", "min_score", "max_score", "text", "order"]

    def validate(self, attrs):
        if attrs["min_score"] > attrs["max_score"]:
            raise serializers.ValidationError("Минимум не может быть больше максимума")
        return attrs


class TestListSerializer(serializers.ModelSerializer):
    questions_count = serializers.IntegerField(source="questions.count", read_only=True)

    class Meta:
        model = Test
        fields = [
            "id",
            "title",
            "description",
            "is_published",
            "questions_count",
            "created_at",
            "updated_at",
        ]


class TestSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True)
    interpretations = InterpretationSerializer(many=True, required=False)

    class Meta:
        model = Test
        fields = [
            "id",
            "title",
            "description",
            "instructions",
            "is_published",
            "questions",
            "interpretations",
            "created_at",
            "updated_at",
        ]

    def _sync_children(self, test, model, related_name, items):
        keep_ids = []
        for index, item in enumerate(items):
            item_id = item.pop("id", None)
            item["order"] = item.get("order", index)
            instance = None
            if item_id:
                instance = getattr(test, related_name).filter(pk=item_id).first()
            if instance:
                for field, value in item.items():
                    setattr(instance, field, value)
                instance.save()
            else:
                instance = model.objects.create(test=test, **item)
            keep_ids.append(instance.pk)
        getattr(test, related_name).exclude(pk__in=keep_ids).delete()

    @transaction.atomic
    def create(self, validated_data):
        questions = validated_data.pop("questions", [])
        interpretations = validated_data.pop("interpretations", [])
        test = Test.objects.create(**validated_data)
        self._sync_children(test, Question, "questions", questions)
        self._sync_children(test, Interpretation, "interpretations", interpretations)
        return test

    @transaction.atomic
    def update(self, instance, validated_data):
        questions = validated_data.pop("questions", None)
        interpretations = validated_data.pop("interpretations", None)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        if questions is not None:
            self._sync_children(instance, Question, "questions", questions)
        if interpretations is not None:
            self._sync_children(instance, Interpretation, "interpretations", interpretations)
        return instance
