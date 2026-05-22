from django.contrib import messages
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.core.permissions import primary_role, role_required, user_has_role
from apps.gym_actions.services import log_audit_event

from .forms import AttendanceLogForm
from .models import AttendanceLog


def _is_manager(user):
    return user_has_role(user, ["Admin", "Staff"])


def _is_coach(user):
    return user_has_role(user, ["Coach"])


def _attendance_queryset_for(user):
    queryset = AttendanceLog.objects.select_related("member")
    if _is_manager(user) or _is_coach(user):
        return queryset
    return queryset.filter(member=user)


@role_required("Admin", "Staff", "Coach", "Member")
def index(request):
    logs = _attendance_queryset_for(request.user)
    today = timezone.localdate()
    context = {
        "title": "Attendance",
        "current_role": primary_role(request.user),
        "is_manager": _is_manager(request.user),
        "logs": logs,
        "log_count": logs.count(),
        "today_count": logs.filter(check_in_at__date=today).count(),
        "open_count": logs.filter(check_out_at__isnull=True).count(),
        "member_count": logs.values("member").distinct().count(),
    }
    return render(request, "attendance/index.html", context)


@role_required("Admin", "Staff")
def attendance_create(request):
    form = AttendanceLogForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        log = form.save()
        log_audit_event(
            actor=request.user,
            action="create",
            module="Attendance",
            target=log,
            target_label=f"Attendance for {log.member.username}",
            message=f"Created attendance log for {log.member.username}.",
        )
        messages.success(request, f"Attendance log for {log.member.username} was created.")
        return redirect("attendance:index")
    return render(request, "attendance/attendance_form.html", {"form": form, "title": "Create Attendance Log"})


@role_required("Admin", "Staff")
def attendance_update(request, pk):
    log = get_object_or_404(AttendanceLog, pk=pk)
    form = AttendanceLogForm(request.POST or None, instance=log)
    if request.method == "POST" and form.is_valid():
        log = form.save()
        log_audit_event(
            actor=request.user,
            action="update",
            module="Attendance",
            target=log,
            target_label=f"Attendance for {log.member.username}",
            message=f"Updated attendance log for {log.member.username}.",
        )
        messages.success(request, f"Attendance log for {log.member.username} was updated.")
        return redirect("attendance:index")
    return render(request, "attendance/attendance_form.html", {"form": form, "title": "Edit Attendance Log", "log": log})


@role_required("Admin", "Staff")
def attendance_delete(request, pk):
    log = get_object_or_404(AttendanceLog.objects.select_related("member"), pk=pk)
    if request.method == "POST":
        log_label = f"Attendance for {log.member.username}"
        log_pk = log.pk
        log.delete()
        log_audit_event(
            actor=request.user,
            action="delete",
            module="Attendance",
            target_label=log_label,
            target_reference=log_pk,
            message="Deleted attendance log.",
        )
        messages.success(request, "Attendance log was deleted.")
        return redirect("attendance:index")
    return render(request, "attendance/attendance_delete_confirm.html", {"log": log})
