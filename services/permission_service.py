
class PermissionService:
    @staticmethod
    def has_permission(user, permission_code):
        if user.is_superuser:
            return True
        return user.roles.filter(permission_code=permission_code).exists()