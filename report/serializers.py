from account import serializers
from report.models import IncidentType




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
            # 'escalation_minutes',
            # 'escalate_to',
            # 'minimum_evidence',
            # 'is_active',
            # 'created_at',
            # 'updated_at',
        ]
