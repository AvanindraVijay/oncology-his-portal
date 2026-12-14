from django.db import models
from dashboard.models import PatientCoreForm



class ChemoChartMaster(models.Model):
    patient = models.ForeignKey(
        PatientCoreForm,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='chemo_charts',
    )
    protocol_tumour = models.CharField(
        max_length=100,
        blank=True,
        null=True,
    )
    protocol_name = models.ForeignKey(
        'master.ChemoLoadProtocol',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='chemo_charts',
    )
    weight = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    bsa = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    cycle_number = models.PositiveIntegerField(blank=True, null=True)
    administration_date = models.DateField(blank=True, null=True)
    treating_physician = models.CharField(max_length=255, blank=True, null=True)
    ward = models.CharField(max_length=255, blank=True, null=True)
    allergies = models.CharField(max_length=255, blank=True, null=True)
    last_cycle_date = models.DateField(blank=True, null=True)
    pre_hydration = models.TextField(blank=True, null=True)
    post_hydration = models.TextField(blank=True, null=True)
    antiemetic_protocol = models.TextField(blank=True, null=True)
    gcsf = models.TextField(blank=True, null=True)
    monitoring = models.TextField(blank=True, null=True)
    additional_nursing = models.TextField(blank=True, null=True)
    emergency_contact = models.CharField(max_length=255, blank=True, null=True)
    oncall_oncologist = models.CharField(max_length=255, blank=True, null=True)
    pharmacy_contact = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-administration_date', '-created_at']

    def __str__(self):
        patient_name = ' '.join(
            part for part in [self.patient.first_name, self.patient.last_name] if part
        ) or self.patient.hospital_reg or str(self.patient.id)
        protocol_name = self.protocol_name.label if self.protocol_name else 'Chemotherapy Chart'
        return f"{patient_name} — {protocol_name}"


class ChemoChartDrug(models.Model):
    chemo_chart = models.ForeignKey(
        ChemoChartMaster,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='drug_rows',
    )
    row_index = models.PositiveIntegerField(default=0)
    name = models.CharField(max_length=255)
    dose_m2 = models.CharField(max_length=100, blank=True)
    calculated_dose = models.CharField(max_length=100, blank=True)
    diluent = models.CharField(max_length=100, blank=True)
    admin = models.CharField(max_length=100, blank=True)
    freq = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['row_index', 'id']

    def __str__(self):
        return f"{self.name} ({self.dose_m2 or 'dose N/A'})"

