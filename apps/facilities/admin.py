from django.contrib import admin

from .models import Facility, VenueBooking


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "capacity", "opens_at", "closes_at", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "location")


@admin.register(VenueBooking)
class VenueBookingAdmin(admin.ModelAdmin):
    list_display = ("facility", "member", "booking_date", "start_time", "end_time", "status")
    list_filter = ("status", "facility", "booking_date")
    search_fields = ("member__username", "facility__name", "purpose")
