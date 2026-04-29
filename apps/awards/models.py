"""awards/models.py"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.accounts.models import CustomUser
from apps.applications.models import Application


class Award(models.Model):
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='award')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    award_date = models.DateField(auto_now_add=True)
    award_letter_generated = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Award: {self.application.applicant.full_name} – ₦{self.amount:,}"

    class Meta:
        verbose_name = _('Award')
        verbose_name_plural = _('Awards')


class Payment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', _('Pending')
        PROCESSING = 'processing', _('Processing')
        PAID = 'paid', _('Paid')
        FAILED = 'failed', _('Failed')

    award = models.OneToOneField(Award, on_delete=models.CASCADE, related_name='payment')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    reference = models.CharField(max_length=100, blank=True)
    payment_date = models.DateField(null=True, blank=True)
    processed_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Payment: {self.award} – {self.status}"

    class Meta:
        verbose_name = _('Payment')
        verbose_name_plural = _('Payments')
