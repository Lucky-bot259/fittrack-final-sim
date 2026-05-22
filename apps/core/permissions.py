"""Small role helpers for the demo application."""
from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect


def primary_role(user):
    if not user.is_authenticated:
        return "Guest"
    if user.is_superuser:
        return "Admin"
    group = user.groups.order_by("name").first()
    return group.name if group else "Member"


def user_has_role(user, allowed_roles):
    if not user.is_authenticated:
        return False
    role = primary_role(user)
    return role == "Admin" or role in allowed_roles


def role_required(*allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if not user_has_role(request.user, allowed_roles):
                messages.error(request, "Your current role cannot access that module.")
                return redirect("core:home")
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator
