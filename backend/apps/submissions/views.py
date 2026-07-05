from django.db import transaction
from django.http import HttpResponse
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.assessments.models import Test
from apps.assessments.scoring import pick_interpretation, score_submission
from apps.classes.models import SchoolClass

from .models import AccessCode, Assignment, TestSubmission, generate_code
from .pdf import build_codes_pdf
from .serializers import (
    AssignmentCreateSerializer,
    AssignmentSerializer,
    PrintSerializer,
    PublicQuestionSerializer,
    SubmissionSerializer,
    SubmitSerializer,
)


def _create_codes(assignment, count):
    existing = set(AccessCode.objects.values_list("code", flat=True))
    codes = []
    while len(codes) < count:
        code = generate_code()
        if code in existing:
            continue
        existing.add(code)
        codes.append(AccessCode(assignment=assignment, code=code))
    AccessCode.objects.bulk_create(codes)


class AssignmentViewSet(viewsets.ModelViewSet):
    queryset = Assignment.objects.select_related("test", "school_class").all()
    serializer_class = AssignmentSerializer
    http_method_names = ["get", "post", "delete"]

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = AssignmentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        classes = SchoolClass.objects.filter(id__in=data["class_ids"])
        created = []
        for school_class in classes:
            assignment = Assignment.objects.create(
                test=data["test"],
                school_class=school_class,
                deadline=data.get("deadline"),
            )
            _create_codes(assignment, school_class.student_count)
            created.append(assignment)
        output = AssignmentSerializer(created, many=True)
        return Response(output.data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["post"])
    def print(self, request):
        serializer = PrintSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assignments = (
            Assignment.objects.filter(id__in=serializer.validated_data["assignment_ids"])
            .select_related("test", "school_class")
            .prefetch_related("access_codes")
            .order_by("school_class__number", "school_class__letter")
        )
        groups = [
            {
                "class_name": assignment.school_class.name,
                "test_title": assignment.test.title,
                "codes": list(assignment.access_codes.values_list("code", flat=True)),
            }
            for assignment in assignments
        ]
        if not groups:
            return Response(
                {"detail": "Нет назначений для печати"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        pdf_bytes = build_codes_pdf(groups)
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="qr-codes.pdf"'
        return response


class SubmissionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SubmissionSerializer

    def get_queryset(self):
        queryset = TestSubmission.objects.select_related("test", "school_class").all()
        test = self.request.query_params.get("test")
        school_class = self.request.query_params.get("class")
        if test:
            queryset = queryset.filter(test_id=test)
        if school_class:
            queryset = queryset.filter(school_class_id=school_class)
        return queryset


class TakeView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    def get(self, request, code):
        access = (
            AccessCode.objects.select_related("assignment__test", "assignment__school_class")
            .filter(code=code)
            .first()
        )
        if access is None:
            return Response(
                {"detail": "Код недействителен или уже использован"},
                status=status.HTTP_404_NOT_FOUND,
            )
        test = access.assignment.test
        questions = test.questions.all()
        return Response(
            {
                "code": code,
                "test": {
                    "id": test.id,
                    "title": test.title,
                    "description": test.description,
                    "instructions": test.instructions,
                    "questions": PublicQuestionSerializer(questions, many=True).data,
                },
            }
        )


class SubmitView(APIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]

    @transaction.atomic
    def post(self, request, code):
        access = (
            AccessCode.objects.select_for_update()
            .select_related("assignment__test", "assignment__school_class")
            .filter(code=code)
            .first()
        )
        if access is None:
            return Response(
                {"detail": "Код недействителен или уже использован"},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = SubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        assignment = access.assignment
        test = assignment.test
        questions = list(test.questions.all())
        interpretations = list(test.interpretations.all())

        total, _detailed = score_submission(questions, serializer.validated_data["answers"])
        interpretation = pick_interpretation(interpretations, total)

        TestSubmission.objects.create(
            assignment=assignment,
            school_class=assignment.school_class,
            test=test,
            answers=serializer.validated_data["answers"],
            score=total,
            interpretation=interpretation,
        )
        access.delete()

        return Response(
            {"score": total, "interpretation": interpretation},
            status=status.HTTP_201_CREATED,
        )
