from django.contrib.auth import authenticate, get_user_model, login, logout
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import LoginSerializer, RegisterSerializer, serialize_user_profile

User = get_user_model()


class CSRFView(APIView):
    """Establece la cookie CSRF para peticiones desde el frontend SPA."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @method_decorator(ensure_csrf_cookie)
    def get(self, request):
        return Response({"detail": "CSRF cookie set"})


class RegisterView(APIView):
    """Registro de usuarios con correo y contraseña sin verificación; genera el API key automáticamente."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        login(request, user)
        return Response(
            {
                "message": "Usuario registrado correctamente.",
                "user": serialize_user_profile(user),
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """Inicio de sesión usando correo electrónico y contraseña."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        password = serializer.validated_data["password"]

        matched_user = User.objects.filter(email__iexact=email).first()
        user = None
        if matched_user is not None:
            user = authenticate(request, username=matched_user.username, password=password)

        if user is None:
            return Response(
                {"detail": "Credenciales inválidas. Verifica tu correo y contraseña."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        login(request, user)
        return Response(
            {
                "message": "Sesión iniciada correctamente.",
                "user": serialize_user_profile(user),
            }
        )


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({"message": "Sesión cerrada correctamente."})


class ProfileView(APIView):
    """Devuelve la información registrada del usuario junto con su API key."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"user": serialize_user_profile(request.user)})


class RegenerateAPIKeyView(APIView):
    """Genera un nuevo API key para el usuario autenticado."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_data = serialize_user_profile(request.user)
        new_key = request.user.profile.regenerate_api_key()
        user_data["api_key"] = new_key
        user_data["api_key_updated_at"] = request.user.profile.api_key_updated_at.isoformat()
        return Response(
            {
                "message": "API Key regenerada correctamente.",
                "api_key": new_key,
                "user": user_data,
            }
        )
