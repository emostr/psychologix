from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import AssignmentViewSet, SubmissionViewSet, SubmitView, TakeView

router = DefaultRouter()
router.register("assignments", AssignmentViewSet, basename="assignment")
router.register("submissions", SubmissionViewSet, basename="submission")

urlpatterns = [
    path("take/<str:code>/", TakeView.as_view()),
    path("take/<str:code>/submit/", SubmitView.as_view()),
    *router.urls,
]
