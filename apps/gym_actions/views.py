from django.contrib.auth.models import User
from django.shortcuts import render
from django.utils.dateparse import parse_date

from apps.core.permissions import role_required

from .models import AuditLog


@role_required("Admin")
def index(request):
    logs = AuditLog.objects.select_related("actor")

    module_filter = request.GET.get("module", "").strip()
    action_filter = request.GET.get("action", "").strip()
    actor_filter = request.GET.get("actor", "").strip()
    date_filter = request.GET.get("date", "").strip()

    if module_filter:
        logs = logs.filter(module=module_filter)
    if action_filter:
        logs = logs.filter(action=action_filter)
    if actor_filter:
        logs = logs.filter(actor_id=actor_filter)
    if date_filter:
        parsed_date = parse_date(date_filter)
        if parsed_date:
            logs = logs.filter(created_at__date=parsed_date)

    context = {
        "title": "Gym Actions and Audit Log",
        "logs": logs[:100],
        "log_count": logs.count(),
        "module_options": AuditLog.objects.order_by("module").values_list("module", flat=True).distinct(),
        "action_options": AuditLog.objects.order_by("action").values_list("action", flat=True).distinct(),
        "actor_options": User.objects.filter(audit_logs__isnull=False).distinct().order_by("username"),
        "filters": {
            "module": module_filter,
            "action": action_filter,
            "actor": actor_filter,
            "date": date_filter,
        },
    }
    return render(request, "gym_actions/index.html", context)
