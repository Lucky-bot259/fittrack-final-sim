from django import forms
from django.contrib.auth.models import User

from .models import AttendanceLog


class BootstrapModelFormMixin:
    def _apply_bootstrap(self):
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs.setdefault("class", "form-select")
            else:
                field.widget.attrs.setdefault("class", "form-control")


class AttendanceLogForm(BootstrapModelFormMixin, forms.ModelForm):
    class Meta:
        model = AttendanceLog
        fields = ("member", "check_in_at", "check_out_at", "source", "notes")
        widgets = {
            "check_in_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "check_out_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["member"].queryset = User.objects.filter(groups__name="Member", is_active=True).order_by(
            "username"
        ).distinct()
        self._apply_bootstrap()

    def clean(self):
        cleaned_data = super().clean()
        check_in_at = cleaned_data.get("check_in_at")
        check_out_at = cleaned_data.get("check_out_at")
        if check_in_at and check_out_at and check_out_at <= check_in_at:
            raise forms.ValidationError("Check-out time must be later than check-in time.")
        return cleaned_data
