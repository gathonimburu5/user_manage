from django.db import transaction
from apps.accounts.models import (User, Role, Permission,)

class RBACService:
    @staticmethod
    @transaction.atomic
    def create_role(*, name, description="", permissions=None):
        role = Role.objects.create(name=name, description=description)
        if permissions:
            role.permissions.set(permissions)
        return role

    @staticmethod
    @transaction.atomic
    def update_role(role, *, name=None, description=None, permissions=None, is_active=None,):
        if name is not None:
            role.name = name

        if description is not None:
            role.description = description

        if is_active is not None:
            role.is_active = is_active

        role.save()

        if permissions is not None:
            role.permissions.set(permissions)

        return role

    @staticmethod
    @transaction.atomic
    def delete_role(role):
        if role.is_system:
            raise ValueError("system roles cannot be deleted.")
        role.is_active = False
        role.save(update_fields=["is_active", "updated_at"],)
        return role

    @staticmethod
    @transaction.atomic
    def assign_role(user, role):
        user.roles.add(role)
        return user

    @staticmethod
    @transaction.atomic
    def remove_role(user, role):
        user.roles.remove(role)
        return user