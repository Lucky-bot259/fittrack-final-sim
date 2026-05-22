from django.contrib import admin

from .models import Membership, MembershipPlan, PaymentRecord


@admin.register(MembershipPlan)
class MembershipPlanAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "duration_days", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ("member", "plan", "status", "start_date", "end_date")
    list_filter = ("status", "plan")
    search_fields = ("member__username", "member__first_name", "member__last_name", "plan__name")


@admin.register(PaymentRecord)
class PaymentRecordAdmin(admin.ModelAdmin):
    list_display = ("membership", "amount", "paid_on", "method", "reference_number")
    list_filter = ("method", "paid_on")
    search_fields = ("membership__member__username", "reference_number")
