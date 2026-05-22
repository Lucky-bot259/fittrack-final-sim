from decimal import Decimal

from django import forms
from django.contrib.auth.models import User

from .models import Membership, MembershipPlan, PaymentRecord


class BootstrapModelFormMixin:
    def _apply_bootstrap(self):
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault("class", "form-check-input")
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.setdefault("class", "form-select")
            else:
                field.widget.attrs.setdefault("class", "form-control")


class MembershipPlanForm(BootstrapModelFormMixin, forms.ModelForm):
    class Meta:
        model = MembershipPlan
        fields = ("name", "description", "price", "duration_days", "is_active")
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["price"].widget.attrs.update({"min": "0.01", "step": "0.01"})
        self.fields["duration_days"].widget.attrs.update({"min": "1"})
        self._apply_bootstrap()

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price <= Decimal("0"):
            raise forms.ValidationError("Plan price must be greater than zero.")
        return price

    def clean_duration_days(self):
        duration_days = self.cleaned_data["duration_days"]
        if duration_days < 1:
            raise forms.ValidationError("Duration must be at least one day.")
        return duration_days


class MembershipForm(BootstrapModelFormMixin, forms.ModelForm):
    class Meta:
        model = Membership
        fields = ("member", "plan", "start_date", "end_date", "status", "notes")
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        member_users = User.objects.filter(groups__name="Member", is_active=True).order_by("username").distinct()
        if not member_users.exists():
            member_users = User.objects.filter(is_active=True).order_by("username")
        self.fields["member"].queryset = member_users
        self.fields["plan"].queryset = MembershipPlan.objects.filter(is_active=True).order_by("name")
        if self.instance and self.instance.pk:
            self.fields["plan"].queryset = MembershipPlan.objects.order_by("name")
        self._apply_bootstrap()

    def clean(self):
        cleaned_data = super().clean()
        member = cleaned_data.get("member")
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")
        status = cleaned_data.get("status")
        if start_date and end_date and end_date < start_date:
            raise forms.ValidationError("Membership end date must be on or after the start date.")
        if member and status in [Membership.Status.PENDING, Membership.Status.ACTIVE]:
            existing_membership = Membership.objects.filter(
                member=member,
                status__in=[Membership.Status.PENDING, Membership.Status.ACTIVE],
            )
            if self.instance and self.instance.pk:
                existing_membership = existing_membership.exclude(pk=self.instance.pk)
            existing_membership = existing_membership.select_related("plan").first()
            if existing_membership:
                raise forms.ValidationError(
                    f"Existing plan already: {member.username} has "
                    f"{existing_membership.plan.name} marked {existing_membership.get_status_display().lower()}."
                )
        return cleaned_data


class PaymentRecordForm(BootstrapModelFormMixin, forms.ModelForm):
    class Meta:
        model = PaymentRecord
        fields = ("membership", "amount", "paid_on", "method", "reference_number", "notes")
        widgets = {
            "paid_on": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        membership = kwargs.pop("membership", None)
        super().__init__(*args, **kwargs)
        self.fields["membership"].queryset = Membership.objects.select_related("member", "plan").order_by(
            "member__username",
            "-start_date",
        )
        if membership:
            self.fields["membership"].initial = membership
        self.fields["amount"].widget.attrs.update({"min": "0.01", "step": "0.01"})
        self._apply_bootstrap()

    def clean_amount(self):
        amount = self.cleaned_data["amount"]
        if amount <= Decimal("0"):
            raise forms.ValidationError("Payment amount must be greater than zero.")
        return amount
