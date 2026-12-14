from django.db import models
from django.contrib.auth import get_user_model
from dashboard.models import PatientCoreForm
from django.utils import timezone

User = get_user_model()


# ============================================================================
# MASTER TABLES FOR DROPDOWNS
# ============================================================================

class Unit(models.Model):
    """Master table for drug/item units (e.g., Vial, ml, mg, Tablet, etc.)"""
    name = models.CharField(max_length=50, unique=True)
    code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Unit'
        verbose_name_plural = 'Units'

    def __str__(self):
        return f"{self.name} ({self.code})"


class Route(models.Model):
    """Master table for drug administration routes (e.g., IV, IM, Oral, SC, etc.)"""
    name = models.CharField(max_length=50, unique=True)
    code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Route'
        verbose_name_plural = 'Routes'

    def __str__(self):
        return f"{self.name} ({self.code})"


# ============================================================================
# MAIN DAYCARE MODELS
# ============================================================================

class DayCareAdmission(models.Model):
    """Main model for day care drug administration entries"""
    
    patient = models.ForeignKey(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name='day_care_admissions'
    )
    
    admission_date = models.DateField(
        verbose_name="Admission Date"
    )
    
    attending_doctor = models.CharField(
        max_length=255,
        verbose_name="Attending Physician"
    )
    
    bed = models.CharField(
        max_length=100,
        verbose_name="Ward / Bed",
        help_text="e.g., Day Care Bed 3, Chair 5"
    )
    
    cycle_number = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Cycle Number",
        help_text="e.g., Cycle 3"
    )
    
    cycle_note = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Cycle / Treatment Day",
        help_text="e.g., Cycle 4 D1, Post-op Day 2"
    )
    
    remarks = models.TextField(
        blank=True,
        null=True,
        verbose_name="Remarks / Notes",
        help_text="e.g., Tolerating well, fever pre-infusion"
    )
    
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='day_care_created'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-admission_date', '-created_at']
        verbose_name = 'Day Care Admission'
        verbose_name_plural = 'Day Care Admissions'
        indexes = [
            models.Index(fields=['patient', 'admission_date']),
            models.Index(fields=['admission_date']),
        ]
    
    def __str__(self):
        return f"{self.patient.full_name} - {self.admission_date}"


class DayCareChemo(models.Model):
    """Model for individual drug/item entries in day care admission"""
    
    admission = models.ForeignKey(
        DayCareAdmission,
        on_delete=models.CASCADE,
        related_name='chemo_drugs'
    )
    
    chemo_name = models.CharField(
        max_length=255,
        verbose_name="Drug / Item Name",
        help_text="e.g., Pembrolizumab, Ondansetron, NS 500mL"
    )
    
    chemo_dose = models.CharField(
        max_length=100,
        verbose_name="Dose / Strength",
        help_text="e.g., 200mg, 8mg, 500mL"
    )
    
    chemo_unit = models.ForeignKey(
        Unit,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='chemo_entries',
        verbose_name="Unit",
        help_text="e.g., Vial, Tablet, ml"
    )
    
    chemo_qty = models.CharField(
        max_length=50,
        verbose_name="Quantity",
        help_text="e.g., 1, 2.5, etc."
    )
    
    chemo_admin = models.ForeignKey(
        Route,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='chemo_entries',
        verbose_name="Route of Administration",
        help_text="e.g., IV, IM, Oral, SC"
    )
    
    chemo_freq = models.CharField(
        max_length=255,
        verbose_name="Indication / Note",
        help_text="e.g., pre-medication, post-chemo, supportive care"
    )
    
    sequence_order = models.PositiveIntegerField(
        default=1,
        verbose_name="Order",
        help_text="Display order in the list"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['admission', 'sequence_order']
        verbose_name = 'Day Care Chemo Entry'
        verbose_name_plural = 'Day Care Chemo Entries'
        indexes = [
            models.Index(fields=['admission', 'sequence_order']),
        ]
    
    def __str__(self):
        return f"{self.chemo_name} ({self.chemo_dose}) - {self.admission}"
