from django import forms

from apps.coaching.models import CoachProfile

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
        fields = ("category", "coach", "rating", "subject", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["coach"].queryset = CoachProfile.objects.filter(is_active=True).select_related("user")
        self.fields["coach"].required = False
        self.fields["coach"].help_text = "Choose a coach when the feedback type is Coaching."
        self.fields["rating"].widget.attrs.update({"min": 1, "max": 5})
        self._apply_bootstrap()

    def clean(self):
        cleaned_data = super().clean()
        category = cleaned_data.get("category")
        coach = cleaned_data.get("coach")
        if category == Feedback.Category.COACHING and coach is None:
            self.add_error("coach", "Select the coach this feedback is for.")
        if category != Feedback.Category.COACHING:
            cleaned_data["coach"] = None
        return cleaned_data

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
