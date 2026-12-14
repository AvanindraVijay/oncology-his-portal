from django.db import models
from django.conf import settings

# Import PatientCoreForm from core_from app where it now resides
from core_from.models import PatientCoreForm, patient_report_path
from FollowUp.models import followup_document_path

class Schedule(models.Model):
    URGENCY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]
    
    doctor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    patient_id = models.CharField(max_length=50, null=True, blank=True)
    date = models.DateField()
    start_time = models.TimeField()
    duration_hours = models.PositiveIntegerField(default=1)
    urgency = models.CharField(max_length=100, choices=URGENCY_CHOICES, default='low')
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.title} - {self.date}"


class DepartmentSummary(models.Model):
    patient    = models.ForeignKey(PatientCoreForm, on_delete=models.CASCADE, related_name='department_summaries')
    department = models.ForeignKey('accounts.Department', on_delete=models.CASCADE, related_name='department_summaries')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='department_summaries')
    created_on = models.DateTimeField(auto_now_add=True)
    remarks    = models.TextField()

    class Meta:
        db_table = 'department_summaries'
        ordering = ['-created_on']

    def __str__(self):
        return f"{self.department.name} – {self.created_by} ({self.created_on:%d %b %Y})"

class Message(models.Model):
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='sent_messages', on_delete=models.CASCADE)
    receiver = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='received_messages', on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"From {self.sender} to {self.receiver} at {self.timestamp}"
