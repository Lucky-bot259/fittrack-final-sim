from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group, User


class BootstrapFormMixin:
    def _apply_bootstrap(self):
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault("class", "form-check-input")
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.setdefault("class", "form-select")
            else:
                field.widget.attrs.setdefault("class", "form-control")


class RoleChoiceMixin:
    def _init_role_field(self, user=None):
        self.fields["role"].queryset = Group.objects.order_by("name")
        if user:
            self.fields["role"].initial = user.groups.order_by("name").first()

    def _save_role(self, user):
        role = self.cleaned_data["role"]
        user.groups.clear()
        user.groups.add(role)


class UserCreateForm(RoleChoiceMixin, BootstrapFormMixin, UserCreationForm):
    role = forms.ModelChoiceField(
        queryset=Group.objects.none(),
        help_text="Choose the primary demo role for this user.",
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email", "is_active")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._init_role_field()
        self._apply_bootstrap()

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            self._save_role(user)
        return user


class UserUpdateForm(RoleChoiceMixin, BootstrapFormMixin, forms.ModelForm):
    role = forms.ModelChoiceField(
        queryset=Group.objects.none(),
        help_text="Choose the primary demo role for this user.",
    )

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "is_active")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._init_role_field(self.instance)
        self._apply_bootstrap()

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            self._save_role(user)
        return user


class RoleForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Group
        fields = ("name",)
        labels = {"name": "Role name"}
        help_texts = {"name": "Examples: Admin, Staff, Coach, Member."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_bootstrap()
