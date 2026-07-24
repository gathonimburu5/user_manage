from rest_framework.permissions import BasePermission
from services.permission_service import PermissionService

class HasPermission(BasePermission):
    permission_code = None

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if not self.permission_code:
            return False
        return PermissionService.has_permission(request.user, self.permission_code)