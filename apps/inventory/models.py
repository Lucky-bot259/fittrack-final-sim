from django.db import models
from django.utils import timezone


class InventoryItem(models.Model):
    class Category(models.TextChoices):
        EQUIPMENT = "equipment", "Equipment"
        SUPPLIES = "supplies", "Supplies"
        CLEANING = "cleaning", "Cleaning"
        MERCHANDISE = "merchandise", "Merchandise"
        OTHER = "other", "Other"

    name = models.CharField(max_length=120, unique=True)
    category = models.CharField(max_length=30, choices=Category.choices, default=Category.SUPPLIES)
    quantity = models.PositiveIntegerField(default=0)
    reorder_level = models.PositiveIntegerField(default=5)
    unit = models.CharField(max_length=30, default="pcs")
    supplier = models.CharField(max_length=120, blank=True)
    last_restocked = models.DateField(default=timezone.localdate)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def is_low_stock(self):
        return self.quantity <= self.reorder_level
