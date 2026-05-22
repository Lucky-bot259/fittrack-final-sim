from django import forms
from django.contrib.auth.models import User

from .models import Facility, VenueBooking


class BootstrapModelFormMixin:
    def _apply_bootstrap(self):
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault("class", "form-check-input")
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.setdefault("class", "form-select")
            else:
                field.widget.attrs.setdefault("class", "form-control")


class FacilityForm(BootstrapModelFormMixin, forms.ModelForm):
    class Meta:
        model = Facility
        fields = ("name", "location", "capacity", "description", "opens_at", "closes_at", "is_active")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 3}),
            "opens_at": forms.TimeInput(attrs={"type": "time"}),
            "closes_at": forms.TimeInput(attrs={"type": "time"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["capacity"].widget.attrs.update({"min": "1"})
        self._apply_bootstrap()

    def clean_capacity(self):
        capacity = self.cleaned_data["capacity"]
        if capacity < 1:
            raise forms.ValidationError("Capacity must be at least one.")
        return capacity

    def clean(self):
        cleaned_data = super().clean()
        opens_at = cleaned_data.get("opens_at")
        closes_at = cleaned_data.get("closes_at")
        if opens_at and closes_at and opens_at >= closes_at:
            raise forms.ValidationError("Opening time must be earlier than closing time.")
        return cleaned_data


class VenueBookingForm(BootstrapModelFormMixin, forms.ModelForm):
    class Meta:
        model = VenueBooking
        fields = ("member", "facility", "booking_date", "start_time", "end_time", "status", "purpose", "notes")
        widgets = {
            "booking_date": forms.DateInput(attrs={"type": "date"}),
            "start_time": forms.TimeInput(attrs={"type": "time"}),
            "end_time": forms.TimeInput(attrs={"type": "time"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        member_users = User.objects.filter(groups__name="Member", is_active=True).order_by("username").distinct()
        if not member_users.exists():
            member_users = User.objects.filter(is_active=True).order_by("username")
        if "member" in self.fields:
            self.fields["member"].queryset = member_users
        self.fields["facility"].queryset = Facility.objects.filter(is_active=True).order_by("name")
        if self.instance and self.instance.pk:
            self.fields["facility"].queryset = Facility.objects.order_by("name")
        self._apply_bootstrap()

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")
        if start_time and end_time and start_time >= end_time:
            raise forms.ValidationError("Booking start time must be earlier than end time.")
        return cleaned_data


class MemberVenueBookingForm(VenueBookingForm):
    class Meta(VenueBookingForm.Meta):
        fields = ("facility", "booking_date", "start_time", "end_time", "purpose", "notes")
