from django.urls import path

from .views import ByClassView, OverviewView, TestDetailView, TestsView

urlpatterns = [
    path("overview/", OverviewView.as_view()),
    path("tests/", TestsView.as_view()),
    path("tests/<int:test_id>/", TestDetailView.as_view()),
    path("classes/", ByClassView.as_view()),
]
