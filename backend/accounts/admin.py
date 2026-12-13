from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user_email", "full_name", "api_key_updated_at")
    search_fields = ("user__email", "full_name", "api_key")

    def user_email(self, obj):
        return obj.user.email

    user_email.short_description = "Correo"
