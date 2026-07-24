from apps.audit.models import AuditLog

class AuditService:
    @staticmethod
    def log(*, request=None, user=None, action, description, status=True, metadata=None):
        AuditLog.objects.create(
            user=user,
            action=action,
            description=description,
            method=request.method if request else "",
            endpoint=request.path if request else "",
            ip_address=AuditService.get_client_ip(request),
            user_agent=request.META.get("HTTP_USER_AGENT", "") if request else "",
            status=status,
            metadata=metadata or {},
        )

    @staticmethod
    def get_client_ip(request):
        if not request:
            return None

        forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
        if forwarded:
            return forwarded.split(",")[0].split()
        return request.META.get("REMOTE_ADDR")