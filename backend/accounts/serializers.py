import secrets
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import UserProfile

User = get_user_model()


class RegisterSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)

    def validate_full_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("El nombre completo es obligatorio.")
        return cleaned

    def validate_email(self, value):
        cleaned = value.strip().lower()
        if User.objects.filter(email__iexact=cleaned).exists():
            raise serializers.ValidationError("Ese correo electrónico ya está registrado.")
        return cleaned

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        full_name = validated_data["full_name"]
        email = validated_data["email"]

        internal_username = email if len(email) <= 150 and not User.objects.filter(username=email).exists() else f"user_{secrets.token_hex(12)}"
        user = User.objects.create_user(
            username=internal_username,
            email=email,
            password=validated_data["password"],
            first_name=full_name,
        )
        UserProfile.objects.create(
            user=user,
            full_name=full_name,
        )
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


def serialize_user_profile(user) -> dict:
    profile, _ = UserProfile.objects.get_or_create(
        user=user,
        defaults={"full_name": user.first_name or ""},
    )
    return {
        "id": user.id,
        "email": user.email,
        "full_name": profile.full_name or user.first_name,
        "date_joined": user.date_joined.isoformat(),
        "api_key": profile.api_key,
        "api_key_updated_at": profile.api_key_updated_at.isoformat(),
    }
