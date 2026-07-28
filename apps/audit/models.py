from django.db import models
from django.conf import settings

class AuditAction(models.TextChoices):
    LOGIN = "LOGIN", "Login"
    LOGOUT = "LOGOUT", "Logout"
    REGISTER = "REGISTER", "Register"
    PROFILE_UPDATED = "PROFILE_UPDATED", "Profile Updated"
    PASSWORD_CHANGED = "PASSWORD_CHANGED", "Password Changed"
    PASSWORD_RESET = "PASSWORD_RESET", "Password Reset"
    USER_CREATED = "USER_CREATED", "User Created"
    USER_UPDATED = "USER_UPDATED", "User Updated"
    USER_DELETED = "USER_DELETED", "User Deleted"
    USER_ACTIVATED = "USER_ACTIVATED", "User Activated"
    USER_DEACTIVATED = "USER_DEACTIVATED", "User Deactivated"
    USER_LOCKED = "USER_LOCKED", "User Locked"
    USER_UNLOCKED = "USER_UNLOCKED", "User Unlocked"

class AuditLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="audit_logs")
    action = models.CharField(max_length=50, choices=AuditAction.choices)
    description = models.TextField()
    method = models.CharField(max_length=10, blank=True)
    endpoint = models.CharField(max_length=255, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    status = models.BooleanField(default=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "audit_logs"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} - {self.created_at}"