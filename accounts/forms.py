from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class StyledMixin:
    """Adds the CSS class to every widget so templates stay short."""
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        for f in self.fields.values():
            w = f.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs["class"] = "check"
            else:
                w.attrs.setdefault("class", "in")
            if isinstance(w, forms.Textarea):
                w.attrs.setdefault("rows", 4)


class SignupForm(StyledMixin, UserCreationForm):
    first_name = forms.CharField(max_length=60)
    last_name = forms.CharField(max_length=60, required=False)
    email = forms.EmailField()
    company_name = forms.CharField(max_length=120, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("first_name", "last_name", "username", "email")

    def __init__(self, *a, role="STUDENT", **kw):
        self.role = role
        super().__init__(*a, **kw)
        self.fields["password1"].help_text = "At least 8 characters, not only numbers."
        self.fields["password2"].help_text = ""
        self.fields["username"].help_text = "Used to log in. No spaces."
        if role == "RECRUITER":
            self.fields["company_name"].required = True
        else:
            del self.fields["company_name"]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = self.role
        if commit:
            user.save()
        return user
