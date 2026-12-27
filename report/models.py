from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from uuid import uuid4


# ==========================================
# 1. LGA
# ==========================================

class LGA(models.Model):

    name = models.CharField(max_length=100, unique=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = "Local Government Area"
        verbose_name_plural = "Local Government Areas"

    def __str__(self):
        return self.name


# ==========================================
# 2. WARD
# ==========================================

class Ward(models.Model):

    lga = models.ForeignKey(
        LGA,
        on_delete=models.PROTECT,
        related_name='wards'
    )

    name = models.CharField(max_length=150)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['lga__name', 'name']
        constraints = [
            models.UniqueConstraint(
                fields=['lga', 'name'],
                name='unique_ward_per_lga'
            )
        ]

    def __str__(self):
        return f"{self.name} - {self.lga.name}"


# ==========================================
# 3. INCIDENT TYPE
# ==========================================

class IncidentType(models.Model):

    PRIORITY_CHOICES = [
        ('P1', 'Priority 1 - Critical'),
        ('P2', 'Priority 2 - High'),
        ('P3', 'Priority 3 - Normal'),
    ]

    title = models.CharField(max_length=255)

    description = models.TextField()

    priority = models.CharField(
        max_length=2,
        choices=PRIORITY_CHOICES
    )

    escalation_minutes = models.PositiveIntegerField()

    escalate_to = models.CharField(max_length=255)

    minimum_evidence = models.TextField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['priority', 'title']

    def __str__(self):
        return f"{self.title} ({self.priority})"


# ==========================================
# 4. INCIDENT REPORT
# ==========================================

class IncidentReport(models.Model):

    VISIBILITY_CHOICES = [
        ('SEEN', 'Personally Seen'),
        ('HEARD', 'Heard From Someone'),
    ]

    STATUS_CHOICES = [
        ('UNVERIFIED', 'Unverified'),
        ('VERIFYING', 'Under Verification'),
        ('VERIFIED', 'Verified'),
        ('REJECTED', 'Rejected'),
        ('ESCALATED', 'Escalated'),
        ('RESOLVED', 'Resolved'),
    ]

    reference = models.CharField(
        max_length=30,
        unique=True,
        blank=True
    )

    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='incident_reports'
    )

    incident_type = models.ForeignKey(
        IncidentType,
        on_delete=models.CASCADE,
        related_name='reports'
    )

    # Location is saved as a snapshot of the agent's assignment
    lga = models.ForeignKey(
        LGA,
        on_delete=models.PROTECT,
        related_name='incident_reports'
    )

    ward = models.ForeignKey(
        Ward,
        on_delete=models.PROTECT,
        related_name='incident_reports'
    )

    polling_unit_code = models.CharField(
        max_length=100,
        blank=True
    )

    incident_datetime = models.DateTimeField(default=timezone.now)

    description = models.TextField()

    people_affected = models.PositiveIntegerField(default=50)

    visibility = models.CharField(
        max_length=10,
        choices=VISIBILITY_CHOICES,
        default='SEEN',
        blank=True
    )

    action_taken = models.TextField(
        blank=True,
        default='Reported'
    )

    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='UNVERIFIED'
    )

    submitted_at = models.DateTimeField(auto_now_add=True)

    escalation_deadline = models.DateTimeField(
        null=True,
        blank=True
    )

    escalated_at = models.DateTimeField(
        null=True,
        blank=True
    )

    admin_notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-submitted_at']

    def save(self, *args, **kwargs):

        if not self.reference:
            self.reference = f"INC-{uuid4().hex[:10].upper()}"

        if not self.escalation_deadline and self.incident_type_id:
            self.escalation_deadline = (
                timezone.now() +
                timedelta(
                    minutes=self.incident_type.escalation_minutes
                )
            )

        super().save(*args, **kwargs)

    def __str__(self):
        return self.reference


# ==========================================
# 5. REPORT MEDIA
# ==========================================

class ReportMedia(models.Model):

    MEDIA_CHOICES = [
        ('AUDIO', 'Audio'),
        ('IMAGE', 'Image'),
        ('VIDEO', 'Video'),
    ]

    report = models.ForeignKey(
        IncidentReport,
        on_delete=models.CASCADE,
        related_name='media'
    )

    media_type = models.CharField(
        max_length=10,
        choices=MEDIA_CHOICES
    )

    file = models.FileField(
        upload_to='reports/%Y/%m/'
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.media_type} - {self.report.reference}"
