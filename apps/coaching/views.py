from django.contrib import messages
from django.db.models import Count
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.permissions import primary_role, role_required, user_has_role
from apps.gym_actions.services import log_audit_event

from .forms import AppointmentForm, CoachProfileForm, MemberAppointmentForm, SessionReportForm
from .models import Appointment, CoachProfile, SessionReport


def _is_manager(user):
    return user_has_role(user, ["Admin", "Staff"])


def _is_coach(user):
    return primary_role(user) == "Coach"


def _appointment_queryset_for(user):
    queryset = Appointment.objects.select_related("member", "coach__user").prefetch_related("session_report")
    if _is_manager(user):
        return queryset
    if _is_coach(user):
        return queryset.filter(coach__user=user)
    return queryset.filter(member=user)


def _can_manage_appointment(user, appointment):
    return _is_manager(user) or appointment.coach.user_id == user.id


@role_required("Admin", "Staff", "Coach", "Member")
def index(request):
    is_manager = _is_manager(request.user)
    is_coach = _is_coach(request.user)
    coaches = CoachProfile.objects.select_related("user").annotate(appointment_count=Count("appointments")).order_by(
        "user__first_name",
        "user__username",
    )
    if not is_manager:
        coaches = coaches.filter(is_active=True)
    appointments = _appointment_queryset_for(request.user)

    context = {
        "title": "Coach Management",
        "current_role": primary_role(request.user),
        "is_manager": is_manager,
        "is_coach": is_coach,
        "coaches": coaches,
        "appointments": appointments,
        "coach_count": coaches.count(),
        "pending_count": appointments.filter(status=Appointment.Status.PENDING).count(),
        "completed_count": appointments.filter(status=Appointment.Status.COMPLETED).count(),
    }
    return render(request, "coaching/index.html", context)


@role_required("Admin", "Staff")
def coach_create(request):
    form = CoachProfileForm(request.POST or None)
    has_available_coach_users = form.fields["user"].queryset.exists()
    if request.method == "POST" and form.is_valid():
        coach = form.save()
        log_audit_event(
            actor=request.user,
            action="create",
            module="Coaching",
            target=coach,
            target_label=str(coach),
            message=f"Created coach profile for {coach.user.username}.",
        )
        messages.success(request, f"Coach profile for {coach.user.username} was created.")
        return redirect("coaching:index")
    return render(
        request,
        "coaching/coach_form.html",
        {
            "form": form,
            "title": "Create Coach Profile",
            "has_available_coach_users": has_available_coach_users,
        },
    )


@role_required("Admin", "Staff")
def coach_update(request, pk):
    coach = get_object_or_404(CoachProfile, pk=pk)
    form = CoachProfileForm(request.POST or None, instance=coach)
    if request.method == "POST" and form.is_valid():
        coach = form.save()
        log_audit_event(
            actor=request.user,
            action="update",
            module="Coaching",
            target=coach,
            target_label=str(coach),
            message=f"Updated coach profile for {coach.user.username}.",
        )
        messages.success(request, f"Coach profile for {coach.user.username} was updated.")
        return redirect("coaching:index")
    return render(request, "coaching/coach_form.html", {"form": form, "title": "Edit Coach Profile", "coach": coach})


@role_required("Admin", "Staff")
def coach_delete(request, pk):
    coach = get_object_or_404(CoachProfile, pk=pk)
    if request.method == "POST":
        try:
            name = str(coach)
            coach_pk = coach.pk
            coach.delete()
            log_audit_event(
                actor=request.user,
                action="delete",
                module="Coaching",
                target_label=name,
                target_reference=coach_pk,
                message=f"Deleted coach profile {name}.",
            )
            messages.success(request, f"{name} coach profile was deleted.")
        except ProtectedError:
            messages.error(request, f"{coach} has appointments and cannot be deleted.")
        return redirect("coaching:index")
    return render(request, "coaching/coach_delete_confirm.html", {"coach": coach})


@role_required("Admin", "Staff", "Member")
def appointment_create(request):
    is_manager = _is_manager(request.user)
    form_class = AppointmentForm if is_manager else MemberAppointmentForm
    form = form_class(request.POST or None)
    if request.method == "POST" and form.is_valid():
        appointment = form.save(commit=False)
        if not is_manager:
            appointment.member = request.user
            appointment.status = Appointment.Status.PENDING
        appointment.save()
        log_audit_event(
            actor=request.user,
            action="create",
            module="Appointments",
            target=appointment,
            target_label=f"{appointment.focus_area} for {appointment.member.username}",
            message=f"Created coach appointment for {appointment.member.username}.",
            metadata={"status": appointment.status},
        )
        messages.success(request, "Coach appointment was created.")
        return redirect("coaching:appointment_detail", pk=appointment.pk)
    return render(request, "coaching/appointment_form.html", {"form": form, "title": "Create Appointment"})


@role_required("Admin", "Staff", "Coach", "Member")
def appointment_detail(request, pk):
    appointment = get_object_or_404(_appointment_queryset_for(request.user), pk=pk)
    report = getattr(appointment, "session_report", None)
    return render(
        request,
        "coaching/appointment_detail.html",
        {"appointment": appointment, "report": report, "can_manage": _can_manage_appointment(request.user, appointment)},
    )


@role_required("Admin", "Staff", "Coach")
def appointment_update(request, pk):
    appointment = get_object_or_404(Appointment.objects.select_related("coach__user", "member"), pk=pk)
    old_status = appointment.status
    if not _can_manage_appointment(request.user, appointment):
        messages.error(request, "You can only update your assigned appointments.")
        return redirect("coaching:index")
    form = AppointmentForm(request.POST or None, instance=appointment)
    if _is_coach(request.user) and not _is_manager(request.user):
        form.fields["coach"].disabled = True
        form.fields["member"].disabled = True
    if request.method == "POST" and form.is_valid():
        appointment = form.save()
        action = "status_change" if old_status != appointment.status else "update"
        log_audit_event(
            actor=request.user,
            action=action,
            module="Appointments",
            target=appointment,
            target_label=f"{appointment.focus_area} for {appointment.member.username}",
            message=f"Updated coach appointment for {appointment.member.username}.",
            metadata={"old_status": old_status, "new_status": appointment.status},
        )
        messages.success(request, "Coach appointment was updated.")
        return redirect("coaching:appointment_detail", pk=appointment.pk)
    return render(request, "coaching/appointment_form.html", {"form": form, "title": "Edit Appointment", "appointment": appointment})


@role_required("Admin", "Staff", "Coach")
def appointment_complete(request, pk):
    appointment = get_object_or_404(Appointment.objects.select_related("coach__user", "member"), pk=pk)
    if not _can_manage_appointment(request.user, appointment):
        messages.error(request, "You can only complete your assigned appointments.")
        return redirect("coaching:index")
    if request.method == "POST":
        old_status = appointment.status
        appointment.status = Appointment.Status.COMPLETED
        appointment.save(update_fields=["status", "updated_at"])
        log_audit_event(
            actor=request.user,
            action="complete",
            module="Appointments",
            target=appointment,
            target_label=f"{appointment.focus_area} for {appointment.member.username}",
            message=f"Completed coach appointment for {appointment.member.username}.",
            metadata={"old_status": old_status, "new_status": appointment.status},
        )
        messages.success(request, "Appointment was marked completed.")
        return redirect("coaching:session_report_upsert", appointment_pk=appointment.pk)
    return render(request, "coaching/appointment_complete_confirm.html", {"appointment": appointment})


@role_required("Admin", "Staff")
def appointment_delete(request, pk):
    appointment = get_object_or_404(Appointment.objects.select_related("member", "coach__user"), pk=pk)
    if request.method == "POST":
        appointment_label = f"{appointment.focus_area} for {appointment.member.username}"
        appointment_pk = appointment.pk
        appointment.delete()
        log_audit_event(
            actor=request.user,
            action="delete",
            module="Appointments",
            target_label=appointment_label,
            target_reference=appointment_pk,
            message="Deleted coach appointment.",
        )
        messages.success(request, "Appointment was deleted.")
        return redirect("coaching:index")
    return render(request, "coaching/appointment_delete_confirm.html", {"appointment": appointment})


@role_required("Admin", "Staff", "Coach")
def session_report_upsert(request, appointment_pk):
    appointment = get_object_or_404(Appointment.objects.select_related("coach__user", "member"), pk=appointment_pk)
    if not _can_manage_appointment(request.user, appointment):
        messages.error(request, "You can only report on your assigned appointments.")
        return redirect("coaching:index")
    report = getattr(appointment, "session_report", None)
    report_exists = report is not None
    form = SessionReportForm(request.POST or None, instance=report)
    if request.method == "POST" and form.is_valid():
        report = form.save(commit=False)
        report.appointment = appointment
        report.authored_by = request.user
        report.save()
        if appointment.status != Appointment.Status.COMPLETED:
            appointment.status = Appointment.Status.COMPLETED
            appointment.save(update_fields=["status", "updated_at"])
        log_audit_event(
            actor=request.user,
            action="update" if report_exists else "create",
            module="Session Reports",
            target=report,
            target_label=f"Report for {appointment.focus_area}",
            message=f"Saved session report for {appointment.member.username}.",
            metadata={"appointment_id": appointment.pk},
        )
        messages.success(request, "Session report was saved.")
        return redirect("coaching:appointment_detail", pk=appointment.pk)
    return render(
        request,
        "coaching/session_report_form.html",
        {"form": form, "appointment": appointment, "title": "Session Report"},
    )
