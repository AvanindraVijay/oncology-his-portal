from django.conf import settings
from django.db import models
from django.contrib.auth import get_user_model

from core_from.models import PatientCoreForm
from master.models import (
    ApprovalStatus,
    FollowupVisitType,
    FollowupResponseCriteria,
    FollowupResponseAssessment,
    FollowupBestOverallResponse,
    FollowupDiseaseEventType,
    FollowupScanType,
    FollowupIraeToxicity,
    FollowupChemoToxicity,
    FollowupNextPlan,
    MethodOfFollowup,
    VitalStatus,
    DiseaseStatus,
    Treatment,
    TreatmentType,
    PlaceOfDeath,
    SourceOfInformation,
)

User = get_user_model()

def followup_document_path(instance, filename):
    patient = instance.visit.patient
    patient_name = (patient.full_name or f"patient_{patient.id}").replace(" ", "_")
    visit_no = instance.visit.visit_no or instance.visit.id or "visit"
    return f"followup_documents/{patient_name}/visit_{visit_no}/{filename}"


class FollowupVisitForm(models.Model):
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="submitted_followup_visits",
        null=True, blank=True
    )

    patient = models.ForeignKey(PatientCoreForm, on_delete=models.CASCADE, null=True, blank=True, related_name="%(class)s_patient")
    visit_no = models.PositiveBigIntegerField(null=True, blank=True, verbose_name="Visit No.")
    
    # Visit Information
    date_of_followup = models.DateField(null=True, blank=True, verbose_name="Date of Follow-Up")
    visit_type = models.ForeignKey(FollowupVisitType, on_delete=models.SET_NULL, null=True, blank=True)
    cycle_treatment_day = models.CharField(max_length=100, null=True, blank=True)
    ECOG_visit = models.CharField(max_length=50, null=True, blank=True)
    weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    clinician = models.CharField(max_length=200, null=True, blank=True)

    # Clinical Status & Symptoms
    symptoms = models.TextField(null=True, blank=True)
    functional_status = models.TextField(null=True, blank=True)
    exam_findings = models.TextField(null=True, blank=True)

    # Labs at This Visit
    hb = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    tlc = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    nlr = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    platelet = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    albumin = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    ldh_lab = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    creatinine = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    alt = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    ast = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    bilirubin = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    crp = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    tsh = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    # ICI Treatment Status at This Visit
    ici_given = models.CharField(max_length=100, null=True, blank=True)
    reason_if_held = models.CharField(max_length=255, null=True, blank=True)
    cumulative_cycles = models.IntegerField(null=True, blank=True)
    dose_modification = models.CharField(max_length=100, null=True, blank=True)
    dose_modification_details = models.CharField(max_length=255, null=True, blank=True)

    # Non-ICI Treatment at This Visit
    treatment_given = models.CharField(max_length=100, null=True, blank=True)
    other_treatment_name = models.CharField(max_length=255, null=True, blank=True)
    chemo_date = models.DateField(null=True, blank=True)
    non_ici_doses_modifications = models.CharField(max_length=255, null=True, blank=True)
    non_ici_treatment_notes = models.TextField(null=True, blank=True)
    
    # Treatment Response Assessment
    response_criteria_used = models.ForeignKey(FollowupResponseCriteria, on_delete=models.SET_NULL, null=True, blank=True)
    response_assessment = models.ForeignKey(FollowupResponseAssessment, on_delete=models.SET_NULL, null=True, blank=True)
    best_overall_response = models.ForeignKey(FollowupBestOverallResponse, on_delete=models.SET_NULL, null=True, blank=True)
    response_notes = models.TextField(null=True, blank=True)

    # Event at This Visit
    disease_event_type = models.ForeignKey(FollowupDiseaseEventType, on_delete=models.SET_NULL, null=True, blank=True)
    date_of_event = models.DateField(null=True, blank=True)
    date_of_death = models.DateField(null=True, blank=True)

    # Chemotherapy / Non-ICI Toxicity
    chemo_tox = models.CharField(max_length=255, null=True, blank=True)
    chemo_grade = models.CharField(max_length=50, null=True, blank=True)
    chemo_tolerance = models.CharField(max_length=100, null=True, blank=True)
    chemo_toxicity_details = models.TextField(null=True, blank=True)

    # ICI-Related Toxicities (irAEs)
    irae_tox = models.CharField(max_length=255, null=True, blank=True)
    irae_grade = models.CharField(max_length=50, null=True, blank=True)
    ici_held_for_irae = models.CharField(max_length=100, null=True, blank=True)
    irae_details = models.TextField(null=True, blank=True)

    # Supportive Care & Hospitalisations
    hospitalisation = models.CharField(max_length=100, null=True, blank=True)
    hospitalisation_details = models.CharField(max_length=255, null=True, blank=True)
    supportive_care = models.TextField(null=True, blank=True)
    concomitant_medications_changed = models.TextField(null=True, blank=True)

    # Follow-Up Scan Results
    fu_scan = models.CharField(max_length=255, null=True, blank=True)
    date_of_scans = models.DateField(null=True, blank=True)
    scan_findings = models.TextField(null=True, blank=True)

    # Tumour Markers
    cea = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    ca_19_9 = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    ca_125 = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    afp = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    psa = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    marker_ldh = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    other_marker = models.CharField(max_length=255, null=True, blank=True)
    
    # Next Treatment Plan
    plan_for_next_cycle = models.ForeignKey(FollowupNextPlan, on_delete=models.SET_NULL, null=True, blank=True)
    new_regimen = models.CharField(max_length=255, null=True, blank=True)
    detailed_treatment_plan = models.TextField(null=True, blank=True)
    next_visit_date = models.DateField(null=True, blank=True)
    last_followup_date = models.DateField(null=True, blank=True)
    
    # Follow-Up Visit Summary
    clinical_summary = models.TextField(null=True, blank=True)

    # Auth details
    name_of_person_completing_the_form = models.CharField(max_length=200, null=True, blank=True)
    date_of_completion_of_this_form = models.DateField(null=True, blank=True)
    is_complete = models.BooleanField(default=False)
    approval_status = models.ForeignKey(ApprovalStatus, on_delete=models.SET_NULL, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "followup_visit_form"
        ordering = ["-date_of_followup"]
        verbose_name = "Follow-up Visit Form"
        verbose_name_plural = "Follow-up Visit Forms"

    def __str__(self):
        patient_name = self.patient.full_name if self.patient else "Unknown"
        return f"Follow-up #{self.visit_no} - {patient_name} - {self.date_of_followup}"


class PatientFollowUpDocument(models.Model):
    SCAN_REPORT = "scan_report"
    OTHER_DOCUMENT = "other_document"
    CATEGORY_CHOICES = [
        (SCAN_REPORT, "Scan Report"),
        (OTHER_DOCUMENT, "Other Visit Document"),
    ]

    visit = models.ForeignKey(FollowupVisitForm, on_delete=models.CASCADE, related_name="documents")
    patient = models.ForeignKey(PatientCoreForm, on_delete=models.CASCADE, null=True, blank=True, related_name="%(class)s_patient")
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES)
    file = models.FileField(upload_to=followup_document_path)
    original_name = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "followup_document"
        ordering = ["category", "uploaded_at"]
        verbose_name = "Patient Follow-Up Document"
        verbose_name_plural = "Patient Follow-Up Documents"

    def __str__(self):
        return self.original_name or self.file.name


def legacy_followup_document_path(instance, filename):
    return f"followup_documents/legacy/{filename}"



