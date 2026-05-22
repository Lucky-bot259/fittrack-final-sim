from django.urls import path

from . import views


app_name = "gym_actions"

urlpatterns = [
    path("", views.index, name="index"),
]
