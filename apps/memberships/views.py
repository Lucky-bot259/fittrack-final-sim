from django.contrib import messages
from django.db.models import Count, Sum
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.permissions import primary_role, role_required, user_has_role
from apps.gym_actions.services import log_audit_event

from .forms import MembershipForm, MembershipPlanForm, PaymentRecordForm
from .models import Membership, MembershipPlan, PaymentRecord


def _is_manager(user):
    return user_has_role(user, ["Admin", "Staff"])


def _membership_queryset_for(user):
    queryset = Membership.objects.select_related("member", "plan").prefetch_related("payments").annotate(
        paid_total=Sum("payments__amount")
    )
    if _is_manager(user):
        return queryset
    return queryset.filter(member=user)


def _payment_queryset_for(user):
    queryset = PaymentRecord.objects.select_related("membership__member", "membership__plan")
    if _is_manager(user):
        return queryset
    return queryset.filter(membership__member=user)


@role_required("Admin", "Staff", "Member")
def index(request):
    is_manager = _is_manager(request.user)
    memberships = _membership_queryset_for(request.user)
    payments = _payment_queryset_for(request.user)
    plans = MembershipPlan.objects.annotate(member_count=Count("memberships")).order_by("name")
    if not is_manager:
        plans = plans.filter(is_active=True)
    open_membership = memberships.filter(status__in=[Membership.Status.PENDING, Membership.Status.ACTIVE]).first()
    applied_plan_ids = list(
        memberships.filter(status__in=[Membership.Status.PENDING, Membership.Status.ACTIVE]).values_list("plan_id", flat=True)
    )

    context = {
        "title": "Memberships",
        "plans": plans,
        "memberships": memberships,
        "payments": payments[:8],
        "applied_plan_ids": applied_plan_ids,
        "open_membership": open_membership,
        "is_manager": is_manager,
        "current_role": primary_role(request.user),
        "plan_count": plans.count(),
        "active_membership_count": memberships.filter(status=Membership.Status.ACTIVE).count(),
        "payment_total": payments.aggregate(total=Sum("amount"))["total"] or 0,
    }
    return render(request, "memberships/index.html", context)


@role_required("Admin", "Staff")
def plan_create(request):
    form = MembershipPlanForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        plan = form.save()
        log_audit_event(
            actor=request.user,
            action="create",
            module="Memberships",
            target=plan,
            target_label=plan.name,
            message=f"Created membership plan {plan.name}.",
        )
        messages.success(request, f"{plan.name} plan was created.")
        return redirect("memberships:index")
    return render(request, "memberships/plan_form.html", {"form": form, "title": "Create Membership Plan"})


@role_required("Admin", "Staff")
def plan_update(request, pk):
    plan = get_object_or_404(MembershipPlan, pk=pk)
    form = MembershipPlanForm(request.POST or None, instance=plan)
    if request.method == "POST" and form.is_valid():
        plan = form.save()
        log_audit_event(
            actor=request.user,
            action="update",
            module="Memberships",
            target=plan,
            target_label=plan.name,
            message=f"Updated membership plan {plan.name}.",
        )
        messages.success(request, f"{plan.name} plan was updated.")
        return redirect("memberships:index")
    return render(request, "memberships/plan_form.html", {"form": form, "title": "Edit Membership Plan", "plan": plan})


@role_required("Admin", "Staff")
def plan_delete(request, pk):
    plan = get_object_or_404(MembershipPlan, pk=pk)
    if request.method == "POST":
        try:
            name = plan.name
            plan_pk = plan.pk
            plan.delete()
            log_audit_event(
                actor=request.user,
                action="delete",
                module="Memberships",
                target_label=name,
                target_reference=plan_pk,
                message=f"Deleted membership plan {name}.",
            )
            messages.success(request, f"{name} plan was deleted.")
        except ProtectedError:
            messages.error(request, f"{plan.name} has assigned memberships and cannot be deleted.")
        return redirect("memberships:index")
    return render(request, "memberships/plan_delete_confirm.html", {"plan": plan})


@role_required("Member")
def membership_apply(request, plan_pk):
    if _is_manager(request.user):
        messages.error(request, "Managers assign memberships from the staff workflow.")
        return redirect("memberships:index")

    plan = get_object_or_404(MembershipPlan, pk=plan_pk, is_active=True)
    existing_membership = Membership.objects.filter(
        member=request.user,
        status__in=[Membership.Status.PENDING, Membership.Status.ACTIVE],
    ).select_related("plan").first()

    if request.method == "POST":
        if existing_membership:
            messages.error(
                request,
                f"Existing plan already: you already have {existing_membership.plan.name} "
                f"marked {existing_membership.get_status_display().lower()}.",
            )
            return redirect("memberships:membership_detail", pk=existing_membership.pk)
        membership = Membership.objects.create(
            member=request.user,
            plan=plan,
            status=Membership.Status.PENDING,
            notes="Member-submitted application awaiting staff approval.",
        )
        log_audit_event(
            actor=request.user,
            action="apply",
            module="Memberships",
            target=membership,
            target_label=f"{membership.member.username} - {membership.plan.name}",
            message=f"Submitted membership application for {plan.name}.",
        )
        messages.success(request, f"Your application for {plan.name} was submitted.")
        return redirect("memberships:membership_detail", pk=membership.pk)

    return render(
        request,
        "memberships/membership_apply_confirm.html",
        {"plan": plan, "existing_membership": existing_membership},
    )


@role_required("Admin", "Staff")
def membership_create(request):
    form = MembershipForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        membership = form.save()
        log_audit_event(
            actor=request.user,
            action="assign",
            module="Memberships",
            target=membership,
            target_label=f"{membership.member.username} - {membership.plan.name}",
            message=f"Assigned {membership.plan.name} membership to {membership.member.username}.",
            metadata={"status": membership.status},
        )
        messages.success(request, f"Membership assigned to {membership.member.username}.")
        return redirect("memberships:membership_detail", pk=membership.pk)
    return render(request, "memberships/membership_form.html", {"form": form, "title": "Assign Membership"})


@role_required("Admin", "Staff", "Member")
def membership_detail(request, pk):
    membership = get_object_or_404(_membership_queryset_for(request.user), pk=pk)
    payments = membership.payments.all()
    return render(
        request,
        "memberships/membership_detail.html",
        {"membership": membership, "payments": payments, "is_manager": _is_manager(request.user)},
    )


@role_required("Admin", "Staff")
def membership_update(request, pk):
    membership = get_object_or_404(Membership, pk=pk)
    old_status = membership.status
    form = MembershipForm(request.POST or None, instance=membership)
    if request.method == "POST" and form.is_valid():
        membership = form.save()
        action = "status_change" if old_status != membership.status else "update"
        log_audit_event(
            actor=request.user,
            action=action,
            module="Memberships",
            target=membership,
            target_label=f"{membership.member.username} - {membership.plan.name}",
            message=f"Updated membership for {membership.member.username}.",
            metadata={"old_status": old_status, "new_status": membership.status},
        )
        messages.success(request, f"Membership for {membership.member.username} was updated.")
        return redirect("memberships:membership_detail", pk=membership.pk)
    return render(
        request,
        "memberships/membership_form.html",
        {"form": form, "title": "Edit Membership", "membership": membership},
    )


@role_required("Admin", "Staff")
def membership_delete(request, pk):
    membership = get_object_or_404(Membership.objects.select_related("member", "plan"), pk=pk)
    if request.method == "POST":
        member_name = membership.member.username
        membership_pk = membership.pk
        plan_name = membership.plan.name
        membership.delete()
        log_audit_event(
            actor=request.user,
            action="delete",
            module="Memberships",
            target_label=f"{member_name} - {plan_name}",
            target_reference=membership_pk,
            message=f"Deleted membership for {member_name}.",
        )
        messages.success(request, f"Membership for {member_name} was deleted.")
        return redirect("memberships:index")
    return render(request, "memberships/membership_delete_confirm.html", {"membership": membership})


@role_required("Admin", "Staff")
def payment_create(request, membership_pk=None):
    membership = None
    if membership_pk:
        membership = get_object_or_404(Membership, pk=membership_pk)
    form = PaymentRecordForm(request.POST or None, membership=membership)
    if request.method == "POST" and form.is_valid():
        payment = form.save()
        log_audit_event(
            actor=request.user,
            action="create",
            module="Payments",
            target=payment,
            target_label=str(payment),
            message=f"Created payment record for {payment.membership.member.username}.",
            metadata={"amount": str(payment.amount), "method": payment.method},
        )
        messages.success(request, "Payment record was created.")
        return redirect("memberships:membership_detail", pk=payment.membership.pk)
    return render(request, "memberships/payment_form.html", {"form": form, "title": "Create Payment Record"})


@role_required("Admin", "Staff")
def payment_update(request, pk):
    payment = get_object_or_404(PaymentRecord.objects.select_related("membership"), pk=pk)
    form = PaymentRecordForm(request.POST or None, instance=payment)
    if request.method == "POST" and form.is_valid():
        payment = form.save()
        log_audit_event(
            actor=request.user,
            action="update",
            module="Payments",
            target=payment,
            target_label=str(payment),
            message=f"Updated payment record for {payment.membership.member.username}.",
            metadata={"amount": str(payment.amount), "method": payment.method},
        )
        messages.success(request, "Payment record was updated.")
        return redirect("memberships:membership_detail", pk=payment.membership.pk)
    return render(request, "memberships/payment_form.html", {"form": form, "title": "Edit Payment Record", "payment": payment})


@role_required("Admin", "Staff")
def payment_delete(request, pk):
    payment = get_object_or_404(PaymentRecord.objects.select_related("membership"), pk=pk)
    membership_pk = payment.membership.pk
    if request.method == "POST":
        payment_label = str(payment)
        payment_pk = payment.pk
        payment.delete()
        log_audit_event(
            actor=request.user,
            action="delete",
            module="Payments",
            target_label=payment_label,
            target_reference=payment_pk,
            message="Deleted payment record.",
        )
        messages.success(request, "Payment record was deleted.")
        return redirect("memberships:membership_detail", pk=membership_pk)
    return render(request, "memberships/payment_delete_confirm.html", {"payment": payment})
