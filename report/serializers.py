from account import serializers
from report.models import IncidentType, IncidentReport, ReportMedia

from rest_framework import serializers
from .models import IncidentType


class IncidentTypeSerializer(serializers.ModelSerializer):

    priority_display = serializers.CharField(
        source='get_priority_display',
        read_only=True
    )

    class Meta:
        model = IncidentType
        fields = [
            'id',
            'title',
            'description',
            'priority',
            'priority_display',
        ]




class IncidentReportCreateSerializer(serializers.ModelSerializer):

    incident_type = serializers.PrimaryKeyRelatedField(
        queryset=IncidentType.objects.filter(is_active=True)
    )

    media_file = serializers.FileField(
        required=False,
        allow_null=True,
        write_only=True
    )

    class Meta:
        model = IncidentReport

        fields = [
            'id',
            'incident_type',
            'polling_unit_code',
            'incident_datetime',
            'description',
            'media_file',
        ]

    def create(self, validated_data):

        media_file = validated_data.pop('media_file', None)

        request = self.context['request']
        user = request.user

        profile = (
            getattr(user, 'profile', None)
            or getattr(user, 'agent_profile', None)
        )

        if not profile:
            raise serializers.ValidationError(
                "Your agent profile could not be found."
            )

        if not profile.lga_id or not profile.ward_id:
            raise serializers.ValidationError(
                "Your LGA and ward assignments are incomplete."
            )

        report = IncidentReport.objects.create(
            agent=user,
            lga=profile.lga,
            ward=profile.ward,
            polling_unit_code=(
                validated_data.pop(
                    'polling_unit_code',
                    None
                ) or profile.polling_unit_code
            ),
            **validated_data
        )

        if media_file:

            content_type = getattr(
                media_file,
                'content_type',
                ''
            ) or ''

            if content_type.startswith('image/'):
                media_type = 'IMAGE'

            elif content_type.startswith('audio/'):
                media_type = 'AUDIO'

            elif content_type.startswith('video/'):
                media_type = 'VIDEO'

            else:
                report.delete()

                raise serializers.ValidationError({
                    'media_file': 'Unsupported media type.'
                })

            ReportMedia.objects.create(
                report=report,
                media_type=media_type,
                file=media_file
            )

        return report
