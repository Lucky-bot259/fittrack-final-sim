from django import forms

from .models import InventoryItem


class BootstrapModelFormMixin:
    def _apply_bootstrap(self):
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault("class", "form-check-input")
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.setdefault("class", "form-select")
            else:
                field.widget.attrs.setdefault("class", "form-control")


class InventoryItemForm(BootstrapModelFormMixin, forms.ModelForm):
    class Meta:
        model = InventoryItem
        fields = (
            "name",
            "category",
            "quantity",
            "reorder_level",
            "unit",
            "supplier",
            "last_restocked",
            "notes",
            "is_active",
        )
        widgets = {
            "last_restocked": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["quantity"].widget.attrs.update({"min": "0"})
        self.fields["reorder_level"].widget.attrs.update({"min": "0"})
        self._apply_bootstrap()

    def clean_quantity(self):
        quantity = self.cleaned_data["quantity"]
        if quantity < 0:
            raise forms.ValidationError("Quantity cannot be negative.")
        return quantity

    def clean_reorder_level(self):
        reorder_level = self.cleaned_data["reorder_level"]
        if reorder_level < 0:
            raise forms.ValidationError("Reorder level cannot be negative.")
        return reorder_level
