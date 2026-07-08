from collections import Counter, defaultdict

from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.assessments.models import QuestionType, Test
from apps.assessments.scoring import test_max_score
from apps.classes.models import SchoolClass
from apps.submissions.models import Assignment, TestSubmission


def _percent(value, maximum):
    if value is None or not maximum:
        return None
    return round(value / maximum * 100, 1)


class OverviewView(APIView):
    def get(self, request):
        return Response(
            {
                "classes": SchoolClass.objects.count(),
                "tests": Test.objects.filter(deleted_at__isnull=True).count(),
                "assignments": Assignment.objects.count(),
                "submissions": TestSubmission.objects.count(),
                "total_students": sum(
                    SchoolClass.objects.values_list("student_count", flat=True)
                ),
            }
        )


class TestsView(APIView):
    def get(self, request):
        rows = []
        aggregates = {
            row["test"]: row
            for row in TestSubmission.objects.values("test").annotate(
                submissions=Count("id"), average=Avg("score")
            )
        }
        tests = Test.objects.filter(deleted_at__isnull=True).prefetch_related("questions")
        for test in tests:
            maximum = test_max_score(test.questions.all())
            stats = aggregates.get(test.id, {})
            average = stats.get("average")
            rows.append(
                {
                    "id": test.id,
                    "title": test.title,
                    "max_score": maximum,
                    "submissions": stats.get("submissions", 0),
                    "average_score": round(average, 1) if average is not None else None,
                    "average_percent": _percent(average, maximum),
                }
            )
        rows.sort(key=lambda r: (-r["submissions"], r["title"]))
        return Response(rows)


class TestDetailView(APIView):
    def get(self, request, test_id):
        test = get_object_or_404(
            Test.objects.filter(deleted_at__isnull=True).prefetch_related("questions"),
            pk=test_id,
        )
        questions = list(test.questions.all())
        maximum = test_max_score(questions)
        submissions = list(
            TestSubmission.objects.filter(test=test).select_related("school_class")
        )

        scored = [s.score for s in submissions if s.score is not None]
        overall_avg = sum(scored) / len(scored) if scored else None

        by_class = self._by_class(test, maximum)
        by_parallel = self._by_parallel(by_class)
        question_stats = self._questions(questions, submissions)

        return Response(
            {
                "test": {"id": test.id, "title": test.title},
                "max_score": maximum,
                "submissions": len(submissions),
                "average_score": round(overall_avg, 1) if overall_avg is not None else None,
                "average_percent": _percent(overall_avg, maximum),
                "by_class": by_class,
                "by_parallel": by_parallel,
                "questions": question_stats,
            }
        )

    def _by_class(self, test, maximum):
        aggregates = {
            row["school_class"]: row
            for row in TestSubmission.objects.filter(test=test)
            .values("school_class")
            .annotate(submissions=Count("id"), average=Avg("score"))
        }
        rows = []
        for school_class in SchoolClass.objects.all():
            stats = aggregates.get(school_class.id, {})
            count = stats.get("submissions", 0)
            average = stats.get("average")
            coverage = 0
            if school_class.student_count:
                coverage = round(
                    min(count, school_class.student_count)
                    / school_class.student_count
                    * 100
                )
            rows.append(
                {
                    "class_id": school_class.id,
                    "name": school_class.name,
                    "number": school_class.number,
                    "student_count": school_class.student_count,
                    "submissions": count,
                    "coverage_percent": coverage,
                    "average_score": round(average, 1) if average is not None else None,
                    "average_percent": _percent(average, maximum),
                }
            )
        return rows

    def _by_parallel(self, by_class):
        buckets = defaultdict(lambda: {"submissions": 0, "score_sum": 0.0, "score_n": 0})
        for row in by_class:
            bucket = buckets[row["number"]]
            bucket["submissions"] += row["submissions"]
            if row["average_percent"] is not None and row["submissions"]:
                bucket["score_sum"] += row["average_percent"] * row["submissions"]
                bucket["score_n"] += row["submissions"]
        rows = []
        for number in sorted(buckets):
            bucket = buckets[number]
            avg_percent = (
                round(bucket["score_sum"] / bucket["score_n"], 1)
                if bucket["score_n"]
                else None
            )
            rows.append(
                {
                    "number": number,
                    "submissions": bucket["submissions"],
                    "average_percent": avg_percent,
                }
            )
        return rows

    def _questions(self, questions, submissions):
        answers_by_question = defaultdict(list)
        for submission in submissions:
            for answer in submission.answers or []:
                answers_by_question[answer.get("question_id")].append(answer)

        result = []
        for question in questions:
            answers = answers_by_question.get(question.id, [])
            options = question.options if isinstance(question.options, dict) else {}
            entry = {
                "id": question.id,
                "text": question.text,
                "type": question.type,
                "answered": len(answers),
            }

            if question.type in (
                QuestionType.SINGLE_CHOICE,
                QuestionType.MULTIPLE_CHOICE,
            ):
                choices = options.get("choices") or []
                counter = Counter()
                for answer in answers:
                    if question.type == QuestionType.SINGLE_CHOICE:
                        index = answer.get("option_index")
                        if index is not None:
                            counter[index] += 1
                    else:
                        for index in answer.get("option_indexes") or []:
                            counter[index] += 1
                total = sum(counter.values()) or 1
                entry["choices"] = [
                    {
                        "text": choice.get("text", ""),
                        "count": counter.get(index, 0),
                        "percent": round(counter.get(index, 0) / total * 100, 1),
                    }
                    for index, choice in enumerate(choices)
                ]
            elif question.type == QuestionType.SCALE:
                low = int(options.get("min", 0) or 0)
                high = int(options.get("max", 0) or 0)
                values = [
                    a.get("scale_value")
                    for a in answers
                    if a.get("scale_value") is not None
                ]
                avg_value = sum(values) / len(values) if values else None
                span = high - low
                entry["min"] = low
                entry["max"] = high
                entry["average_value"] = (
                    round(avg_value, 2) if avg_value is not None else None
                )
                entry["average_percent"] = (
                    round((avg_value - low) / span * 100, 1)
                    if avg_value is not None and span > 0
                    else None
                )
            else:
                entry["samples"] = [
                    str(a.get("text_value", ""))
                    for a in answers
                    if str(a.get("text_value", "")).strip()
                ][:20]

            result.append(entry)
        return result


class ByClassView(APIView):
    def get(self, request):
        totals = {
            row["school_class"]: row["submissions"]
            for row in TestSubmission.objects.values("school_class").annotate(
                submissions=Count("id")
            )
        }
        rows = [
            {
                "class_id": school_class.id,
                "name": school_class.name,
                "number": school_class.number,
                "student_count": school_class.student_count,
                "submissions": totals.get(school_class.id, 0),
            }
            for school_class in SchoolClass.objects.all()
        ]
        return Response(rows)
