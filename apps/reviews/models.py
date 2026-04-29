"""reviews/models.py"""
from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.accounts.models import CustomUser
from apps.applications.models import Application


class Review(models.Model):
    application = models.OneToOneField(
        Application, on_delete=models.CASCADE,
        related_name='review'
    )
    reviewer = models.ForeignKey(
        CustomUser, on_delete=models.SET_NULL, null=True,
        related_name='reviews_given'
    )
    score = models.PositiveIntegerField(
        default=0,
        help_text=_('Score out of 100')
    )
    academic_score = models.PositiveIntegerField(default=0)
    financial_need_score = models.PositiveIntegerField(default=0)
    merit_score = models.PositiveIntegerField(default=0)
    comment = models.TextField(blank=True)
    recommendation = models.CharField(
        max_length=20,
        choices=[('approve', 'Approve'), ('reject', 'Reject'), ('pending', 'Pending')],
        default='pending'
    )
    reviewed_at = models.DateTimeField(auto_now=True)

    @property
    def total_score(self):
        return self.academic_score + self.financial_need_score + self.merit_score

    def __str__(self):
        return f"Review of {self.application} by {self.reviewer}"

    class Meta:
        ordering = ['-reviewed_at']
