from django import forms
from django.contrib.auth.models import User

from .models import Notification


class BootstrapModelFormMixin:
    def _apply_bootstrap(self):
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault("class", "form-check-input")
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.setdefault("class", "form-select")
            else:
                field.widget.attrs.setdefault("class", "form-control")


class NotificationForm(BootstrapModelFormMixin, forms.ModelForm):
    class Meta:
        model = Notification
        fields = ("recipient", "title", "message", "level", "is_read")
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["recipient"].queryset = User.objects.filter(is_active=True).order_by("username")
        self._apply_bootstrap()
