from django.db import models
from django.conf import settings
from core_from.models import PatientCoreForm

class Surgery(models.Model):
    # ── Linkage ──────────────────────────────────────────────────────────────
    patient = models.ForeignKey(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name='surgery_records',
    )
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='surgery_submissions',
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    # ── Section 1: Pre-Anesthetic Checkup (PAC) ──────────────────────────────
    # COMORBIDITIES - Stored as JSON list: ["HTN", "DM2", "CKD"]
    comorbidities = models.JSONField(
        default=list, 
        blank=True,
        verbose_name="Comorbidities",
        help_text="Selected comorbidity codes"
    )
    comorbidity_others = models.CharField(max_length=255, blank=True, default='', verbose_name="Other Comorbidities")

    # CLEARANCES - Stored as JSON list: ["Cardiology", "Pulmonology"]
    clearances = models.JSONField(
        default=list, 
        blank=True,
        verbose_name="Clearances",
        help_text="Selected department clearances"
    )
    clearance_others = models.CharField(max_length=255, blank=True, default='', verbose_name="Other Clearances")

    ASA_CHOICES = [
        ('1', 'Grade 1'),
        ('2', 'Grade 2'),
        ('3', 'Grade 3'),
        ('4', 'Grade 4'),
        ('5', 'Grade 5'),
    ]
    asa_grade = models.CharField(max_length=2, choices=ASA_CHOICES, blank=True, default='', verbose_name="ASA Grade")
    
    omit_drugs_morning = models.TextField(blank=True, default='', verbose_name="Omit drugs in the morning")
    give_drugs_night = models.TextField(blank=True, default='', verbose_name="Give drugs in the night")

    # ── Section 2: Intra-Operative Details ──────────────────────────────────
    surgery_date = models.DateField(null=True, blank=True, verbose_name="Date of Surgery")
    diagnosis = models.TextField(blank=True, default='', verbose_name="Diagnosis (Δ)")
    surgery_name = models.CharField(max_length=255, blank=True, default='', verbose_name="Surgery")
    anesthesia_type = models.CharField(max_length=255, blank=True, default='', verbose_name="Anesthesia")
    
    anesthetist_name = models.CharField(max_length=255, blank=True, default='', verbose_name="Anesthetist")
    surgeon_name = models.CharField(max_length=255, blank=True, default='', verbose_name="Surgeon")
    assist_surgeon_1 = models.CharField(max_length=255, blank=True, default='', verbose_name="Assist Surgeon 1")
    assist_surgeon_2 = models.CharField(max_length=255, blank=True, default='', verbose_name="Assist Surgeon 2")
    assist_surgeon_3 = models.CharField(max_length=255, blank=True, default='', verbose_name="Assist Surgeon 3")
    matron_name = models.CharField(max_length=255, blank=True, default='', verbose_name="Matron")
    
    antibiotics = models.TextField(blank=True, default='', verbose_name="Antibiotics")
    intraop_findings = models.TextField(blank=True, default='', verbose_name="Intraop Findings")
    incisions = models.TextField(blank=True, default='', verbose_name="Incisions")
    steps_of_surgery = models.TextField(blank=True, default='', verbose_name="Steps of Surgery")
    
    blood_loss = models.CharField(max_length=255, blank=True, default='', verbose_name="Blood Loss")
    blood_transfused = models.TextField(blank=True, default='', verbose_name="Blood & Blood Product Transfused")
    urine_output = models.CharField(max_length=255, blank=True, default='', verbose_name="Urine Output")
    duration_of_surgery = models.CharField(max_length=255, blank=True, default='', verbose_name="Duration of Surgery")
    post_op_ward = models.CharField(max_length=255, blank=True, default='', verbose_name="Post Op Ward")
    post_op_instructions = models.TextField(blank=True, default='', verbose_name="Post Op Instructions")
    change_plan_reasons = models.TextField(blank=True, default='', verbose_name="Change from Intended Plan of Surgery with Reasons")
    implant_prosthesis = models.TextField(blank=True, default='', verbose_name="Implant/Prosthesis")
    intraop_adverse_event = models.TextField(blank=True, default='', verbose_name="Intra-Operative Adverse Event")

    # ── Section 3: Post-Operative / Pathological / Imaging details ───────────
    frozen_section = models.TextField(blank=True, default='', verbose_name="Frozen Section")
    specimen_sent = models.TextField(blank=True, default='', verbose_name="Specimen Sent")
    intraop_imaging = models.TextField(blank=True, default='', verbose_name="Intra-op Imaging (Specimen Imaging)")
    final_histopathology = models.TextField(blank=True, default='', verbose_name="Final Histopathology")
    
    # POST-OP COMPLICATIONS - Stored as JSON list: ["SSI", "Drain_Removal"]
    post_op_complications = models.JSONField(
        default=list, 
        blank=True,
        verbose_name="Post-Operative Complications",
        help_text="Selected post-op complication types"
    )
    post_op_complications_other = models.TextField(blank=True, default='', verbose_name="Other Post-Op Complications")

    class Meta:
        ordering = ['-submitted_at']
        verbose_name = "Surgery Record"
        verbose_name_plural = "Surgery Records"

    def __str__(self):
        date_str = self.submitted_at.date() if self.submitted_at else "unsaved"
        return f"Surgery for {self.patient} on {date_str}"
