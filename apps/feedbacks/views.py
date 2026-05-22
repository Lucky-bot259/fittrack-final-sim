from django.contrib import messages
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.permissions import primary_role, role_required, user_has_role
from apps.gym_actions.services import log_audit_event

from .forms import FeedbackReviewForm, FeedbackSubmitForm
from .models import Feedback


def _is_admin(user):
    return user_has_role(user, ["Admin"])


def _is_manager(user):
    return user_has_role(user, ["Admin", "Staff"])


def _is_coach(user):
    return primary_role(user) == "Coach"


def _feedback_queryset_for(user):
    queryset = Feedback.objects.select_related("submitted_by", "coach__user")
    if _is_manager(user):
        return queryset
    if _is_coach(user):
        return queryset.filter(category=Feedback.Category.COACHING, coach__user=user)
    return queryset.filter(submitted_by=user)


def _notify_admins(feedback):
    from apps.notifications_app.models import Notification

    recipients = (
        User.objects.filter(groups__name__in=["Admin", "Staff"], is_active=True)
        | User.objects.filter(is_superuser=True, is_active=True)
    )
    for admin in recipients.distinct():
        Notification.objects.create(
            recipient=admin,
            title="New member feedback",
            message=f"{feedback.submitted_by.username} submitted feedback: {feedback.subject}",
            level=Notification.Level.INFO,
        )


@role_required("Admin", "Staff", "Coach", "Member")
def index(request):
    feedback_entries = _feedback_queryset_for(request.user)
    selected_category = request.GET.get("category", "")
    if _is_manager(request.user) and selected_category in Feedback.Category.values:
        feedback_entries = feedback_entries.filter(category=selected_category)
    context = {
        "title": "Feedback",
        "current_role": primary_role(request.user),
        "is_admin": _is_admin(request.user),
        "is_manager": _is_manager(request.user),
        "is_coach": _is_coach(request.user),
        "feedback_entries": feedback_entries,
        "feedback_count": feedback_entries.count(),
        "new_count": feedback_entries.filter(status=Feedback.Status.NEW).count(),
        "resolved_count": feedback_entries.filter(status=Feedback.Status.RESOLVED).count(),
        "category_options": Feedback.Category.choices,
        "selected_category": selected_category,
    }
    return render(request, "feedbacks/index.html", context)


@role_required("Member")
def feedback_submit(request):
    form = FeedbackSubmitForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        feedback = form.save(commit=False)
        feedback.submitted_by = request.user
        feedback.save()
        _notify_admins(feedback)
        log_audit_event(
            actor=request.user,
            action="submit",
            module="Feedback",
            target=feedback,
            target_label=feedback.subject,
            message=f"Submitted feedback: {feedback.subject}.",
        )
        messages.success(request, "Your feedback was submitted.")
        return redirect("feedbacks:feedback_detail", pk=feedback.pk)
    return render(request, "feedbacks/feedback_form.html", {"form": form, "title": "Submit Feedback"})


@role_required("Admin", "Staff", "Coach", "Member")
def feedback_detail(request, pk):
    feedback = get_object_or_404(_feedback_queryset_for(request.user), pk=pk)
    return render(
        request,
        "feedbacks/feedback_detail.html",
        {"feedback": feedback, "is_admin": _is_admin(request.user), "is_manager": _is_manager(request.user)},
    )


@role_required("Admin", "Staff")
def feedback_review(request, pk):
    feedback = get_object_or_404(_feedback_queryset_for(request.user), pk=pk)
    old_status = feedback.status
    form = FeedbackReviewForm(request.POST or None, instance=feedback)
    if request.method == "POST" and form.is_valid():
        feedback = form.save()
        log_audit_event(
            actor=request.user,
            action="review",
            module="Feedback",
            target=feedback,
            target_label=feedback.subject,
            message=f"Reviewed feedback: {feedback.subject}.",
            metadata={"old_status": old_status, "new_status": feedback.status, "has_response": bool(feedback.response)},
        )
        messages.success(request, "Feedback review was saved.")
        return redirect("feedbacks:feedback_detail", pk=feedback.pk)
    return render(request, "feedbacks/feedback_review_form.html", {"form": form, "feedback": feedback})


@role_required("Admin")
def feedback_delete(request, pk):
    feedback = get_object_or_404(Feedback, pk=pk)
    if request.method == "POST":
        feedback_label = feedback.subject
        feedback_pk = feedback.pk
        feedback.delete()
        log_audit_event(
            actor=request.user,
            action="delete",
            module="Feedback",
            target_label=feedback_label,
            target_reference=feedback_pk,
            message=f"Deleted feedback: {feedback_label}.",
        )
        messages.success(request, "Feedback was deleted.")
        return redirect("feedbacks:index")
    return render(request, "feedbacks/feedback_delete_confirm.html", {"feedback": feedback})
