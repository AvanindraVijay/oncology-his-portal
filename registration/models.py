import os
from django.db import models
from django.contrib.auth import get_user_model
from django.conf import settings

# ── Reuse the same lookup imports already present in this app ─────────────────
from master.models import (
    Gender,
    MaritalStatus,
    RHBsAg,
    RAntiHCV,
    RHIV,
    RStatus,
    Laterality,
    LateralityPairedSite,
    RClinicalStage,
    RIMDCRiskScore,
    RTreatmentMain,
    RTreatmentSub,
    RClinicalTrail,
    CoMorbidities,
    CoMorbiditieOptions,
    Habits,
    HabitOptions,
    ECOGStatus,
    RDifferentiationGrade,
    RLymphovascularInvasion,
    RPerineuralInvasion,
    RSurgicalMargins,
    RMSIStatus,
    RHER2Status,
    REGFRMutation,
    RALKFusion,
    RROS1Fusion,
    RKRASMutation,
    RBRAFMutation,
    RPrimaryImagingModality,
    RSurgeryPerformed,
    RSurgicalIntent,
    RLymphNodeDissection,
    RRadiationGiven,
    RRadiationTechnique,
    RLineofTherapy,
    RICIAgent,
    RICIFrequency,
    RFollowUpFrequency,
    RInformedConsentObtained,
    RPalliativeCareReferral,
    
)

from core_from.models import PatientCoreForm

User = get_user_model()


# ── CORE FORM — the single anchor record for every registration ───────────────


class DemographicRegistrationForm(models.Model):

    core_form = models.OneToOneField(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name="demographics",
        verbose_name="Core Registration",
        null=True,
        blank=True,
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_demographic_registration_forms",
        verbose_name="Created By",
    )
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_demographic_registration_forms",
        verbose_name="Updated By",
    )

    institute = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Institute / Hospital",
    )
    mdt_case_no = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="MDTC / Case No.",
    )
    hospital_reg_no = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Hospital Registration No.",
    )

    first_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="First Name",
    )
    middle_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Middle Name",
    )
    last_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Last Name",
    )
    patient_fullname = models.CharField(
        max_length=300,
        blank=True,
        null=True,
        verbose_name="Full Name",
        db_index=True,
    )
    dob = models.DateField(
        blank=True,
        null=True,
        verbose_name="Date of Birth",
    )
    age = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Age (years)",
    )
    sex = models.ForeignKey(
        Gender,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="registration_forms",
        verbose_name="Sex at Birth",
    )
    marital_status = models.ForeignKey(
        MaritalStatus,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="registration_forms",
        verbose_name="Marital Status",
    )
    marital_status_others = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name="Marital Status Others",
    )
    comorbidities_others_specify = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Comorbidities Others Specify",
    )

    height_cm = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="Height (cm)",
    )
    weight_kg = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="Weight (kg)",
    )
    bsa = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="BSA (m²)",
    )
    phone_1 = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        verbose_name="Phone 1",
    )
    phone_2 = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        verbose_name="Phone 2",
    )
    relation_contact = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Relation (Contact Person)",
    )
    address = models.TextField(
        blank=True,
        null=True,
        verbose_name="Address",
    )
    occupation = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name="Occupation",
    )


    smoking_pack_years = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Smoking Pack-Years",
    )
    family_history_cancer = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Family History of Cancer",
    )
    allergies = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Allergies",
    )

    medications = models.TextField(
        blank=True,
        null=True,
        verbose_name="Current Medications at Registration",
    )
    
    hbsag = models.ForeignKey(
        RHBsAg,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="HBsAg",
    )
    anti_hcv = models.ForeignKey(
        RAntiHCV,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Anti-HCV",
    )
    hiv = models.ForeignKey(
        RHIV,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="HIV",
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if self.height_cm and self.weight_kg:
            try:
                import math
                h = float(self.height_cm)
                w = float(self.weight_kg)
                if h > 0 and w > 0:
                    bsa_val = math.sqrt((h * w) / 3600.0)
                    from decimal import Decimal
                    self.bsa = Decimal(f"{bsa_val:.2f}")
                else:
                    self.bsa = None
            except (ValueError, TypeError):
                self.bsa = None
        else:
            self.bsa = None
        super().save(*args, **kwargs)
    
    class Meta:
        db_table = "patient_demographic_registration_form"
        ordering = ["-created_at"]
        verbose_name = "Patient Demographic Registration Form"
        verbose_name_plural = "Patient Demographic Registration Forms"

    @property
    def patient_name(self):
        return self.patient_fullname

    def __str__(self):
        return f"Registration – {self.patient_name or 'Unknown'} ({self.hospital_reg_no or '—'})"

class PatientProblem(models.Model):

    demographics = models.ForeignKey(
        DemographicRegistrationForm,
        on_delete=models.CASCADE,
        related_name="problems",
        verbose_name="Demographic Registration Form",
    )
    added_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="added_patient_problems",
        verbose_name="Added By",
    )

    name = models.CharField(
        max_length=255,
        verbose_name="Problem",
    )
    status = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Status",
    )
    date = models.DateField(
        blank=True,
        null=True,
        verbose_name="Date",
    )
    note = models.TextField(
        blank=True,
        verbose_name="Notes",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "patient_problem"
        ordering = ["created_at"]
        verbose_name = "Patient Problem"
        verbose_name_plural = "Patient Problems"

    def __str__(self):
        return f"{self.name} ({self.status or '—'}) – form {self.demographic_form_id}"

    
class ClinicalRegistrationForm(models.Model):

    core_form = models.OneToOneField(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name="clinical",
        verbose_name="Core Registration",
        null=True,
        blank=True,
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_clinical_registration_forms",
        verbose_name="Created By",
    )
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_clinical_registration_forms",
        verbose_name="Updated By",
    )

    clinical_summary = models.TextField(
        blank=True,
        null=True,
        verbose_name="History / Examination / Evaluation / Plan of Treatment",
    )

    primary_diagnosis = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Primary Diagnosis",
    )
    primary_organ = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Primary Site / Organ",
    )
    date_of_diagnosis = models.DateField(
        blank=True,
        null=True,
        verbose_name="Date of Diagnosis",
    )
    laterality = models.ForeignKey(
        Laterality,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="registration_forms",
        verbose_name="Laterality",
    )
    if_laterality_is_paired_site = models.ForeignKey(
        LateralityPairedSite,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="registration_forms",
        verbose_name="Laterality — Paired Site Detail",
    )
    tnm = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="TNM",
    )

    clinical_stage = models.ForeignKey(
        RClinicalStage,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Clinical Stage",
    )
    pathological_stage = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Pathological Stage",
    )
    t_category = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name="T Category",
    )
    n_category = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name="N Category",
    )
    m_category = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name="M Category",
    )
    ecog_ps = models.ForeignKey(
        ECOGStatus,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="registration_forms",
        verbose_name="ECOG PS at Registration",
    )
    metastatic_sites = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Metastatic Sites",
    )

    
    imdc_risk = models.ForeignKey(
        RIMDCRiskScore,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="IMDC / Risk Score",
    )

    mdt_date = models.DateField(
        blank=True,
        null=True,
        verbose_name="MDT Date",
    )
    mdt_recommendation = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="MDT Recommendation",
    )
    mdt_notes = models.TextField(
        blank=True,
        null=True,
        verbose_name="MDT Discussion Notes",
    )
    
    treatment_intent_main = models.ForeignKey(
        RTreatmentMain,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Treatment Intent",
    )
    
    treatment_intent_if_curative = models.ForeignKey(
        RTreatmentSub,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Treatment Intent If Curative",
    )
    
    clinical_trial_eligibility = models.ForeignKey(
        RClinicalTrail,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Clinical Trial Eligibility",
    )
    
    trial_name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Trial Name / Protocol",
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "patient_clinical_registration_form"
        ordering = ["-created_at"]
        verbose_name = "Patient Clinical Registration Form"
        verbose_name_plural = "Patient Clinical Registration Forms"

    @property
    def patient_name(self):
        if self.core_form:
            return self.core_form.patient_name
        return None

    @property
    def hospital_reg_no(self):
        if self.core_form:
            return self.core_form.hospital_reg
        return None

    def __str__(self):
        return f"Registration – {self.patient_name or 'Unknown'} ({self.hospital_reg_no or '—'})"

def clinical_document_upload_path(instance, filename):
    """Organise uploads under:  clinical_docs/<clinical_form_id>/<doc_type>/<filename>"""
    return os.path.join(
        "clinical_docs",
        str(instance.clinical_form_id),
        instance.doc_type,
        filename,
    )


class ClinicalDocument(models.Model):

    DOC_TYPE_CHOICES = [
        ("pathology",  "Biopsy / Pathology Report"),
        ("molecular",  "Molecular Profile / NGS PDF"),
        ("imaging",    "Baseline Imaging"),
        ("other",      "Other Document"),
    ]

    clinical_form = models.ForeignKey(
        ClinicalRegistrationForm,
        on_delete=models.CASCADE,
        related_name="documents",
        verbose_name="Clinical Registration Form",
    )
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploaded_clinical_documents",
        verbose_name="Uploaded By",
    )
    doc_type = models.CharField(
        max_length=20,
        choices=DOC_TYPE_CHOICES,
        verbose_name="Document Type",
    )
    file = models.FileField(
        upload_to=clinical_document_upload_path,
        verbose_name="File",
    )
    original_filename = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Original Filename",
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(
        default=True,
        verbose_name="Active (visible in forms)",
    )

    class Meta:
        db_table = "patient_clinical_document"
        ordering = ["doc_type", "uploaded_at"]
        verbose_name = "Clinical Document"
        verbose_name_plural = "Clinical Documents"

    def save(self, *args, **kwargs):
        if not self.original_filename and self.file:
            self.original_filename = self.file.name.split("/")[-1]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.get_doc_type_display()} – {self.original_filename}"

    
class LabsRegistrationForm(models.Model):

    core_form = models.OneToOneField(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name="labs",
        verbose_name="Core Registration",
        null=True,
        blank=True,
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_labs_registration_forms",
        verbose_name="Created By",
    )
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_labs_registration_forms",
        verbose_name="Updated By",
    )
    
    hb = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, verbose_name="Hb (g/dL)")
    tlc = models.DecimalField(max_digits=7, decimal_places=2, blank=True, null=True, verbose_name="TLC (x10³/uL)")
    anc = models.DecimalField(max_digits=7, decimal_places=2, blank=True, null=True, verbose_name="ANC (x10³/uL)")
    nlr = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True, verbose_name="NLR")
    platelet = models.DecimalField(max_digits=7, decimal_places=2, blank=True, null=True, verbose_name="Platelet (x10³/uL)")
    plr = models.DecimalField(max_digits=7, decimal_places=2, blank=True, null=True, verbose_name="PLR (Plt/ALC ratio)")
    mcv = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, verbose_name="MCV (fL)")
    pt_inr = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, verbose_name="PT/INR")
    
    albumin = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, verbose_name="Albumin (g/dL)")
    globulin = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, verbose_name="Globulin (g/dL)")
    ldh = models.DecimalField(max_digits=7, decimal_places=2, blank=True, null=True, verbose_name="LDH (U/L)")
    crp = models.DecimalField(max_digits=7, decimal_places=2, blank=True, null=True, verbose_name="CRP (mg/L)")
    creatinine = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, verbose_name="Creatinine (mg/dL)")
    egfr = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True, verbose_name="eGFR (mL/min)")
    alt = models.DecimalField(max_digits=7, decimal_places=2, blank=True, null=True, verbose_name="ALT / SGPT (U/L)")
    ast = models.DecimalField(max_digits=7, decimal_places=2, blank=True, null=True, verbose_name="AST / SGOT (U/L)")
    bilirubin_total = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, verbose_name="Bilirubin Total (mg/dL)")
    alp = models.DecimalField(max_digits=7, decimal_places=2, blank=True, null=True, verbose_name="ALP (U/L)")
    uric_acid = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, verbose_name="Uric Acid (mg/dL)")
    calcium = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, verbose_name="Calcium (mg/dL)")
    sodium = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, verbose_name="Sodium (mEq/L)")
    potassium = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, verbose_name="Potassium (mEq/L)")
    tsh = models.DecimalField(max_digits=7, decimal_places=2, blank=True, null=True, verbose_name="TSH (uIU/mL)")
    hba1c = models.DecimalField(max_digits=4, decimal_places=2, blank=True, null=True, verbose_name="HbA1c (%)")
    
    cea = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True, verbose_name="CEA (ng/mL)")
    ca_19_9 = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="CA 19-9 (U/mL)")
    ca_125 = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="CA 125 (U/mL)")
    afp = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="AFP (ng/mL)")
    psa = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True, verbose_name="PSA (ng/mL)")
    ca_15_3 = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="CA 15-3 (U/mL)")
    beta_hcg = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Beta-HCG (IU/L)")
    calcitonin = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Calcitonin (pg/mL)")

    histology = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Histology / Morphology",
    )
    
    grade = models.ForeignKey(
        RDifferentiationGrade,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Differentiation / Grade",
    )
    
    biopsy_site = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Biopsy Site",
    )
    biopsy_date = models.DateField(
        blank=True,
        null=True,
        verbose_name="Biopsy Date",
    )
    tumour_size = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Tumour Size (cm)",
    )
    
    lvi = models.ForeignKey(
        RLymphovascularInvasion,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Lymphovascular Invasion",
    )
    pni = models.ForeignKey(
        RPerineuralInvasion,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Perineural Invasion",
    )

    surgical_margins = models.ForeignKey(
        RSurgicalMargins,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Surgical Margins",
    )
    
    ki67 = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Ki-67 / Proliferation Index",
    )
    
    ihc_profile = models.TextField(
        blank=True,
        null=True,
        verbose_name="IHC Profile",
    )

    msi_status = models.ForeignKey(
        RMSIStatus,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="MSI Status",
    )
    
    pdl1 = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="PDL1 Expression",
    )
    tmb = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="TMB",
    )


    her2_status = models.ForeignKey(
        RHER2Status,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="HER2 Status",
    )

    egfr_mutation = models.ForeignKey(
        REGFRMutation,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="EGFR Mutation",
    )

    alk_fusion = models.ForeignKey(
        RALKFusion,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="ALK Fusion",
    )
    
    ros1_fusion = models.ForeignKey(
        RROS1Fusion,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="ROS1 Fusion",
    )

    kras_mutation = models.ForeignKey(
        RKRASMutation,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="KRAS Mutation",
    )

    braf_mutation = models.ForeignKey(
        RBRAFMutation,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="BRAF Mutation",
    )
    
    molecular_profile = models.TextField(
        blank=True,
        null=True,
        verbose_name="NGS / Comprehensive Molecular Profile",
    )
    
    primary_imaging = models.ForeignKey(
        RPrimaryImagingModality,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Primary Imaging Modality",
    )
    imaging_date = models.DateField(
        blank=True,
        null=True,
        verbose_name="Imaging Date",
    )
    imaging_summary = models.TextField(
        blank=True,
        null=True,
        verbose_name="Imaging Findings / Radiologist Summary",
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "patient_labs_registration_form"
        ordering = ["-created_at"]
        verbose_name = "Patient Labs Registration Form"
        verbose_name_plural = "Patient Labs Registration Forms"

    @property
    def patient_name(self):
        if self.core_form:
            return self.core_form.patient_name
        return None

    @property
    def hospital_reg_no(self):
        if self.core_form:
            return self.core_form.hospital_reg
        return None

    def __str__(self):
        return f"Registration – {self.patient_name or 'Unknown'} ({self.hospital_reg_no or '—'})"

class TreatmentRegistrationForm(models.Model):
    
    core_form = models.OneToOneField(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name="treatment",
        verbose_name="Core Registration",
        null=True,
        blank=True,
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_treatment_registration_forms",
        verbose_name="Created By",
    )
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_treatment_registration_forms",
        verbose_name="Updated By",
    )
    
    surgery = models.ForeignKey(
        RSurgeryPerformed,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Surgery Performed",
    )
    surgical_procedure = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Surgical Procedure",
    )
    date_surgery = models.DateField(
        blank=True,
        null=True,
        verbose_name="Date of Surgery",
    )

    surgical_intent = models.ForeignKey(
        RSurgicalIntent,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Surgical Intent",
    )

    lymph_node_dissection = models.ForeignKey(
        RLymphNodeDissection,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Lymph Node Dissection",
    )
    nodes_removed_positive = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Nodes Removed / Positive",
    )
    surgery_notes = models.TextField(
        blank=True,
        null=True,
        verbose_name="Surgical Notes / Operative Findings",
    )
    surgical_complications = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Surgical Complications",
    )
    hospital_stay_days = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Hospital Stay (days)",
    )
    
    radiation_given = models.ForeignKey(
        RRadiationGiven,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Radiation Given",
    )
    
    rad_technique = models.ForeignKey(
        RRadiationTechnique,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Radiation Technique",
    )
    rad_site = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Treatment Site / Volume",
    )
    rad_dose_gy = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="Total Dose (Gy)",
    )
    rad_fractions = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Fractions",
    )
    rad_dose_per_fraction = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        verbose_name="Dose per Fraction (Gy)",
    )
    date_rt_start = models.DateField(
        blank=True,
        null=True,
        verbose_name="RT Start Date",
    )
    date_rt_end = models.DateField(
        blank=True,
        null=True,
        verbose_name="RT End Date",
    )
    rad_concurrent_therapy = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Concurrent Systemic Therapy",
    )
    radiation_notes = models.TextField(
        blank=True,
        null=True,
        verbose_name="Radiation Notes / Acute Toxicity",
    )

    line_of_therapy = models.ForeignKey(
        RLineofTherapy,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Line of Therapy",
    )
    primary_regimen = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Primary Regimen",
    )
    planned_cycles = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Planned Cycles",
    )
    date_chemo_start = models.DateField(
        blank=True,
        null=True,
        verbose_name="Chemotherapy Start Date",
    )
    chemo_dose_schedule = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Dose / Schedule",
    )

    ici_agent = models.ForeignKey(
        RICIAgent,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="ICI Agent",
    )
    ici_dose = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="ICI Dose",
    )

    ici_frequency = models.ForeignKey(
        RICIFrequency,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="ICI Frequency",
    )
    ici_combination = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="ICI Combination",
    )
    date_ici_start = models.DateField(
        blank=True,
        null=True,
        verbose_name="ICI Start Date",
    )

    targeted_agent = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Targeted Agent",
    )
    targeted_dose_schedule = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Targeted Dose / Schedule",
    )
    targeted_biomarker = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Biomarker Indication",
    )

    full_regimen_details = models.TextField(
        blank=True,
        null=True,
        verbose_name="Non-ICI / Full Regimen Details",
    )
    prior_treatment_history = models.TextField(
        blank=True,
        null=True,
        verbose_name="Prior Chemotherapy, Surgery, Radiation History",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "patient_treatment_registration_form"
        ordering = ["-created_at"]
        verbose_name = "Patient Treatment Registration Form"
        verbose_name_plural = "Patient Treatment Registration Forms"

    @property
    def patient_name(self):
        if self.core_form:
            return self.core_form.patient_name
        return None

    @property
    def hospital_reg_no(self):
        if self.core_form:
            return self.core_form.hospital_reg
        return None

    def __str__(self):
        return f"Registration – {self.patient_name or 'Unknown'} ({self.hospital_reg_no or '—'})"


class FollowUpRegistrationForm(models.Model):
    
    core_form = models.OneToOneField(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name="followup",
        verbose_name="Core Registration",
        null=True,
        blank=True,
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_followup_registration_forms",
        verbose_name="Created By",
    )
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="updated_followup_registration_forms",
        verbose_name="Updated By",
    )
    
    date_first_followup = models.DateField(
        blank=True,
        null=True,
        verbose_name="First Follow-Up Date",
    )

    followup_frequency = models.ForeignKey(
        RFollowUpFrequency,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Follow-Up Frequency",
    )
    reassessment_plan = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Reassessment Plan",
    )
    
    registration_summary = models.TextField(
        blank=True,
        null=True,
        verbose_name="Complete Registration Summary",
    )
    
    informed_consent = models.ForeignKey(
        RInformedConsentObtained,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Informed Consent Obtained",
    )

    palliative_referral = models.ForeignKey(
        RPalliativeCareReferral,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Palliative Care Referral",
    )
    counselling_notes = models.TextField(
        blank=True,
        null=True,
        verbose_name="Counselling Notes",
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "patient_followup_registration_form"
        ordering = ["-created_at"]
        verbose_name = "Patient FollowUp Registration Form"
        verbose_name_plural = "Patient FollowUp Registration Forms"

    @property
    def patient_name(self):
        if self.core_form:
            return self.core_form.patient_name
        return None

    @property
    def hospital_reg_no(self):
        if self.core_form:
            return self.core_form.hospital_reg
        return None

    def __str__(self):
        return f"Registration – {self.patient_name or 'Unknown'} ({self.hospital_reg_no or '—'})"


class PatientHabit(models.Model):
    demographics = models.ForeignKey(
        'registration.DemographicRegistrationForm',
        on_delete=models.CASCADE,
        related_name="patient_habits",
        null=True,
        blank=True
    )
    habit = models.ForeignKey(
        Habits,
        on_delete=models.CASCADE,
        related_name="patient_habits"
    )
    habit_option = models.ForeignKey(
        HabitOptions,
        on_delete=models.CASCADE,
        related_name="patient_habits"
    )
    duration_months = models.PositiveIntegerField(blank=True, null=True)

    class Meta:
        db_table = "patient_habit"
        verbose_name = "Patient Habit"
        verbose_name_plural = "Patient Habits"

    def __str__(self):
        return f"{self.demographics} - {self.habit} ({self.habit_option})"


class PatientCoMorbidity(models.Model):
    demographics = models.ForeignKey(
        'registration.DemographicRegistrationForm',
        on_delete=models.CASCADE,
        related_name="patient_co_morbidities",
        null=True,
        blank=True
    )
    co_morbidity = models.ForeignKey(
        CoMorbidities,
        on_delete=models.CASCADE,
        related_name="patient_co_morbidities"
    )
    co_morbidity_option = models.ForeignKey(
        CoMorbiditieOptions,
        on_delete=models.CASCADE,
        related_name="patient_co_morbidities"
    )
    duration_months = models.PositiveIntegerField(blank=True, null=True)

    class Meta:
        db_table = "patient_co_morbidity"
        verbose_name = "Patient Co-Morbidity"
        verbose_name_plural = "Patient Co-Morbidities"

    def __str__(self):
        return f"{self.demographics} - {self.co_morbidity} ({self.co_morbidity_option})"