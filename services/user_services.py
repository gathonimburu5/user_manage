from apps.accounts.models import User
from .audit_service import AuditService
from apps.audit.models import AuditAction
from django.db import transaction

class UserServices:
    @staticmethod
    def register_user(request, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        # setting audit logs
        AuditService.log(request=request, user=user, action=AuditAction.REGISTER, description="user registered successfully.")
        return user

class UserAdminServices:
    @staticmethod
    @transaction.atomic
    def create_user(request, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        AuditService.log(request=request, user=request.user, action=AuditAction.USER_CREATED, description=f"user created successfully.")
        return user

    @staticmethod
    @transaction.atomic
    def update_user(user, request, validated_data):
        for field, value in validated_data.items():
            setattr(user, field, value)
        user.save()
        AuditService.log(request=request, user=request.user, action=AuditAction.USER_UPDATED, description="user updated successfully.")
        return user

    @staticmethod
    @transaction.atomic
    def deactivate_user(request, user):
        user.is_active = False
        user.save(update_fields=["is_active", "updated_at"])
        AuditService.log(
            request=request,
            user=request.user,
            action=AuditAction.USER_DEACTIVATED,
            description=f"deactivated user {user.email}",
            metadata={
                "target_user_id":user.id,
                "operation": "DEACTIVATE"
            }
        )
        return user

    @staticmethod
    @transaction.atomic
    def activate_user(request, user):
        user.is_active = True
        user.save(update_fields=["is_active", "updated_at"])
        AuditService.log(
            request=request,
            user=request.user,
            action=AuditAction.USER_ACTIVATED,
            description=f"activated user {user.email}",
            metadata={
                "target_user_id": user.id,
                "operation": "ACTIVATED"
            }
        )
        return user

    @staticmethod
    @transaction.atomic
    def lock_user(request, user):
        user.is_locked = True
        user.save(update_fields=["is_active", "updated_at"])
        AuditService.log(
            request=request,
            user=request.user,
            action=AuditAction.USER_LOCKED,
            description=f"locked user {user.email}",
            metadata={
                "target_user_id": user.id,
                "operation": "LOCKED"
            }
        )
        return user

    @staticmethod
    @transaction.atomic
    def unlock_user(request, user):
        user.is_locked = False
        user.failed_login_attempts = 0
        user.save(update_fields=["is_locked", "failed_login_attempts", "updated_at"])
        AuditService.log(
            request=request,
            user=request.user,
            action=AuditAction.USER_UNLOCKED,
            description=f"unlocked user {user.email}",
            metadata={
                "target_user_id":user.id,
                "operation": "UNLOCKED"
            }
        )
        return user

    @staticmethod
    @transaction.atomic
    def soft_delete_user(request, user):
        user.is_deleted = True
        user.is_active = True
        user.save(update_fields=["is_deleted", "is_active", "updated_at"])
        AuditService.log(
            request=request,
            user=request.user,
            action=AuditAction.USER_DELETED,
            description=f"deleted user {user.email}",
            metadata={
                "target_user_id":user.id,
                "operation": "DELETED"
            }
        )
        return user
