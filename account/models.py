
from django.db import models
from django.conf import settings
from django.utils import timezone


class PendingRegistration(models.Model):
    email = models.EmailField(unique=True)
    registration_data = models.JSONField()
    password_hash = models.CharField(max_length=255)
    otp_hash = models.CharField(max_length=255)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return timezone.now() > self.expires_at

    def __str__(self):
        return self.email



class Profile(models.Model):

    class Role(models.TextChoices):
        ADMIN = "AD", "Administrator"
        AGENT = "AG", "Field Agent"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    role = models.CharField(
        choices=Role.choices,
        max_length=2,
        default=Role.AGENT
    )

    lga = models.ForeignKey(
        'report.LGA',
        on_delete=models.PROTECT,
        related_name='agents',
        null=True,
        blank=True
    )

    ward = models.ForeignKey(
        'report.Ward',
        on_delete=models.PROTECT,
        related_name='agents',
        null=True,
        blank=True
    )

    photo = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True
    )

    phone_number = models.CharField(
        max_length=15,
        blank=True,
        null=True
    )

    def __str__(self):
        return f'{self.user.username} - {self.role}'
