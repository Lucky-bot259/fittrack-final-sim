from django.urls import path

from . import views


app_name = "feedbacks"

urlpatterns = [
    path("", views.index, name="index"),
    path("submit/", views.feedback_submit, name="feedback_submit"),
    path("<int:pk>/", views.feedback_detail, name="feedback_detail"),
    path("<int:pk>/review/", views.feedback_review, name="feedback_review"),
    path("<int:pk>/delete/", views.feedback_delete, name="feedback_delete"),
]
