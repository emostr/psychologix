from rest_framework import viewsets

from .models import Test
from .serializers import TestListSerializer, TestSerializer


class TestViewSet(viewsets.ModelViewSet):
    def get_queryset(self):
        return (
            Test.objects.filter(deleted_at__isnull=True)
            .prefetch_related("questions", "interpretations")
            .all()
        )

    def get_serializer_class(self):
        if self.action == "list":
            return TestListSerializer
        return TestSerializer
