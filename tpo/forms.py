from django import forms

from accounts.forms import StyledMixin

from .models import Notice


class NoticeForm(StyledMixin, forms.ModelForm):
    class Meta:
        model = Notice
        fields = ["title", "body", "pinned"]
