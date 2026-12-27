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
            "polling_unit_code",
            "description",
        ]

        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user is not None and not self.is_bound:

            profile = (
                getattr(user, "profile", None)
                or getattr(user, "agent_profile", None)
            )

            if profile:
                self.fields["polling_unit_code"].initial = getattr(
                    profile, "polling_unit_code", None
                )

                self._agent_profile = profile
            else:
                self._agent_profile = None
        else:
            self._agent_profile = None

    def save(self, commit=True):
        report = super().save(commit=False)

        profile = self._agent_profile

        if profile:
            report.lga = profile.lga
            report.ward = profile.ward

        if commit:
            report.save()
            self.save_m2m()

        return report
