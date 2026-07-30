from apps.accounts.models import User, Role

class AuthorizationService:

    @staticmethod
    def get_highest_role_priority(user):
        if user.is_superuser:
            return 999999
        priority = (
            user.roles.filter(is_active=True).order_by("-priority").value_list("priority", flat=True).first()
        )
        return priority or 0

    @staticmethod
    def can_manage_user(actor, target):
        if actor.is_superuser:
            return True
        if actor.id == target.id:
            return False
        actor_priority = (AuthorizationService.get_highest_role_priority(actor))
        target_priority = (AuthorizationService.get_highest_role_priority(target))
        return actor_priority > target_priority

    @staticmethod
    def can_assign_role(actor, role):
        if actor.is_superuser:
            return True
        actor_priority = (AuthorizationService.get_highest_role_priority(actor))
        return actor_priority > role.priority

    @staticmethod
    def can_modify_role(actor, role):
        if actor.is_superuser:
            return True
        actor_priority = (AuthorizationService.get_highest_role_priority(actor))
        return actor_priority > role.priority