import os
from django.db import transaction
from .audit_service import AuditService
from apps.audit.models import AuditAction

class ProfileService:
    @staticmethod
    @transaction.atomic
    def update_profile(request, user, validated_data):
        for field, value in validated_data.items():
            setattr(user, field, value)
        user.save()
        AuditService.log(request=request, user=user, action=AuditAction.PROFILE_UPDATED, description="profile updated", metadata={ "changed_field":list(validated_data.keys()) })
        return user

    @staticmethod
    @transaction.atomic
    def upload_photo(user, image):
        if user.profile_picture:
            if os.path.isfile(user.profile_picture.path):
                os.remove(user.profile_picture.path)

        user.profile_picture = image
        user.save()
        return user

    @staticmethod
    @transaction.atomic
    def delete_photo(user):
        if user.profile_picture:
            if os.path.isfile(user.profile_picture.path):
                os.remove(user.profile_picture.path)

            user.profile_picture = None
            user.save()