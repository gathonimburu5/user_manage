from apps.accounts.models import User
from .audit_service import AuditService
from apps.audit.models import AuditAction

class UserServices:
    @staticmethod
    def register_user(request, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)

        # setting audit logs
        AuditService.log(request=request, user=user, action=AuditAction.REGISTER, description="user registered successfully.")

        return user