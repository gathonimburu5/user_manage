from django.core.management.base import BaseCommand
from apps.accounts.models import (Permission, Role)

PERMISSIONS = [
    ("Users", "users.view", "View Users"),
    ("Users", "users.create", "Create Users"),
    ("Users", "users.update", "Update Users"),
    ("Users", "users.delete", "Delete Users"),
    ("Users", "users.activate", "Activate Users"),
    ("Users", "users.deactivate", "Deactivate Users"),
    ("Users", "users.lock", "Lock Users"),
    ("Users", "users.unlock", "Unlock Users"),
    ("Roles", "roles.view", "View Roles"),
    ("Roles", "roles.create", "Create Roles"),
    ("Roles", "roles.update", "Update Roles"),
    ("Roles", "roles.delete", "Delete Roles"),
    ("Roles", "roles.assign", "Assign Roles"),
    ("Permissions", "permissions.view", "View Permissions",),
    ("Profile", "profile.view", "View Profile"),
    ("Profile", "profile.update", "Update Profile"),
    ("Password", "password.change", "Change Password",),
    ("Password", "password.reset", "Reset Password",),
    ("Audit", "audit.view", "View Audit Logs"),
]

class Command(BaseCommand):
    help = "Create default RBAC permissions and roles."
    def handle(self, *args, **kwargs):
        permissions = []
        for module, code, name in PERMISSIONS:
            permission, created = Permission.objects.get_or_create(code=code, defaults={"module":module, "name":name})
            permissions.append(permission)
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created permission: {code}"))

        super_admin, _ = Role.objects.get_or_create(
            name="Super Admin",
            defaults={
                "description": ("Full system access."),
                "is_system": True,
                "priority": 100,
            }
        )

        super_admin.permissions.set(permissions)

        admin, _ = Role.objects.get_or_create(
            name="Admin",
            defaults={
                "description": ("System Administrator."),
                "is_system": True,
                "priority": 80,
            }
        )

        admin.permissions.set(
            Permission.objects.filter(
                code__in=[
                    "users.view",
                    "users.create",
                    "users.update",
                    "users.activate",
                    "users.deactivate",
                    "users.lock",
                    "users.unlock",
                    "roles.view",
                    "roles.create",
                    "roles.update",
                    "roles.assign",
                    "permissions.view",
                    "audit.view",
                ]
            )
        )

        manager, _ = Role.objects.get_or_create(
            name="Manager",
            defaults={
                "description": ("Manager Access."),
                "is_system": True,
                "priority": 60,
            }
        )

        manager.permissions.set(
            Permission.objects.filter(
                code__in=[
                    "users.view",
                    "users.update",
                    "users.activate",
                    "users.deactivate",
                ]
            )
        )

        user_role, _ = Role.objects.get_or_create(
            name="User",
            defaults={
                "description": "Basic user access.",
                "is_system": True,
                "priority": 20
            }
        )

        user_role.permissions.set(
            Permission.objects.filter(
                code__in=[
                    "profile.view",
                    "profile.update",
                    "password.change",
                ]
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                "RBAC setup completed successfully."
            )
        )