"""
scholarships/models.py
Scholarship Model
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.accounts.models import CustomUser


class Scholarship(models.Model):
    """Scholarship opportunity created by admins."""

    class ScholarshipType(models.TextChoices):
        UNDERGRADUATE = 'undergraduate', _('Undergraduate')
        POSTGRADUATE = 'postgraduate', _('Postgraduate')
        VOCATIONAL = 'vocational', _('Vocational')
        SPECIAL = 'special', _('Special Needs')

    class Status(models.TextChoices):
        DRAFT = 'draft', _('Draft')
        OPEN = 'open', _('Open')
        CLOSED = 'closed', _('Closed')
        COMPLETED = 'completed', _('Completed')

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    scholarship_type = models.CharField(
        max_length=20, choices=ScholarshipType.choices,
        default=ScholarshipType.UNDERGRADUATE
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    slots = models.PositiveIntegerField(default=1, verbose_name=_('Number of Slots'))
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT
    )

    # Eligibility
    min_cgpa = models.DecimalField(
        max_digits=4, decimal_places=2, null=True, blank=True,
        verbose_name=_('Minimum CGPA')
    )
    eligible_states = models.JSONField(
        default=list, blank=True,
        help_text=_('List of eligible states. Leave empty for all states.')
    )
    eligible_levels = models.JSONField(
        default=list, blank=True,
        help_text=_('List of eligible academic levels e.g. ["200L","300L"]')
    )
    eligible_institutions = models.JSONField(
        default=list, blank=True,
        help_text=_('Specific institutions. Leave empty for all.')
    )

    # Documents required
    required_documents = models.JSONField(
        default=list,
        help_text=_('List of required document types')
    )

    # Dates
    application_start_date = models.DateField()
    application_deadline = models.DateField()
    created_by = models.ForeignKey(
        CustomUser, on_delete=models.SET_NULL, null=True,
        related_name='created_scholarships'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_open(self):
        from django.utils import timezone
        today = timezone.now().date()
        return (
            self.status == self.Status.OPEN and
            self.application_start_date <= today <= self.application_deadline
        )

    @property
    def applications_count(self):
        return self.applications.count()

    @property
    def approved_count(self):
        return self.applications.filter(status='approved').count()

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            import uuid
            self.slug = slugify(self.title) + '-' + str(uuid.uuid4())[:8]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Scholarship')
        verbose_name_plural = _('Scholarships')
