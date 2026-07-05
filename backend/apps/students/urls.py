from rest_framework.routers import DefaultRouter

from .views import PortfolioEntryViewSet, PrivateNoteViewSet, TrackedStudentViewSet

router = DefaultRouter()
router.register("students", TrackedStudentViewSet, basename="student")
router.register("notes", PrivateNoteViewSet, basename="note")
router.register("portfolio", PortfolioEntryViewSet, basename="portfolio")

urlpatterns = router.urls
