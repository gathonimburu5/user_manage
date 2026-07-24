from django.contrib.auth.hashers import check_password
from apps.accounts.models import PasswordResetToken, User
from django.db import transaction
from .audit_service import AuditService
from apps.audit.models import AuditAction

class PasswordService:

    @staticmethod
    @transaction.atomic
    def change_password(request, user, old_password, new_password):
        if not check_password(old_password, user.password):
            raise ValueError("Old password is incorrect.")

        user.set_password(new_password)
        user.save()
        AuditService.log(request=request, user=user, action=AuditAction.PASSWORD_CHANGED, description="password changed")
        return user

    @staticmethod
    @transaction.atomic
    def forgot_password(request, email):
        try:
            user = User.objects.get(email=email)
        except user.DoesNotExist:
            return

        PasswordResetToken.objects.filter(user=user, is_used=False).delete()
        token = PasswordResetToken.objects.create(user=user)
        # update to sent email here
        return token

    @staticmethod
    @transaction.atomic
    def reset_password(token, password):
        reset = PasswordResetToken.objects.get(token=token, is_used=False)
        if reset.is_expired:
            raise ValueError("reset token expired.")

        user = reset.user
        user.set_password(password)
        user.save()
        reset.is_used = True
        reset.save()
        return user