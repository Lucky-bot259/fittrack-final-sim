from django.shortcuts import redirect, render

from .context_processors import NAV_MODULES, module_visible_for_role
from .permissions import primary_role


def home(request):
    summaries = {
        "Accounts": {
            "title": "Accounts and Roles",
            "summary": "Manage users and role-based access for Admin, Staff, Coach, and Member demo paths.",
        },
        "Memberships": {
            "title": "Memberships",
            "summary": "Define plans, assign memberships, and prepare payment/status records.",
        },
        "Coaching": {
            "title": "Coach Management",
            "summary": "Organize coach profiles, appointments, completed sessions, and reports.",
        },
        "Facilities": {
            "title": "Facilities and Booking",
            "summary": "Maintain venues and member facility reservations.",
        },
        "Attendance": {
            "title": "Attendance",
            "summary": "Record check-ins and show attendance history for the demo database.",
        },
        "Inventory": {
            "title": "Inventory",
            "summary": "Track gym supplies, quantities, and visible low-stock states.",
        },
        "Feedback": {
            "title": "Feedback and Notifications",
            "summary": "Collect member feedback and show notification history.",
        },
        "Notifications": {
            "title": "Notifications",
            "summary": "Show database-backed notification history for each user role.",
        },
        "Analytics": {
            "title": "Analytics Dashboard",
            "summary": "Summarize module counts and operational activity for presentation.",
        },
        "Gym Actions": {
            "title": "Gym Actions and Audit Log",
            "summary": "Review important demo actions and accountability records in one Admin-only view.",
        },
    }
    role = primary_role(request.user)
    modules = []
    for module in NAV_MODULES:
        if request.user.is_authenticated and not module_visible_for_role(module, role):
            continue
        modules.append({**module, **summaries[module["label"]]})
    return render(request, "core/home.html", {"modules": modules})


def role_landing(request):
    role = primary_role(request.user)
    for module in NAV_MODULES:
        if module_visible_for_role(module, role):
            return redirect(module["url_name"])
    return redirect("core:home")

# Create your views here.
