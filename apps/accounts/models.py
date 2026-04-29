"""
accounts/models.py
Custom User Model and Applicant Profile for Plateau State Scholarship Portal
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class CustomUser(AbstractUser):
    """Extended user model with role-based access."""

    class Role(models.TextChoices):
        APPLICANT = 'applicant', _('Applicant')
        ADMIN = 'admin', _('Admin')
        REVIEWER = 'reviewer', _('Reviewer')

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.APPLICANT,
        verbose_name=_('Role')
    )
    phone_number = models.CharField(max_length=20, blank=True, verbose_name=_('Phone Number'))
    email = models.EmailField(unique=True, verbose_name=_('Email Address'))

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    @property
    def is_applicant(self):
        return self.role == self.Role.APPLICANT

    @property
    def is_admin_user(self):
        return self.role == self.Role.ADMIN or self.is_staff

    @property
    def is_reviewer(self):
        return self.role == self.Role.REVIEWER

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')


class ApplicantProfile(models.Model):
    """Extended profile for scholarship applicants."""

    class Gender(models.TextChoices):
        MALE = 'M', _('Male')
        FEMALE = 'F', _('Female')

    class MaritalStatus(models.TextChoices):
        SINGLE = 'single', _('Single')
        MARRIED = 'married', _('Married')
        OTHER = 'other', _('Other')

    NIGERIAN_STATES = [
        ('abia', 'Abia'), ('adamawa', 'Adamawa'), ('akwa_ibom', 'Akwa Ibom'),
        ('anambra', 'Anambra'), ('bauchi', 'Bauchi'), ('bayelsa', 'Bayelsa'),
        ('benue', 'Benue'), ('borno', 'Borno'), ('cross_river', 'Cross River'),
        ('delta', 'Delta'), ('ebonyi', 'Ebonyi'), ('edo', 'Edo'),
        ('ekiti', 'Ekiti'), ('enugu', 'Enugu'), ('fct', 'FCT - Abuja'),
        ('gombe', 'Gombe'), ('imo', 'Imo'), ('jigawa', 'Jigawa'),
        ('kaduna', 'Kaduna'), ('kano', 'Kano'), ('katsina', 'Katsina'),
        ('kebbi', 'Kebbi'), ('kogi', 'Kogi'), ('kwara', 'Kwara'),
        ('lagos', 'Lagos'), ('nasarawa', 'Nasarawa'), ('niger', 'Niger'),
        ('ogun', 'Ogun'), ('ondo', 'Ondo'), ('osun', 'Osun'),
        ('oyo', 'Oyo'), ('plateau', 'Plateau'), ('rivers', 'Rivers'),
        ('sokoto', 'Sokoto'), ('taraba', 'Taraba'), ('yobe', 'Yobe'),
        ('zamfara', 'Zamfara'),
    ]

    user = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE,
        related_name='applicant_profile'
    )
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=Gender.choices, blank=True)
    marital_status = models.CharField(
        max_length=10, choices=MaritalStatus.choices, default=MaritalStatus.SINGLE
    )
    state_of_origin = models.CharField(
        max_length=50, choices=NIGERIAN_STATES, default='plateau'
    )
    lga = models.CharField(max_length=100, blank=True, verbose_name=_('LGA'))
    address = models.TextField(blank=True)
    nin = models.CharField(
        max_length=11, blank=True, unique=True, null=True,
        verbose_name=_('NIN')
    )
    profile_picture = models.ImageField(
        upload_to='profiles/', blank=True, null=True
    )
    bio = models.TextField(blank=True)

    # Academic Information
    institution = models.CharField(max_length=200, blank=True)
    faculty = models.CharField(max_length=200, blank=True)
    department = models.CharField(max_length=200, blank=True)
    course_of_study = models.CharField(max_length=200, blank=True)
    matric_number = models.CharField(max_length=50, blank=True)
    current_level = models.CharField(max_length=20, blank=True)
    cgpa = models.DecimalField(
        max_digits=4, decimal_places=2, null=True, blank=True,
        verbose_name=_('CGPA')
    )
    admission_year = models.PositiveIntegerField(null=True, blank=True)
    expected_graduation_year = models.PositiveIntegerField(null=True, blank=True)

    # Banking
    bank_name = models.CharField(max_length=100, blank=True)
    account_number = models.CharField(max_length=20, blank=True)
    account_name = models.CharField(max_length=200, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def profile_completion(self):
        """Calculate profile completion percentage."""
        fields = [
            self.date_of_birth, self.gender, self.state_of_origin,
            self.institution, self.course_of_study, self.cgpa,
            self.matric_number, self.bank_name, self.account_number
        ]
        filled = sum(1 for f in fields if f)
        return int((filled / len(fields)) * 100)

    def __str__(self):
        return f"Profile: {self.user.full_name}"

    class Meta:
        verbose_name = _('Applicant Profile')
        verbose_name_plural = _('Applicant Profiles')
