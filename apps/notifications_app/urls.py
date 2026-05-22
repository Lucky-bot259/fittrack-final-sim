from django.urls import path

from . import views


app_name = "notifications_app"

urlpatterns = [
    path("", views.index, name="index"),
    path("create/", views.notification_create, name="notification_create"),
    path("<int:pk>/read/", views.notification_mark_read, name="notification_mark_read"),
    path("<int:pk>/unread/", views.notification_mark_unread, name="notification_mark_unread"),
    path("<int:pk>/delete/", views.notification_delete, name="notification_delete"),
]
