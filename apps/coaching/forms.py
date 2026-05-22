from django import forms
from django.contrib.auth.models import User

from .models import Appointment, CoachProfile, SessionReport


class BootstrapModelFormMixin:
    def _apply_bootstrap(self):
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault("class", "form-check-input")
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.setdefault("class", "form-select")
            else:
                field.widget.attrs.setdefault("class", "form-control")


class CoachProfileForm(BootstrapModelFormMixin, forms.ModelForm):
    class Meta:
        model = CoachProfile
        fields = ("user", "specialization", "phone", "years_experience", "bio", "is_active")
        widgets = {"bio": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assigned_user_ids = CoachProfile.objects.exclude(pk=self.instance.pk if self.instance else None).values_list(
            "user_id",
            flat=True,
        )
        coach_users = User.objects.filter(groups__name="Coach", is_active=True).exclude(id__in=assigned_user_ids)
        if self.instance and self.instance.pk:
            coach_users = coach_users | User.objects.filter(pk=self.instance.user_id)
        self.fields["user"].queryset = coach_users.order_by("username").distinct()
        self.fields["years_experience"].widget.attrs.update({"min": "0"})
        self._apply_bootstrap()

    def clean_years_experience(self):
        years_experience = self.cleaned_data["years_experience"]
        if years_experience < 0:
            raise forms.ValidationError("Years of experience cannot be negative.")
        return years_experience


class AppointmentForm(BootstrapModelFormMixin, forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ("member", "coach", "appointment_date", "start_time", "end_time", "status", "focus_area", "notes")
        widgets = {
            "appointment_date": forms.DateInput(attrs={"type": "date"}),
            "start_time": forms.TimeInput(attrs={"type": "time"}),
            "end_time": forms.TimeInput(attrs={"type": "time"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "member" in self.fields:
            self.fields["member"].queryset = User.objects.filter(
                groups__name="Member",
                is_active=True,
            ).order_by("username").distinct()
        self.fields["coach"].queryset = CoachProfile.objects.filter(is_active=True).select_related("user")
        if self.instance and self.instance.pk:
            self.fields["coach"].queryset = CoachProfile.objects.select_related("user")
        self._apply_bootstrap()

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")
        if start_time and end_time and start_time >= end_time:
            raise forms.ValidationError("Appointment start time must be earlier than end time.")
        return cleaned_data


class MemberAppointmentForm(AppointmentForm):
    class Meta(AppointmentForm.Meta):
        fields = ("coach", "appointment_date", "start_time", "end_time", "focus_area", "notes")


class SessionReportForm(BootstrapModelFormMixin, forms.ModelForm):
    class Meta:
        model = SessionReport
        fields = ("summary", "progress_notes", "recommendations")
        widgets = {
            "summary": forms.Textarea(attrs={"rows": 4}),
            "progress_notes": forms.Textarea(attrs={"rows": 3}),
            "recommendations": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()
