from django.urls import path

from . import views


app_name = "facilities"

urlpatterns = [
    path("", views.index, name="index"),
    path("facilities/create/", views.facility_create, name="facility_create"),
    path("facilities/<int:pk>/edit/", views.facility_update, name="facility_update"),
    path("facilities/<int:pk>/delete/", views.facility_delete, name="facility_delete"),
    path("bookings/create/", views.booking_create, name="booking_create"),
    path("bookings/<int:pk>/edit/", views.booking_update, name="booking_update"),
    path("bookings/<int:pk>/delete/", views.booking_delete, name="booking_delete"),
]
