from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ("id", "email", "first_name", "last_name", "is_active", "is_staff")
    ordering = ("email", )
    search_fields = ("email", "first_name", "last_name")
    fieldsets = (
        (None, {
            "fields": ("email", "password")
        }),
        ("personal", {
            "fields": ("first_name", "last_name", "phone_number", "gender", "date_of_birth", "address", "profile_picture")
        }),
        ("permissions", {
            "fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")
        }),
        ("Important Dates", {
            "fields": ("last_login", "created_at", "updated_at")
        }),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "password1", "password2", "is_staff", "is_superuser",),
        }),
    )
