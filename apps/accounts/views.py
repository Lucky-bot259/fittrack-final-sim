from django.contrib import messages
from django.contrib.auth.models import Group, User
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.permissions import role_required
from apps.gym_actions.services import log_audit_event

from .forms import RoleForm, UserCreateForm, UserUpdateForm


@role_required("Admin")
def index(request):
    roles = Group.objects.annotate(user_count=Count("user")).order_by("name")
    selected_role = request.GET.get("role", "")
    users = User.objects.prefetch_related("groups").order_by("username")
    if selected_role:
        users = users.filter(groups__name=selected_role).distinct()
    context = {
        "title": "Accounts and Roles",
        "users": users,
        "roles": roles,
        "selected_role": selected_role,
        "user_count": users.count(),
        "active_count": users.filter(is_active=True).count(),
        "role_count": roles.count(),
    }
    return render(request, "accounts/index.html", context)


@role_required("Admin")
def user_detail(request, pk):
    user_obj = get_object_or_404(User.objects.prefetch_related("groups"), pk=pk)
    return render(request, "accounts/user_detail.html", {"user_obj": user_obj})


@role_required("Admin")
def user_create(request):
    form = UserCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user_obj = form.save()
        log_audit_event(
            actor=request.user,
            action="create",
            module="Accounts",
            target=user_obj,
            target_label=user_obj.username,
            message=f"Created user account {user_obj.username}.",
        )
        messages.success(request, f"{user_obj.username} was created.")
        return redirect("accounts:user_detail", pk=user_obj.pk)
    return render(request, "accounts/user_form.html", {"form": form, "title": "Create User"})


@role_required("Admin")
def user_update(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    form = UserUpdateForm(request.POST or None, instance=user_obj)
    if request.method == "POST" and form.is_valid():
        user_obj = form.save()
        log_audit_event(
            actor=request.user,
            action="update",
            module="Accounts",
            target=user_obj,
            target_label=user_obj.username,
            message=f"Updated user account {user_obj.username}.",
        )
        messages.success(request, f"{user_obj.username} was updated.")
        return redirect("accounts:user_detail", pk=user_obj.pk)
    return render(request, "accounts/user_form.html", {"form": form, "title": "Edit User", "user_obj": user_obj})


@role_required("Admin")
def user_deactivate(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        if user_obj == request.user:
            messages.error(request, "You cannot deactivate your own account during the demo.")
        else:
            user_obj.is_active = False
            user_obj.save(update_fields=["is_active"])
            log_audit_event(
                actor=request.user,
                action="deactivate",
                module="Accounts",
                target=user_obj,
                target_label=user_obj.username,
                message=f"Deactivated user account {user_obj.username}.",
            )
            messages.success(request, f"{user_obj.username} was deactivated.")
        return redirect("accounts:index")
    return render(request, "accounts/user_status_confirm.html", {"user_obj": user_obj, "action": "deactivate"})


@role_required("Admin")
def user_activate(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        user_obj.is_active = True
        user_obj.save(update_fields=["is_active"])
        log_audit_event(
            actor=request.user,
            action="reactivate",
            module="Accounts",
            target=user_obj,
            target_label=user_obj.username,
            message=f"Reactivated user account {user_obj.username}.",
        )
        messages.success(request, f"{user_obj.username} was activated.")
        return redirect("accounts:index")
    return render(request, "accounts/user_status_confirm.html", {"user_obj": user_obj, "action": "activate"})


@role_required("Admin")
def role_create(request):
    form = RoleForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        role = form.save()
        log_audit_event(
            actor=request.user,
            action="create",
            module="Accounts",
            target=role,
            target_label=role.name,
            message=f"Created role group {role.name}.",
        )
        messages.success(request, f"{role.name} role was created.")
        return redirect("accounts:index")
    return render(request, "accounts/role_form.html", {"form": form, "title": "Create Role"})


@role_required("Admin")
def role_update(request, pk):
    role = get_object_or_404(Group, pk=pk)
    form = RoleForm(request.POST or None, instance=role)
    if request.method == "POST" and form.is_valid():
        role = form.save()
        log_audit_event(
            actor=request.user,
            action="update",
            module="Accounts",
            target=role,
            target_label=role.name,
            message=f"Updated role group {role.name}.",
        )
        messages.success(request, f"{role.name} role was updated.")
        return redirect("accounts:index")
    return render(request, "accounts/role_form.html", {"form": form, "title": "Edit Role", "role": role})


@role_required("Admin")
def role_delete(request, pk):
    role = get_object_or_404(Group.objects.annotate(user_count=Count("user")), pk=pk)
    if request.method == "POST":
        if role.user_count:
            messages.error(request, f"{role.name} still has assigned users and cannot be deleted.")
        else:
            name = role.name
            role_pk = role.pk
            role.delete()
            log_audit_event(
                actor=request.user,
                action="delete",
                module="Accounts",
                target_label=name,
                target_reference=role_pk,
                message=f"Deleted role group {name}.",
            )
            messages.success(request, f"{name} role was deleted.")
        return redirect("accounts:index")
    return render(request, "accounts/role_delete_confirm.html", {"role": role})
