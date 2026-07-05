from django.db.models import Avg, Count
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.assessments.models import Test
from apps.classes.models import SchoolClass
from apps.submissions.models import Assignment, TestSubmission


class OverviewView(APIView):

    def get(self, request):
        return Response(
            {
                "classes": SchoolClass.objects.count(),
                "tests": Test.objects.filter(deleted_at__isnull=True).count(),
                "assignments": Assignment.objects.count(),
                "submissions": TestSubmission.objects.count(),
                "average_score": TestSubmission.objects.aggregate(v=Avg("score"))["v"],
            }
        )


class ByClassView(APIView):

    def get(self, request):
        rows = []
        aggregates = {
            row["school_class"]: row
            for row in TestSubmission.objects.values("school_class").annotate(
                submissions=Count("id"), average=Avg("score")
            )
        }
        for school_class in SchoolClass.objects.all():
            stats = aggregates.get(school_class.id, {})
            submissions = stats.get("submissions", 0)
            coverage = 0
            if school_class.student_count:
                coverage = round(min(submissions, school_class.student_count)
                                 / school_class.student_count * 100)
            rows.append(
                {
                    "class_id": school_class.id,
                    "name": school_class.name,
                    "number": school_class.number,
                    "student_count": school_class.student_count,
                    "submissions": submissions,
                    "average_score": stats.get("average"),
                    "coverage_percent": coverage,
                }
            )
        return Response(rows)


class ByParallelView(APIView):

    def get(self, request):
        by_number = {}
        for school_class in SchoolClass.objects.all():
            entry = by_number.setdefault(
                school_class.number, {"number": school_class.number, "student_count": 0}
            )
            entry["student_count"] += school_class.student_count

        for row in TestSubmission.objects.values("school_class__number").annotate(
            submissions=Count("id"), average=Avg("score")
        ):
            number = row["school_class__number"]
            entry = by_number.setdefault(number, {"number": number, "student_count": 0})
            entry["submissions"] = row["submissions"]
            entry["average_score"] = row["average"]

        rows = []
        for number in sorted(by_number):
            entry = by_number[number]
            entry.setdefault("submissions", 0)
            entry.setdefault("average_score", None)
            rows.append(entry)
        return Response(rows)


class SchoolView(APIView):

    def get(self, request):
        distribution = list(
            TestSubmission.objects.values("test__title").annotate(
                submissions=Count("id"), average=Avg("score")
            )
        )
        total_students = sum(
            SchoolClass.objects.values_list("student_count", flat=True)
        )
        return Response(
            {
                "total_students": total_students,
                "submissions": TestSubmission.objects.count(),
                "average_score": TestSubmission.objects.aggregate(v=Avg("score"))["v"],
                "by_test": [
                    {
                        "test": row["test__title"],
                        "submissions": row["submissions"],
                        "average_score": row["average"],
                    }
                    for row in distribution
                ],
            }
        )
