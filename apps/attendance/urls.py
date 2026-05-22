from django.urls import path

from . import views


app_name = "attendance"

urlpatterns = [
    path("", views.index, name="index"),
    path("create/", views.attendance_create, name="attendance_create"),
    path("<int:pk>/edit/", views.attendance_update, name="attendance_update"),
    path("<int:pk>/delete/", views.attendance_delete, name="attendance_delete"),
]
