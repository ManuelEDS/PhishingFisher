from django.urls import path

from .views import (
    CSRFView,
    LoginView,
    LogoutView,
    ProfileView,
    RegenerateAPIKeyView,
    RegisterView,
)

urlpatterns = [
    path("csrf/", CSRFView.as_view(), name="auth-csrf"),
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("me/", ProfileView.as_view(), name="auth-me"),
    path("regenerate-api-key/", RegenerateAPIKeyView.as_view(), name="auth-regenerate-api-key"),
]
