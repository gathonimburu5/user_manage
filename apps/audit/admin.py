from django.contrib import admin
from .models import AuditLog

@admin.register(AuditLog)
class AuditAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "action", "status", "ip_address", "created_at",)
    search_fields = ("description", "user__email",)
    list_filter = ("action", "status",)
    readonly_fields = ("created_at",)