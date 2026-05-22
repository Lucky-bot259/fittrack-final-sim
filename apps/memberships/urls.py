from django.urls import path

from . import views


app_name = "memberships"

urlpatterns = [
    path("", views.index, name="index"),
    path("plans/create/", views.plan_create, name="plan_create"),
    path("plans/<int:plan_pk>/apply/", views.membership_apply, name="membership_apply"),
    path("plans/<int:pk>/edit/", views.plan_update, name="plan_update"),
    path("plans/<int:pk>/delete/", views.plan_delete, name="plan_delete"),
    path("assign/", views.membership_create, name="membership_create"),
    path("records/<int:pk>/", views.membership_detail, name="membership_detail"),
    path("records/<int:pk>/edit/", views.membership_update, name="membership_update"),
    path("records/<int:pk>/delete/", views.membership_delete, name="membership_delete"),
    path("payments/create/", views.payment_create, name="payment_create"),
    path("records/<int:membership_pk>/payments/create/", views.payment_create, name="membership_payment_create"),
    path("payments/<int:pk>/edit/", views.payment_update, name="payment_update"),
    path("payments/<int:pk>/delete/", views.payment_delete, name="payment_delete"),
]
