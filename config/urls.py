"""URL configuration for the FitTrack final simulation."""
from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("admin/", admin.site.urls),
    path("auth/", include("django.contrib.auth.urls")),
    path("", include("apps.core.urls")),
    path("accounts/", include("apps.accounts.urls")),
    path("memberships/", include("apps.memberships.urls")),
    path("coaching/", include("apps.coaching.urls")),
    path("facilities/", include("apps.facilities.urls")),
    path("attendance/", include("apps.attendance.urls")),
    path("inventory/", include("apps.inventory.urls")),
    path("feedbacks/", include("apps.feedbacks.urls")),
    path("notifications/", include("apps.notifications_app.urls")),
    path("analytics/", include("apps.analytics_app.urls")),
    path("gym-actions/", include("apps.gym_actions.urls")),
]
