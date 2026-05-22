from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.core.permissions import primary_role, role_required, user_has_role
from apps.gym_actions.services import log_audit_event

from .forms import NotificationForm
from .models import Notification


def _is_manager(user):
    return user_has_role(user, ["Admin", "Staff"])


def _notification_queryset_for(user):
    queryset = Notification.objects.select_related("recipient")
    if _is_manager(user):
        return queryset
    return queryset.filter(recipient=user)


@role_required("Admin", "Staff", "Coach", "Member")
def index(request):
    notifications = _notification_queryset_for(request.user)
    context = {
        "title": "Notifications",
        "current_role": primary_role(request.user),
        "is_manager": _is_manager(request.user),
        "notifications": notifications,
        "notification_count": notifications.count(),
        "unread_count": notifications.filter(is_read=False).count(),
    }
    return render(request, "notifications_app/index.html", context)


@role_required("Admin", "Staff")
def notification_create(request):
    form = NotificationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        notification = form.save()
        log_audit_event(
            actor=request.user,
            action="create",
            module="Notifications",
            target=notification,
            target_label=notification.title,
            message=f"Created notification for {notification.recipient.username}.",
        )
        messages.success(request, f"Notification sent to {notification.recipient.username}.")
        return redirect("notifications_app:index")
    return render(request, "notifications_app/notification_form.html", {"form": form, "title": "Create Notification"})


@role_required("Admin", "Staff", "Coach", "Member")
@require_POST
def notification_mark_read(request, pk):
    notification = get_object_or_404(_notification_queryset_for(request.user), pk=pk)
    notification.is_read = True
    notification.save(update_fields=["is_read"])
    messages.success(request, "Notification marked as read.")
    return redirect("notifications_app:index")


@role_required("Admin", "Staff", "Coach", "Member")
@require_POST
def notification_mark_unread(request, pk):
    notification = get_object_or_404(_notification_queryset_for(request.user), pk=pk)
    notification.is_read = False
    notification.save(update_fields=["is_read"])
    messages.success(request, "Notification marked as unread.")
    return redirect("notifications_app:index")


@role_required("Admin", "Staff")
def notification_delete(request, pk):
    notification = get_object_or_404(Notification, pk=pk)
    if request.method == "POST":
        notification_label = notification.title
        notification_pk = notification.pk
        notification.delete()
        log_audit_event(
            actor=request.user,
            action="delete",
            module="Notifications",
            target_label=notification_label,
            target_reference=notification_pk,
            message=f"Deleted notification: {notification_label}.",
        )
        messages.success(request, "Notification was deleted.")
        return redirect("notifications_app:index")
    return render(request, "notifications_app/notification_delete_confirm.html", {"notification": notification})
