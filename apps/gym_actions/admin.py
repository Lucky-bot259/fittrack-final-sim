from django.contrib import admin

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "module", "target_label", "target_reference")
    list_filter = ("module", "action", "created_at")
    search_fields = ("actor__username", "module", "action", "target_label", "target_reference", "message")
    readonly_fields = ("actor", "action", "module", "target_label", "target_reference", "message", "metadata", "created_at")
    date_hierarchy = "created_at"
