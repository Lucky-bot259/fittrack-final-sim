from django.contrib import admin

from .models import InventoryItem


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "quantity", "reorder_level", "unit", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("name", "supplier")
