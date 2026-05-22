"""Shared template context for navigation and role display."""

from .permissions import primary_role


NAV_MODULES = [
    {"label": "Accounts", "url_name": "accounts:index", "app": "accounts", "roles": ["Admin"]},
    {"label": "Memberships", "url_name": "memberships:index", "app": "memberships", "roles": ["Admin", "Staff", "Member"]},
    {"label": "Coaching", "url_name": "coaching:index", "app": "coaching", "roles": ["Admin", "Staff", "Coach", "Member"]},
    {"label": "Facilities", "url_name": "facilities:index", "app": "facilities", "roles": ["Admin", "Staff", "Member"]},
    {"label": "Attendance", "url_name": "attendance:index", "app": "attendance", "roles": ["Admin", "Staff", "Coach", "Member"]},
    {"label": "Inventory", "url_name": "inventory:index", "app": "inventory", "roles": ["Admin", "Staff"]},
    {"label": "Feedback", "url_name": "feedbacks:index", "app": "feedbacks", "roles": ["Admin", "Staff", "Coach", "Member"]},
    {
        "label": "Notifications",
        "url_name": "notifications_app:index",
        "app": "notifications_app",
        "roles": ["Admin", "Staff", "Coach", "Member"],
    },
    {"label": "Analytics", "url_name": "analytics_app:index", "app": "analytics_app", "roles": ["Admin", "Staff"]},
    {"label": "Gym Actions", "url_name": "gym_actions:index", "app": "gym_actions", "roles": ["Admin"]},
]


def module_visible_for_role(module, role):
    if role == "Admin":
        return True
    if role == "Guest":
        return False
    return role in module["roles"]


def navigation_context(request):
    role = primary_role(request.user)
    return {
        "nav_modules": [module for module in NAV_MODULES if module_visible_for_role(module, role)],
        "current_role": role,
    }
