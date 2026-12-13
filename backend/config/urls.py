from django.conf import settings
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path, re_path
from django.views.generic import TemplateView


def health_check(_request):
    return JsonResponse({"status": "ok", "service": "phishing-fisher"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health_check, name="health-check"),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("analyzer.urls")),
]

if (settings.FRONTEND_DIST_DIR / "index.html").exists():
    urlpatterns += [
        re_path(
            r"^(?!api/|admin/|assets/).*$",
            TemplateView.as_view(template_name="index.html"),
            name="spa-entrypoint",
        ),
    ]
