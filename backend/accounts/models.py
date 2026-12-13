import secrets
from django.conf import settings
from django.db import models
from django.utils import timezone


def generate_api_key() -> str:
    """Genera un API key seguro con prefijo identificable."""
    return f"pf_{secrets.token_hex(24)}"


class UserProfile(models.Model):
    """Perfil extendido del usuario con su API key para consumir la API."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    full_name = models.CharField(max_length=150, blank=True, default="")
    api_key = models.CharField(
        max_length=80,
        unique=True,
        db_index=True,
        default=generate_api_key,
    )
    api_key_created_at = models.DateTimeField(auto_now_add=True)
    api_key_updated_at = models.DateTimeField(default=timezone.now)

    def regenerate_api_key(self) -> str:
        """Genera un nuevo API key, reemplaza el anterior y persiste el cambio."""
        new_key = generate_api_key()
        while UserProfile.objects.filter(api_key=new_key).exists():
            new_key = generate_api_key()
        self.api_key = new_key
        self.api_key_updated_at = timezone.now()
        self.save(update_fields=["api_key", "api_key_updated_at"])
        return self.api_key

    def __str__(self) -> str:
        return f"Perfil de {self.user.email}"
