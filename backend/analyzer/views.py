from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.authentication import APIKeyAuthentication

from .serializers import EmailAnalysisInputSerializer
from .services import analyze_email


def _execute_analysis(data) -> dict:
    serializer = EmailAnalysisInputSerializer(data=data)
    serializer.is_valid(raise_exception=True)
    return analyze_email(
        subject=serializer.validated_data["subject"],
        body=serializer.validated_data["body"],
        has_links=serializer.validated_data["has_links"],
        has_attachments=serializer.validated_data["has_attachments"],
    )


class WebAnalyzeEmailView(APIView):
    """Endpoint usado por la segunda vista de la app web (usuario logueado por sesión)."""

    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        result = _execute_analysis(request.data)
        return Response(result)


class PublicAPIAnalyzeEmailView(APIView):
    """
    API externa automatizada: realiza el mismo análisis que la vista manual,
    pero exige el API Key del usuario en X-API-Key o Authorization: Bearer <API_KEY>.
    """

    authentication_classes = [APIKeyAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        result = _execute_analysis(request.data)
        return Response(result)
