from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .models import UserProfile


class APIKeyAuthentication(BaseAuthentication):
    """
    Autenticación mediante API Key enviada en la cabecera:
      - X-API-Key: pf_...
      - Authorization: Bearer pf_...
    """

    keyword = "Bearer"

    def authenticate(self, request):
        api_key = request.META.get("HTTP_X_API_KEY", "").strip()

        if not api_key:
            auth_header = request.META.get("HTTP_AUTHORIZATION", "").strip()
            if auth_header:
                parts = auth_header.split()
                if len(parts) == 2 and parts[0].lower() == self.keyword.lower():
                    api_key = parts[1].strip()
                else:
                    raise AuthenticationFailed(
                        "Formato de cabecera Authorization inválido. Use 'Authorization: Bearer <API_KEY>' o 'X-API-Key: <API_KEY>'."
                    )

        if not api_key:
            return None

        profile = (
            UserProfile.objects.select_related("user")
            .filter(api_key=api_key)
            .first()
        )
        if profile is None:
            raise AuthenticationFailed("API Key inválida o revocada.")

        if not profile.user.is_active:
            raise AuthenticationFailed("La cuenta de usuario asociada está inactiva.")

        return (profile.user, profile)

    def authenticate_header(self, request):
        return 'Bearer realm="phishing-fisher-api"'
