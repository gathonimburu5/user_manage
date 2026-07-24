from rest_framework_simplejwt.tokens import RefreshToken
from .audit_service import AuditService
from apps.audit.models import AuditAction

class AuthService:
    @staticmethod
    def login(request, user):
        refresh = RefreshToken.for_user(user)

        # register audit trails
        AuditService.log(request=request, user=user, action=AuditAction.LOGIN, description="user logged in")
        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": {
                "id": user.id,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "profile_picture": (user.profile_picture.url if user.profile_picture else None),
            },
        }

    @staticmethod
    def logout(request, refresh_token):
        token = RefreshToken(refresh_token)
        token.blacklist()

        # register audit trails
        AuditService.log(request=request, user=request.user, action=AuditAction.LOGOUT, description="user logged out")