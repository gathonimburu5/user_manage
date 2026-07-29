from rest_framework.permissions import BasePermission
from services.permission_service import PermissionService

class HasPermission(BasePermission):
    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        permission_codes = getattr(view, "permission_code", {})
        permission_code = permission_codes.get(request.method)
        if not permission_code:
            return False
        return request.user.roles.filter(is_active=True, permission__code=permission_code, permissions__is_active=True,).exists()