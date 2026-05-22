from django.urls import path

from . import views


app_name = "coaching"

urlpatterns = [
    path("", views.index, name="index"),
    path("coaches/create/", views.coach_create, name="coach_create"),
    path("coaches/<int:pk>/edit/", views.coach_update, name="coach_update"),
    path("coaches/<int:pk>/delete/", views.coach_delete, name="coach_delete"),
    path("appointments/create/", views.appointment_create, name="appointment_create"),
    path("appointments/<int:pk>/", views.appointment_detail, name="appointment_detail"),
    path("appointments/<int:pk>/edit/", views.appointment_update, name="appointment_update"),
    path("appointments/<int:pk>/complete/", views.appointment_complete, name="appointment_complete"),
    path("appointments/<int:pk>/delete/", views.appointment_delete, name="appointment_delete"),
    path("appointments/<int:appointment_pk>/report/", views.session_report_upsert, name="session_report_upsert"),
]
