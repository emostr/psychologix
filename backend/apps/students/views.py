from rest_framework import viewsets

from .models import PortfolioEntry, PrivateNote, TrackedStudent
from .serializers import (
    PortfolioEntrySerializer,
    PrivateNoteSerializer,
    TrackedStudentSerializer,
)


class TrackedStudentViewSet(viewsets.ModelViewSet):
    queryset = TrackedStudent.objects.select_related("school_class").all()
    serializer_class = TrackedStudentSerializer


class PrivateNoteViewSet(viewsets.ModelViewSet):
    serializer_class = PrivateNoteSerializer

    def get_queryset(self):
        queryset = PrivateNote.objects.all()
        student = self.request.query_params.get("student")
        if student:
            queryset = queryset.filter(student_id=student)
        return queryset


class PortfolioEntryViewSet(viewsets.ModelViewSet):
    serializer_class = PortfolioEntrySerializer

    def get_queryset(self):
        queryset = PortfolioEntry.objects.all()
        student = self.request.query_params.get("student")
        if student:
            queryset = queryset.filter(student_id=student)
        return queryset
