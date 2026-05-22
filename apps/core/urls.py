from django.urls import path

from . import views


app_name = "core"

urlpatterns = [
    path("start/", views.role_landing, name="role_landing"),
    path("", views.home, name="home"),
]
