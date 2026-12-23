
from django.db import models
from django.conf import settings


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
