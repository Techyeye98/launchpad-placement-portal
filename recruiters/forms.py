from django import forms

from accounts.forms import StyledMixin
from jobs.models import Job
from students.models import COURSES

from .models import Company


class CompanyForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = Company
        fields = ["name", "industry", "website", "location", "about"]


class JobForm(StyledMixin, forms.ModelForm):
    courses = forms.MultipleChoiceField(choices=COURSES, required=False, widget=forms.CheckboxSelectMultiple,
                                        help_text="Leave all unticked for every course")

    class Meta:
        model = Job
        fields = ["title", "job_type", "location", "ctc_lpa", "openings", "skills", "description",
                  "min_cgpa", "max_backlogs", "courses", "deadline"]
        widgets = {"deadline": forms.DateInput(attrs={"type": "date"}),
                   "description": forms.Textarea(attrs={"rows": 9}), "skills": forms.TextInput()}

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fields["courses"].widget.attrs = {}
        if self.instance.pk:
            self.initial["courses"] = self.instance.course_list

    def clean_courses(self):
        return ",".join(self.cleaned_data["courses"])
