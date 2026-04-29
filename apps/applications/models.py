"""
applications/models.py
Application, Document models
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.accounts.models import CustomUser
from apps.scholarships.models import Scholarship



class Application(models.Model):
    """A student's application for a scholarship."""

    class Status(models.TextChoices):
        SUBMITTED = 'submitted', _('Submitted')
        UNDER_REVIEW = 'under_review', _('Under Review')
        APPROVED = 'approved', _('Approved')
        REJECTED = 'rejected', _('Rejected')
        PAID = 'paid', _('Paid')

    applicant = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE,
        related_name='applications'
    )
    scholarship = models.ForeignKey(
        Scholarship, on_delete=models.CASCADE,
        related_name='applications'
    )
    status = models.CharField(
        max_length=20, choices=Status.choices,
        default=Status.SUBMITTED
    )

    # Personal statement
    personal_statement = models.TextField(
        blank=True,
        verbose_name=_('Personal Statement')
    )
    why_deserve = models.TextField(
        blank=True,
        verbose_name=_('Why do you deserve this scholarship?')
    )
    career_goals = models.TextField(
        blank=True,
        verbose_name=_('Career Goals')
    )

    # Admin fields
    admin_comment = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(
        CustomUser, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='reviewed_applications'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    # Eligibility check result
    eligibility_passed = models.BooleanField(default=False)
    eligibility_notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def status_color(self):
        colors = {
            'submitted': 'yellow',
            'under_review': 'blue',
            'approved': 'green',
            'rejected': 'red',
            'paid': 'indigo',
        }
        return colors.get(self.status, 'gray')

    @property
    def documents_count(self):
        return self.documents.count()

    def check_eligibility(self):
        """Auto-check applicant eligibility against scholarship criteria."""
        scholarship = self.scholarship
        try:
            profile = self.applicant.applicant_profile
        except Exception:
            self.eligibility_passed = False
            self.eligibility_notes = "Profile not found."
            return False

        notes = []
        passed = True

        # CGPA check
        if scholarship.min_cgpa and profile.cgpa:
            if profile.cgpa < scholarship.min_cgpa:
                passed = False
                notes.append(f"CGPA {profile.cgpa} below minimum {scholarship.min_cgpa}")

        # State of origin
        if scholarship.eligible_states:
            if profile.state_of_origin not in scholarship.eligible_states:
                passed = False
                notes.append(f"State '{profile.state_of_origin}' not in eligible states")

        # Level
        if scholarship.eligible_levels:
            if profile.current_level not in scholarship.eligible_levels:
                passed = False
                notes.append(f"Level '{profile.current_level}' not eligible")

        self.eligibility_passed = passed
        self.eligibility_notes = "; ".join(notes) if notes else "All criteria met"
        self.save(update_fields=['eligibility_passed', 'eligibility_notes'])
        return passed

    def __str__(self):
        return f"{self.applicant.full_name} → {self.scholarship.title}"

    class Meta:
        ordering = ['-created_at']
        unique_together = ['applicant', 'scholarship']
        verbose_name = _('Application')
        verbose_name_plural = _('Applications')


def document_upload_path(instance, filename):
    return f"documents/{instance.application.applicant.id}/{filename}"


class Document(models.Model):
    """Document uploaded by applicant."""

    class DocumentType(models.TextChoices):
        TRANSCRIPT = 'transcript', _('Academic Transcript')
        ADMISSION_LETTER = 'admission_letter', _('Admission Letter')
        ID_CARD = 'id_card', _('Student ID Card')
        BIRTH_CERTIFICATE = 'birth_certificate', _('Birth Certificate')
        RECOMMENDATION = 'recommendation', _('Recommendation Letter')
        PASSPORT = 'passport', _('Passport Photograph')
        NIN = 'nin', _('NIN Slip')
        BANK_STATEMENT = 'bank_statement', _('Bank Statement')
        NAPSS_RECEIPT = 'napss_receipt', _('NAPSS Receipt')
        INDIGENE_CERTIFICATE = 'indigene_certificate', _('Indigene Certificate')
        OTHER = 'other', _('Other')

    application = models.ForeignKey(
        Application, on_delete=models.CASCADE,
        related_name='documents'
    )
    document_type = models.CharField(
        max_length=30, choices=DocumentType.choices
    )
    file = models.FileField(upload_to=document_upload_path)
    original_filename = models.CharField(max_length=255, blank=True)
    file_size = models.PositiveIntegerField(default=0)  # in bytes
    uploaded_at = models.DateTimeField(auto_now_add=True)

    @property
    def file_size_kb(self):
        return round(self.file_size / 1024, 1)

    def save(self, *args, **kwargs):
        if self.file and not self.original_filename:
            self.original_filename = self.file.name
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.get_document_type_display()} – {self.application}"

    class Meta:
        verbose_name = _('Document')
        verbose_name_plural = _('Documents')


class ApplicationTimeline(models.Model):
    """Tracks status changes for an application."""
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='timeline')
    status      = models.CharField(max_length=20)
    note        = models.TextField(blank=True)
    created_by  = models.ForeignKey(
        'accounts.CustomUser', on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Application Timeline Event'

    def __str__(self):
        return f"{self.application} → {self.status}"
