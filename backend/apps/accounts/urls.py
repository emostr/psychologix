from django.urls import path

from . import views

urlpatterns = [
    path("csrf/", views.CsrfView.as_view()),
    path("status/", views.StatusView.as_view()),
    path("first-login/start/", views.FirstLoginStartView.as_view()),
    path("first-login/complete/", views.FirstLoginCompleteView.as_view()),
    path("login/", views.LoginView.as_view()),
    path("unlock/", views.UnlockView.as_view()),
    path("logout/", views.LogoutView.as_view()),
    path("settings/", views.SettingsView.as_view()),
    path("settings/password/", views.ChangePasswordView.as_view()),
    path("settings/pin/", views.ChangePinView.as_view()),
]
