from django.contrib import admin

from .models import Feedback


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("subject", "submitted_by", "coach", "category", "rating", "status", "created_at")
    list_filter = ("category", "status", "rating", "coach")
    search_fields = ("subject", "message", "submitted_by__username", "coach__user__username")
