from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health(request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health),
    path("api/auth/", include("apps.accounts.urls")),
    path("api/", include("apps.classes.urls")),
    path("api/", include("apps.students.urls")),
    path("api/", include("apps.assessments.urls")),
    path("api/", include("apps.submissions.urls")),
    path("api/analytics/", include("apps.analytics.urls")),
]
