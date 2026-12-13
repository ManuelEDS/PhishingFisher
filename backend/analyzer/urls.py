from django.urls import path

from .views import PublicAPIAnalyzeEmailView, WebAnalyzeEmailView

urlpatterns = [
    path("analyze/", WebAnalyzeEmailView.as_view(), name="web-analyze-email"),
    path("v1/analyze/", PublicAPIAnalyzeEmailView.as_view(), name="api-v1-analyze-email"),
]
