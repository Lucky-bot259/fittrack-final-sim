from django import forms

from .models import Feedback


class BootstrapModelFormMixin:
    def _apply_bootstrap(self):
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs.setdefault("class", "form-select")
            else:
                field.widget.attrs.setdefault("class", "form-control")


class FeedbackSubmitForm(BootstrapModelFormMixin, forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ("category", "rating", "subject", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["rating"].widget.attrs.update({"min": 1, "max": 5})
        self._apply_bootstrap()

    def clean_rating(self):
        rating = self.cleaned_data["rating"]
        if rating < 1 or rating > 5:
            raise forms.ValidationError("Rating must be between 1 and 5.")
        return rating


class FeedbackReviewForm(BootstrapModelFormMixin, forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ("status", "response")
        widgets = {"response": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()
