from django import forms
from .models import IncidentReport, LGA, Ward


class IncidentReportResponseForm(forms.ModelForm):

    class Meta:
        model = IncidentReport

        fields = [
            "status",
            "admin_notes",
        ]

        widgets = {
            "status": forms.Select(),
            "admin_notes": forms.Textarea(attrs={
                "rows": 5,
                "placeholder": "Enter verification findings, administrative comments or response notes..."
            }),
        }

        labels = {
            "status": "Report Status",
            "admin_notes": "Administrative Notes",
        }




class IncidentReportForm(forms.ModelForm):

    media_file = forms.FileField(
        widget=forms.ClearableFileInput(
            attrs={
                "accept": "image/*,audio/*,video/*"
            }
        ),
        required=False,
        label="Evidence file (image, audio or video)"
    )

    class Meta:
        model = IncidentReport

        fields = [
            "lga",
            "ward",
            "polling_unit_code",
            "visibility",
            "people_affected",
            "description",
            "action_taken",
        ]

        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "action_taken": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["lga"].queryset = LGA.objects.order_by("name")
        self.fields["ward"].queryset = Ward.objects.order_by("name")

        if user is not None and not self.is_bound:
            profile = (
                getattr(user, "profile", None)
                or getattr(user, "agent_profile", None)
            )

            if profile:
                self.fields["lga"].initial = getattr(profile, "lga_id", None)
                self.fields["ward"].initial = getattr(profile, "ward_id", None)
                self.fields["polling_unit_code"].initial = getattr(
                    profile, "polling_unit_code", None
                )