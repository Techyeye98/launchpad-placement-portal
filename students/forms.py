from django import forms

from accounts.forms import StyledMixin
from jobs.models import Application

from .models import StudentProfile


class ProfileForm(StyledMixin, forms.ModelForm):
    first_name = forms.CharField(max_length=60)
    last_name = forms.CharField(max_length=60, required=False)
    email = forms.EmailField()

    class Meta:
        model = StudentProfile
        fields = ["enrollment_no", "course", "grad_year", "cgpa", "backlogs", "phone", "skills", "bio",
                  "github", "linkedin", "resume"]
        widgets = {"skills": forms.Textarea(attrs={"rows": 2}), "bio": forms.Textarea(attrs={"rows": 3}),
                   "resume": forms.FileInput(attrs={"accept": "application/pdf"})}
        labels = {"bio": "About you", "cgpa": "CGPA", "grad_year": "Passing year"}

    def clean_resume(self):
        f = self.cleaned_data.get("resume")
        if f and hasattr(f, "size") and f.size > 3 * 1024 * 1024:
            raise forms.ValidationError("Resume must be under 3 MB.")
        return f


class ApplyForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = Application
        fields = ["note"]
        widgets = {"note": forms.Textarea(attrs={"rows": 3, "placeholder": "Optional: 2-3 lines on why you fit this role"})}
