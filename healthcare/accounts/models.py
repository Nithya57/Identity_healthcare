from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """
    Custom User Model for Healthcare System
    """

    ROLE_CHOICES = (
        ('patient', 'Patient'),
        ('doctor', 'Doctor'),
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='patient'
    )

    # Approval system
    is_approved = models.BooleanField(default=False)

    # Extra fields
    phone        = models.CharField(max_length=15, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)

    # Doctor-specific fields
    specialization  = models.CharField(max_length=100, blank=True, null=True)
    license_number  = models.CharField(max_length=50,  blank=True, null=True)
    experience_years = models.PositiveIntegerField(blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.role})"

    def is_doctor(self):
        return self.role == 'doctor'

    def is_patient(self):
        return self.role == 'patient'

    def can_login(self):
        if self.role == 'doctor':
            return self.is_approved
        return True


class Appointment(models.Model):

    STATUS_CHOICES = (
        ('pending',   'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    )

    patient = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='appointments_as_patient',
        limit_choices_to={'role': 'patient'}
    )
    doctor = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='appointments_as_doctor',
        limit_choices_to={'role': 'doctor'}
    )
    date       = models.DateField()
    time       = models.TimeField()
    reason     = models.TextField(blank=True, null=True)
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient.username} → Dr.{self.doctor.username} on {self.date}"