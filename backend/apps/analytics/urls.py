from django.urls import path

from .views import ByClassView, ByParallelView, OverviewView, SchoolView

urlpatterns = [
    path("overview/", OverviewView.as_view()),
    path("classes/", ByClassView.as_view()),
    path("parallels/", ByParallelView.as_view()),
    path("school/", SchoolView.as_view()),
]
