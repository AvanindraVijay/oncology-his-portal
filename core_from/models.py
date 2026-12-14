import os
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.conf import settings

# Import all master lookup models from the master app
from master.models import (
    Habits,
    HabitOptions,
    CoMorbidities,
    CoMorbiditieOptions,
    CaseRegistrationThrough,
    ReferralType,
    Gender,
    UniqueIdentificationType,
    ResidenceType,
    RelativeType,
    State,
    MaritalStatus,
    EducationLevel,
    CancerType,
    RelativeDegree,
    MethodOfDiagnosis,
    MicroscopicMethod,
    XRayMethod,
    DiagnosticOtherMethod,
    Laterality,
    LateralityPairedSite,
    SequenceType,
    ClinicalExtentOfDisease,
    StagingSystem,
    TreatmentAllopathicType,
    TreatmentIntention,
    TreatmentRole,
    CDTDetails,
    TargetedTherapyType,
    ECOGStatus,
    ApprovalStatus,
    ICDOTopography,
    ICDOMorphology,
)

User = get_user_model()


class PatientCoreForm(models.Model):

    submitted_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="submitted_core_forms"
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='patients_created'
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='patients_updated'
    )

    appointed_doctor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None,
        related_name="appointed_doctor",
    )

    # ── Section I: Identifying Information ───────────────────────────────────
    centre_code = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="Hospital Center Code"
    )
    hbcr_no = models.CharField(
        max_length=100, blank=True, null=True, db_index=True, verbose_name="Patient Registry Number"
    )
    department_name = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Name of Department"
    )
    unit_number = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Medical Unit ID"
    )
    date_reg = models.DateField(
        blank=True, null=True, verbose_name="Date of Reporting at RI"
    )

    case_reg_through = models.ForeignKey(
        CaseRegistrationThrough,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Case Registered Through",
        related_name="core_forms",
    )
    case_reg_through_others = models.CharField(max_length=200, blank=True, null=True)

    type_of_referral = models.ForeignKey(
        ReferralType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Type of Referral",
        related_name="core_forms",
    )

    name_of_the_facility = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Name of the facility"
    )
    facility_city = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Facility City"
    )
    facility_district = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Facility District"
    )
    facility_pin_code = models.CharField(
        max_length=20, blank=True, null=True, verbose_name="Facility Pin Code"
    )

    date_of_first_diagnosis = models.DateField(
        blank=True, null=True, verbose_name="Date of First Diagnosis"
    )

    # ── Section II: Patient Demographics ─────────────────────────────────────
    name_of_relative_type = models.ForeignKey(
        RelativeType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Type of Relavtive",
        related_name="core_forms",
    )
    name_of_relative = models.CharField(
        max_length=200, blank=True, null=True, verbose_name="Name of Relative / Kin"
    )

    # Current Address
    residence_type = models.ForeignKey(
        ResidenceType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Place of Usual Residence",
        related_name="core_forms",
    )
    house_no = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="House No."
    )
    road_street_name = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Road / Street Name"
    )
    area_locality_panchayat = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Area / Locality"
    )
    ward_corporation = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Ward / Corporation"
    )
    village_city_town = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Village / City / Town"
    )
    sub_unit_district = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Sub-Unit of District"
    )
    district = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="District"
    )
    pin_code = models.CharField(
        max_length=20, blank=True, null=True, verbose_name="Pin Code"
    )

    state_ut = models.ForeignKey(
        State,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="State / UT",
        related_name="current_state_forms",
    )

    email = models.EmailField(blank=True, null=True, verbose_name="Email ID")
    duration_of_stay_years = models.PositiveIntegerField(
        null=True, blank=True, verbose_name="Duration of Stay (years)"
    )

    # Permanent Address
    permanent_village_town_city = models.CharField(max_length=255, blank=True, null=True)
    permanent_district = models.CharField(max_length=255, blank=True, null=True)
    permanent_pin_code = models.CharField(max_length=20, blank=True, null=True)
    permanent_state_ut = models.ForeignKey(
        State,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Permanent State / UT",
        related_name="permanent_state_forms",
    )

    # Other Address
    other_village_town_city = models.CharField(max_length=255, blank=True, null=True)
    other_district = models.CharField(max_length=255, blank=True, null=True)
    other_pin_code = models.CharField(max_length=20, blank=True, null=True)
    other_state_ut = models.ForeignKey(
        State,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Other State / UT",
        related_name="other_state_forms",
    )

    education = models.ForeignKey(
        EducationLevel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Education",
        related_name="core_forms",
    )
    education_others = models.CharField(max_length=200, blank=True, null=True)

    # Property methods mapping to PatientHabit and PatientCoMorbidity
    @property
    def smoking(self):
        h = self.patient_habits.filter(habit__code="smoking").first()
        return h.habit_option if h else None

    @property
    def smoking_duration(self):
        h = self.patient_habits.filter(habit__code="smoking").first()
        return h.duration_months if h else 0

    @property
    def smokeless(self):
        h = self.patient_habits.filter(habit__code="smokeless").first()
        return h.habit_option if h else None

    @property
    def smokeless_duration(self):
        h = self.patient_habits.filter(habit__code="smokeless").first()
        return h.duration_months if h else 0

    @property
    def tobacco(self):
        h = self.patient_habits.filter(habit__code="betel_nut_wit_tobacco").first()
        return h.habit_option if h else None

    @property
    def tobacco_duration(self):
        h = self.patient_habits.filter(habit__code="betel_nut_wit_tobacco").first()
        return h.duration_months if h else 0

    @property
    def without_tobacco(self):
        h = self.patient_habits.filter(habit__code="betel_nut_without_tobacco").first()
        return h.habit_option if h else None

    @property
    def without_tobacco_duration(self):
        h = self.patient_habits.filter(habit__code="betel_nut_without_tobacco").first()
        return h.duration_months if h else 0

    @property
    def alcohol(self):
        h = self.patient_habits.filter(habit__code="alcohol_use").first()
        return h.habit_option if h else None

    @property
    def alcohol_duration(self):
        h = self.patient_habits.filter(habit__code="alcohol_use").first()
        return h.duration_months if h else 0

    # Comorbidities properties
    @property
    def tuberculosis(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="tuberculosis").first()
        return c.co_morbidity_option if c else None

    @property
    def tuberculosis_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="tuberculosis").first()
        return c.duration_months if c else 0

    @property
    def hypertension(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="hypertension").first()
        return c.co_morbidity_option if c else None

    @property
    def hypertension_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="hypertension").first()
        return c.duration_months if c else 0

    @property
    def diabetes(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="diabetes").first()
        return c.co_morbidity_option if c else None

    @property
    def diabetes_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="diabetes").first()
        return c.duration_months if c else 0

    @property
    def heart_disease(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="ischemic_heart_disease").first()
        return c.co_morbidity_option if c else None

    @property
    def heart_disease_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="ischemic_heart_disease").first()
        return c.duration_months if c else 0

    @property
    def ischemic_heart_disease(self):
        return self.heart_disease

    @property
    def ischemic_heart_disease_duration(self):
        return self.heart_disease_duration

    @property
    def asthma_copd(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="bronchial_asthma_copd").first()
        return c.co_morbidity_option if c else None

    @property
    def asthma_copd_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="bronchial_asthma_copd").first()
        return c.duration_months if c else 0

    @property
    def stroke(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="stroke").first()
        return c.co_morbidity_option if c else None

    @property
    def stroke_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="stroke").first()
        return c.duration_months if c else 0

    @property
    def depression(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="depression").first()
        return c.co_morbidity_option if c else None

    @property
    def depression_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="depression").first()
        return c.duration_months if c else 0

    @property
    def hepatitis_b(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="chronic_hepatitis_b").first()
        return c.co_morbidity_option if c else None

    @property
    def hepatitis_b_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="chronic_hepatitis_b").first()
        return c.duration_months if c else 0

    @property
    def hepatitis_c(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="chronic_hepatitis_c").first()
        return c.co_morbidity_option if c else None

    @property
    def hepatitis_c_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="chronic_hepatitis_c").first()
        return c.duration_months if c else 0

    @property
    def nafld(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="nafld").first()
        return c.co_morbidity_option if c else None

    @property
    def nafld_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="nafld").first()
        return c.duration_months if c else 0

    @property
    def kidney_diseases(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="chronic_kidney_diseases").first()
        return c.co_morbidity_option if c else None

    @property
    def kidney_diseases_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="chronic_kidney_diseases").first()
        return c.duration_months if c else 0

    @property
    def aids(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="hiv_aids").first()
        return c.co_morbidity_option if c else None

    @property
    def aids_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="hiv_aids").first()
        return c.duration_months if c else 0

    @property
    def hypothyroidism(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="hypothyroidism").first()
        return c.co_morbidity_option if c else None

    @property
    def hypothyroidism_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="hypothyroidism").first()
        return c.duration_months if c else 0

    @property
    def comorbidities_others(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="other").first()
        return c.co_morbidity_option if c else None

    @property
    def comorbidities_others_duration(self):
        c = self.patient_comorbidities.filter(co_morbidity__code="other").first()
        return c.duration_months if c else 0

    @property
    def comorbidities_others_specify(self):
        try:
            return self.demographics.comorbidities_others_specify
        except Exception:
            return None

    # Anthropometric properties proxying to DemographicRegistrationForm
    @property
    def height_cm(self):
        if hasattr(self, '_pending_demo_updates') and 'height_cm' in self._pending_demo_updates:
            return self._pending_demo_updates['height_cm']
        try:
            return self.demographics.height_cm
        except Exception:
            return None

    @height_cm.setter
    def height_cm(self, value):
        self._set_demo_attr('height_cm', value)

    @property
    def weight_kg(self):
        if hasattr(self, '_pending_demo_updates') and 'weight_kg' in self._pending_demo_updates:
            return self._pending_demo_updates['weight_kg']
        try:
            return self.demographics.weight_kg
        except Exception:
            return None

    @weight_kg.setter
    def weight_kg(self, value):
        self._set_demo_attr('weight_kg', value)

    @property
    def patient_habits(self):
        try:
            return self.demographics.patient_habits
        except Exception:
            from registration.models import PatientHabit
            return PatientHabit.objects.none()

    @property
    def patient_co_morbidities(self):
        try:
            return self.demographics.patient_co_morbidities
        except Exception:
            from registration.models import PatientCoMorbidity
            return PatientCoMorbidity.objects.none()

    @property
    def patient_comorbidities(self):
        return self.patient_co_morbidities

    # ── Section III: Familial Cancer History ─────────────────────────────────
    has_familial_cancer = models.ForeignKey(
        CoMorbiditieOptions,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="History of Familial Cancers",
        related_name="familial_cancer_forms",
    )
    cancer_type = models.ForeignKey(
        CancerType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="core_forms",
    )
    relative_degree = models.ForeignKey(
        RelativeDegree,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="core_forms",
    )
    relative_degree_other = models.CharField(max_length=255, blank=True, null=True)

    primary_tumor_site = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Primary Tumour Site"
    )

    age_at_diagnosis = models.PositiveIntegerField(blank=True, null=True)
    date_of_diagnosis = models.DateField(blank=True, null=True)

    # ── Section III: Method of Diagnosis ─────────────────────────────────────
    microscopic_confirmation_later = models.ForeignKey(
        CoMorbiditieOptions,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Microscopic Confirmation Later",
        related_name="microscopic_confirmation_forms",
    )

    # ── Section III: Diagnostic Details ──────────────────────────────────────
    longest_duration_of_symptoms = models.PositiveIntegerField(
        blank=True,
        null=True,
        validators=[MinValueValidator(1)],
        verbose_name="Longest Duration of Symptoms (months)",
    )

    anatomical_site_of_specimen = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name="Anatomical Site of Specimen",
    )
    date_of_reporting = models.DateTimeField(
        null=True, blank=True, verbose_name="Date of Reporting"
    )

    morphology_description = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Morphology Description"
    )

    # --- ICD-O-3 Tumor Classification / Coding according to ICD-O-3: ---
    # PRIMARY SITE (TOPOGRAPHY)
    icdo3_primary_site_code = models.ForeignKey(
        ICDOTopography,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="ICD-O-3 Primary Site (Topography Code)",
        related_name="primary_core_forms",
    )
    topography_description = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Topography Description (Auto-filled)",
    )

    # PRIMARY HISTOLOGY (MORPHOLOGY)
    icdo3_primary_histology_code = models.ForeignKey(
        ICDOMorphology,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="ICD-O-3 Primary Histology (Morphology Code)",
        related_name="primary_core_forms",
    )

    primary_histology_morphology_description = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Morphology Description (Auto-filled)",
    )

    # SECONDARY SITE (TOPOGRAPHY)
    icdo3_secondary_site_topography_code = models.ForeignKey(
        ICDOTopography,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="ICD-O-3 Secondary Site (Topography Code)",
        related_name="secondary_core_forms",
    )
    secondary_site_description = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Secondary Site Description (Auto-filled)",
    )

    # METASTASIS MORPHOLOGY
    icdo3_metastasis_morphology_code = models.ForeignKey(
        ICDOMorphology,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="ICD-O-3 Metastasis Morphology Code",
        related_name="metastasis_core_forms",
    )
    morphology_of_metastasis_description = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Morphology of Metastasis Description (Auto-filled)",
    )

    # --- ICD-10 Classification ---
    icd10_tumor_site_code = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name="Site of Tumour (ICD-10) (Auto-filled)",
    )
    sequence = models.ForeignKey(
        SequenceType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="core_forms",
    )

    # ── Section IV: Clinical Stage & Treatment ────────────────────────────────
    ceod_before_cancer_treatment = models.ForeignKey(
        ClinicalExtentOfDisease,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Clinical Extent of Disease Before Cancer Directed Treatment",
        related_name="core_forms",
        db_column="ceod_before_cancer_treatment_id",
    )

    ceod_before_cancer_treatment_others = models.CharField(max_length=200, blank=True, null=True)

    staging_system = models.ForeignKey(
        StagingSystem,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Staging System",
        related_name="core_forms",
    )

    staging_system_others = models.CharField(max_length=200, blank=True, null=True)

    composite_stage = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="Composite Stage"
    )

    treatment_given_prior_to_registration_at_ri = (
        models.ForeignKey(
            CoMorbiditieOptions,
            on_delete=models.SET_NULL,
            null=True,
            blank=True,
            verbose_name="Treatment Given Prior to Registration at RI",
            related_name="treatment_prior_forms",
        )
    )

    # ── Q29 Prior Treatment (Outside RI) detail fields ────────────────────────
    prior_treatment_type  = models.ForeignKey(
        TreatmentAllopathicType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Type of Treatment Given Before RI",
        related_name="prior_core_forms",
    )

    prior_types_of_targeted_therapy = models.ForeignKey(
        TargetedTherapyType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Types of Targeted Therapy before RI",
        related_name="prior_core_forms",
    )

    prior_types_of_targeted_therapy_others = models.CharField(max_length=200, blank=True, null=True)

    ri_treatment_type  = models.ForeignKey(
        TreatmentAllopathicType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Type of Treatment Given given at RI",
        related_name="ri_core_forms",
    )

    ri_types_of_targeted_therapy = models.ForeignKey(
        TargetedTherapyType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Types of Targeted Therapy before RI",
        related_name="ri_core_forms",
    )

    ri_types_of_targeted_therapy_others = models.CharField(max_length=200, blank=True, null=True)

    # ── Section V: ECOG Performance Status ───────────────────────────────────
    ecog_status_known = models.BooleanField(
        verbose_name="Performance Status Known",
        choices=[(True, "Known"), (False, "Unknown")],
        null=True,
        blank=True,
    )
    date_of_death = models.DateField(
        blank=True, null=True, verbose_name="Date of Death"
    )

    # ── Section VI: Form Completion ───────────────────────────────────────────
    name_of_person_completing_form = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Name of Person Completing Form",
    )
    date_of_completion_of_this_form = models.DateField(
        blank=True, null=True, verbose_name="Date of Completion of this Form"
    )
    signature = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Signature"
    )

    # ── Tumour Board ──────────────────────────────────────────────────────────
    tumour_board_examined_by = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="Examined By (Tumour Board)"
    )
    tumour_board_remarks = models.TextField(
        blank=True, null=True, verbose_name="Tumour Board Remarks"
    )

    # ── Admin / Status Tracking ───────────────────────────────────────────────
    is_complete = models.BooleanField(default=False)
    approval_status = models.ForeignKey(
        ApprovalStatus,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None,
        related_name="core_forms",
    )

    remarks = models.TextField(blank=True, null=True, verbose_name="Remarks")
    mtdc_patient_id = models.CharField(max_length=100, blank=True, null=True, verbose_name="OncoCare Patient ID")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── Helper methods for demographic/clinical attribute proxying ───────────
    def _get_demo_attr(self, attr_name):
        if hasattr(self, '_pending_demo_updates') and attr_name in self._pending_demo_updates:
            return self._pending_demo_updates[attr_name]
        try:
            return getattr(self.demographics, attr_name)
        except Exception:
            return None

    def _set_demo_attr(self, attr_name, value):
        if not hasattr(self, '_pending_demo_updates'):
            self._pending_demo_updates = {}
        self._pending_demo_updates[attr_name] = value

    def _get_clinical_attr(self, attr_name):
        if hasattr(self, '_pending_clinical_updates') and attr_name in self._pending_clinical_updates:
            return self._pending_clinical_updates[attr_name]
        try:
            return getattr(self.clinical, attr_name)
        except Exception:
            return None

    def _set_clinical_attr(self, attr_name, value):
        if not hasattr(self, '_pending_clinical_updates'):
            self._pending_clinical_updates = {}
        self._pending_clinical_updates[attr_name] = value

    # ── Demographic Properties ───────────────────────────────────────────────
    @property
    def ri_name(self):
        return self._get_demo_attr('institute')

    @ri_name.setter
    def ri_name(self, value):
        self._set_demo_attr('institute', value)

    @property
    def hospital_reg(self):
        return self._get_demo_attr('hospital_reg_no')

    @hospital_reg.setter
    def hospital_reg(self, value):
        self._set_demo_attr('hospital_reg_no', value)

    @property
    def mtdc_registration_number(self):
        return self._get_demo_attr('mdt_case_no')

    @mtdc_registration_number.setter
    def mtdc_registration_number(self, value):
        self._set_demo_attr('mdt_case_no', value)

    @property
    def aadhaar_no(self):
        aadhaar = self.identifications.filter(id_type__code='aadhaar').first()
        return aadhaar.id_number if aadhaar else ""

    @property
    def first_name(self):
        return self._get_demo_attr('first_name')

    @first_name.setter
    def first_name(self, value):
        self._set_demo_attr('first_name', value)
        self._update_full_name()

    @property
    def middle_name(self):
        return self._get_demo_attr('middle_name')

    @middle_name.setter
    def middle_name(self, value):
        self._set_demo_attr('middle_name', value)
        self._update_full_name()

    @property
    def last_name(self):
        return self._get_demo_attr('last_name')

    @last_name.setter
    def last_name(self, value):
        self._set_demo_attr('last_name', value)
        self._update_full_name()

    def _update_full_name(self):
        fn = self.first_name or ""
        mn = self.middle_name or ""
        ln = self.last_name or ""
        parts = [part for part in [fn, mn, ln] if part]
        fullname = " ".join(parts) if parts else ""
        self._set_demo_attr('patient_fullname', fullname)

    @property
    def full_name(self):
        return self._get_demo_attr('patient_fullname')

    @full_name.setter
    def full_name(self, value):
        self._set_demo_attr('patient_fullname', value)

    @property
    def age(self):
        return self._get_demo_attr('age')

    @age.setter
    def age(self, value):
        self._set_demo_attr('age', value)

    @property
    def dob(self):
        return self._get_demo_attr('dob')

    @dob.setter
    def dob(self, value):
        self._set_demo_attr('dob', value)

    @property
    def Gender(self):
        return self._get_demo_attr('sex')

    @Gender.setter
    def Gender(self, value):
        self._set_demo_attr('sex', value)

    @property
    def mobile_no_1(self):
        return self._get_demo_attr('phone_1')

    @mobile_no_1.setter
    def mobile_no_1(self, value):
        self._set_demo_attr('phone_1', value)

    @property
    def mobile_no_2(self):
        return self._get_demo_attr('phone_2')

    @mobile_no_2.setter
    def mobile_no_2(self, value):
        self._set_demo_attr('phone_2', value)

    @property
    def marital_status(self):
        if hasattr(self, '_pending_demo_updates') and 'marital_status' in self._pending_demo_updates:
            return getattr(self, '_marital_status_instance', None)
        try:
            return self.demographics.marital_status
        except Exception:
            pass
        return None

    @marital_status.setter
    def marital_status(self, value):
        self._marital_status_instance = value
        self._set_demo_attr('marital_status', value)

    # ── Clinical Properties ──────────────────────────────────────────────────
    @property
    def primary_site_description(self):
        return self._get_clinical_attr('primary_organ')

    @primary_site_description.setter
    def primary_site_description(self, value):
        self._set_clinical_attr('primary_organ', value)

    @property
    def pathology_slide_no(self):
        return self._get_clinical_attr('pathological_stage')

    @pathology_slide_no.setter
    def pathology_slide_no(self, value):
        self._set_clinical_attr('pathological_stage', value)

    @property
    def tnm_t(self):
        return self._get_clinical_attr('t_category')

    @tnm_t.setter
    def tnm_t(self, value):
        self._set_clinical_attr('t_category', value)

    @property
    def tnm_n(self):
        return self._get_clinical_attr('n_category')

    @tnm_n.setter
    def tnm_n(self, value):
        self._set_clinical_attr('n_category', value)

    @property
    def tnm_m(self):
        return self._get_clinical_attr('m_category')

    @tnm_m.setter
    def tnm_m(self, value):
        self._set_clinical_attr('m_category', value)

    @property
    def laterality(self):
        if hasattr(self, '_pending_clinical_updates') and 'laterality' in self._pending_clinical_updates:
            return getattr(self, '_laterality_instance', None)
        try:
            return self.clinical.laterality
        except Exception:
            pass
        return None

    @laterality.setter
    def laterality(self, value):
        self._laterality_instance = value
        self._set_clinical_attr('laterality', value)

    @property
    def if_laterality_is_paired_site(self):
        if hasattr(self, '_pending_clinical_updates') and 'if_laterality_is_paired_site' in self._pending_clinical_updates:
            return getattr(self, '_if_laterality_is_paired_site_instance', None)
        try:
            return self.clinical.if_laterality_is_paired_site
        except Exception:
            pass
        return None

    @if_laterality_is_paired_site.setter
    def if_laterality_is_paired_site(self, value):
        self._if_laterality_is_paired_site_instance = value
        self._set_clinical_attr('if_laterality_is_paired_site', value)

    @property
    def marital_status_others(self):
        return self._get_demo_attr('marital_status_others')

    @marital_status_others.setter
    def marital_status_others(self, value):
        self._set_demo_attr('marital_status_others', value)

    @property
    def tnm(self):
        return self._get_clinical_attr('tnm')

    @tnm.setter
    def tnm(self, value):
        self._set_clinical_attr('tnm', value)

    @property
    def ecog_status(self):
        if hasattr(self, '_pending_clinical_updates') and 'ecog_ps' in self._pending_clinical_updates:
            return getattr(self, '_ecog_status_instance', None)
        try:
            return self.clinical.ecog_ps
        except Exception:
            pass
        return None

    @ecog_status.setter
    def ecog_status(self, value):
        self._ecog_status_instance = value
        self._set_clinical_attr('ecog_ps', value)

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)

        from registration.models import (
            DemographicRegistrationForm,
            ClinicalRegistrationForm,
            LabsRegistrationForm,
            TreatmentRegistrationForm,
            FollowUpRegistrationForm,
        )

        # 1. DemographicRegistrationForm
        demo_updates = getattr(self, '_pending_demo_updates', {})
        demo, demo_created = DemographicRegistrationForm.objects.get_or_create(core_form=self)
        if demo_created or not demo.created_by:
            if self.created_by:
                demo.created_by = self.created_by
        if self.updated_by:
            demo.updated_by = self.updated_by
        for attr, val in demo_updates.items():
            setattr(demo, attr, val)
        demo.save()
        self._pending_demo_updates = {}

        # 2. ClinicalRegistrationForm
        clinical_updates = getattr(self, '_pending_clinical_updates', {})
        clinical, clinical_created = ClinicalRegistrationForm.objects.get_or_create(core_form=self)
        if clinical_created or not clinical.created_by:
            if self.created_by:
                clinical.created_by = self.created_by
        if self.updated_by:
            clinical.updated_by = self.updated_by
        for attr, val in clinical_updates.items():
            setattr(clinical, attr, val)
        clinical.save()
        self._pending_clinical_updates = {}

        # 3. LabsRegistrationForm
        labs, labs_created = LabsRegistrationForm.objects.get_or_create(core_form=self)
        if labs_created or not labs.created_by:
            if self.created_by:
                labs.created_by = self.created_by
        if self.updated_by:
            labs.updated_by = self.updated_by
        labs.save()

        # 4. TreatmentRegistrationForm
        treatment, treatment_created = TreatmentRegistrationForm.objects.get_or_create(core_form=self)
        if treatment_created or not treatment.created_by:
            if self.created_by:
                treatment.created_by = self.created_by
        if self.updated_by:
            treatment.updated_by = self.updated_by
        treatment.save()

        # 5. FollowUpRegistrationForm
        followup, followup_created = FollowUpRegistrationForm.objects.get_or_create(core_form=self)
        if followup_created or not followup.created_by:
            if self.created_by:
                followup.created_by = self.created_by
        if self.updated_by:
            followup.updated_by = self.updated_by
        followup.save()

        # Clear cached relationships so they reload updated fields from the DB
        if hasattr(self, '_state') and hasattr(self._state, 'fields_cache'):
            self._state.fields_cache.pop('demographics', None)
            self._state.fields_cache.pop('clinical', None)
        if hasattr(self, '_demographics_cache'):
            try:
                delattr(self, '_demographics_cache')
            except AttributeError:
                pass
        if hasattr(self, '_clinical_cache'):
            try:
                delattr(self, '_clinical_cache')
            except AttributeError:
                pass

    @property
    def patient_name(self):
        return self.full_name

    @property
    def is_baseline_complete(self):
        """
        Check if baseline registry details are complete.
        Required fields: Date of First Diagnosis, Primary Site (Topography Code),
        Primary Histology (Morphology Code), and Stage (Composite Stage).
        """
        return bool(
            self.date_of_first_diagnosis and
            self.icdo3_primary_site_code and
            self.icdo3_primary_histology_code and
            self.composite_stage
        )

    @property
    def incomplete_registry_url(self):
        """
        Return redirection URL depending on which registry is left unfilled.
        - If Baseline is incomplete, redirect to Cancer Registry edit.
        - If Registration details are incomplete, redirect to full Registration edit.
        """
        from django.urls import reverse
        if not self.is_baseline_complete:
            return reverse('core_from:patient_detail', args=[self.id]) + "?from=patient&edit=true"
        elif not self.is_complete:
            return reverse('registration:edit_registration', args=[self.id]) + "?from=patient&edit=true"
        return None

    @property
    def incomplete_registry_message(self):
        """
        Warning message depending on what is incomplete.
        """
        if not self.is_baseline_complete:
            return "Baseline Registry Incomplete: Date of Diagnosis, Primary Site/Histology, or Stage is missing. Click to complete."
        elif not self.is_complete:
            return "Registration Details Incomplete. Click to complete."
        return ""

    # Prior Surgery Properties
    @property
    def prior_surgery_date(self):
        tx = self.treatments_prior.filter(treatment_modality__code="surgery").first()
        return tx.treatment_date if tx else None

    @property
    def prior_surgery_start(self):
        tx = self.treatments_prior.filter(treatment_modality__code="surgery").first()
        return tx.start_date if tx else None

    @property
    def prior_surgery_end(self):
        tx = self.treatments_prior.filter(treatment_modality__code="surgery").first()
        return tx.end_date if tx else None

    @property
    def prior_surgery_tx_intention(self):
        tx = self.treatments_prior.filter(treatment_modality__code="surgery").first()
        return tx.intention if tx else None

    @property
    def prior_surgery_tx_role(self):
        tx = self.treatments_prior.filter(treatment_modality__code="surgery").first()
        return tx.role if tx else None

    @property
    def prior_surgery_tx_cdt_details(self):
        tx = self.treatments_prior.filter(treatment_modality__code="surgery").first()
        return tx.cdt_details if tx else None

    # Prior Radio Properties
    @property
    def prior_radio_date(self):
        tx = self.treatments_prior.filter(treatment_modality__code="radio").first()
        return tx.treatment_date if tx else None

    @property
    def prior_radio_start(self):
        tx = self.treatments_prior.filter(treatment_modality__code="radio").first()
        return tx.start_date if tx else None

    @property
    def prior_radio_end(self):
        tx = self.treatments_prior.filter(treatment_modality__code="radio").first()
        return tx.end_date if tx else None

    @property
    def prior_radio_tx_intention(self):
        tx = self.treatments_prior.filter(treatment_modality__code="radio").first()
        return tx.intention if tx else None

    @property
    def prior_radio_tx_role(self):
        tx = self.treatments_prior.filter(treatment_modality__code="radio").first()
        return tx.role if tx else None

    # Prior Chemo Properties
    @property
    def prior_chemo_date(self):
        tx = self.treatments_prior.filter(treatment_modality__code="chemo").first()
        return tx.treatment_date if tx else None

    @property
    def prior_chemo_start(self):
        tx = self.treatments_prior.filter(treatment_modality__code="chemo").first()
        return tx.start_date if tx else None

    @property
    def prior_chemo_end(self):
        tx = self.treatments_prior.filter(treatment_modality__code="chemo").first()
        return tx.end_date if tx else None

    @property
    def prior_chemo_tx_intention(self):
        tx = self.treatments_prior.filter(treatment_modality__code="chemo").first()
        return tx.intention if tx else None

    @property
    def prior_chemo_tx_role(self):
        tx = self.treatments_prior.filter(treatment_modality__code="chemo").first()
        return tx.role if tx else None

    # Prior Hormone Properties
    @property
    def prior_hormone_date(self):
        tx = self.treatments_prior.filter(treatment_modality__code="hormone").first()
        return tx.treatment_date if tx else None

    @property
    def prior_hormone_start(self):
        tx = self.treatments_prior.filter(treatment_modality__code="hormone").first()
        return tx.start_date if tx else None

    @property
    def prior_hormone_end(self):
        tx = self.treatments_prior.filter(treatment_modality__code="hormone").first()
        return tx.end_date if tx else None

    @property
    def prior_hormone_tx_intention(self):
        tx = self.treatments_prior.filter(treatment_modality__code="hormone").first()
        return tx.intention if tx else None

    @property
    def prior_hormone_tx_role(self):
        tx = self.treatments_prior.filter(treatment_modality__code="hormone").first()
        return tx.role if tx else None

    # Prior Targeted Properties
    @property
    def prior_targeted_date(self):
        tx = self.treatments_prior.filter(treatment_modality__code="targeted").first()
        return tx.treatment_date if tx else None

    @property
    def prior_targeted_start(self):
        tx = self.treatments_prior.filter(treatment_modality__code="targeted").first()
        return tx.start_date if tx else None

    @property
    def prior_targeted_end(self):
        tx = self.treatments_prior.filter(treatment_modality__code="targeted").first()
        return tx.end_date if tx else None

    @property
    def prior_targeted_tx_intention(self):
        tx = self.treatments_prior.filter(treatment_modality__code="targeted").first()
        return tx.intention if tx else None

    @property
    def prior_targeted_tx_role(self):
        tx = self.treatments_prior.filter(treatment_modality__code="targeted").first()
        return tx.role if tx else None

    # Prior Other Properties
    @property
    def prior_other_name(self):
        tx = self.treatments_prior.filter(treatment_modality__code="other").first()
        return tx.other_treatment_name if tx else None

    @property
    def prior_other_date(self):
        tx = self.treatments_prior.filter(treatment_modality__code="other").first()
        return tx.treatment_date if tx else None

    @property
    def prior_other_start(self):
        tx = self.treatments_prior.filter(treatment_modality__code="other").first()
        return tx.start_date if tx else None

    @property
    def prior_other_end(self):
        tx = self.treatments_prior.filter(treatment_modality__code="other").first()
        return tx.end_date if tx else None

    @property
    def prior_other_tx_intention(self):
        tx = self.treatments_prior.filter(treatment_modality__code="other").first()
        return tx.intention if tx else None

    @property
    def prior_other_tx_role(self):
        tx = self.treatments_prior.filter(treatment_modality__code="other").first()
        return tx.role if tx else None

    # Global Prior Properties
    @property
    def prior_tx_intention(self):
        tx = self.treatments_prior.exclude(intention=None).first()
        return tx.intention if tx else None

    @property
    def prior_tx_role(self):
        tx = self.treatments_prior.exclude(role=None).first()
        return tx.role if tx else None

    @property
    def prior_tx_cdt_details(self):
        tx = self.treatments_prior.filter(treatment_modality__code="surgery").first()
        return tx.cdt_details if tx else None

    # RI Surgery Properties
    @property
    def ri_surgery_date(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="surgery").first()
        return tx.treatment_date if tx else None

    @property
    def ri_surgery_start(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="surgery").first()
        return tx.start_date if tx else None

    @property
    def ri_surgery_end(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="surgery").first()
        return tx.end_date if tx else None

    @property
    def ri_surgery_intention(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="surgery").first()
        return tx.intention if tx else None

    @property
    def ri_surgery_role(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="surgery").first()
        return tx.role if tx else None

    @property
    def ri_surgery_cdt_details(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="surgery").first()
        return tx.cdt_details if tx else None

    # RI Radio Properties
    @property
    def ri_radio_date(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="radio").first()
        return tx.treatment_date if tx else None

    @property
    def ri_radio_start(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="radio").first()
        return tx.start_date if tx else None

    @property
    def ri_radio_end(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="radio").first()
        return tx.end_date if tx else None

    @property
    def ri_radio_intention(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="radio").first()
        return tx.intention if tx else None

    @property
    def ri_radio_role(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="radio").first()
        return tx.role if tx else None

    # RI Chemo Properties
    @property
    def ri_chemo_date(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="chemo").first()
        return tx.treatment_date if tx else None

    @property
    def ri_chemo_start(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="chemo").first()
        return tx.start_date if tx else None

    @property
    def ri_chemo_end(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="chemo").first()
        return tx.end_date if tx else None

    @property
    def ri_chemo_intention(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="chemo").first()
        return tx.intention if tx else None

    @property
    def ri_chemo_role(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="chemo").first()
        return tx.role if tx else None

    # RI Hormone Properties
    @property
    def ri_hormone_date(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="hormone").first()
        return tx.treatment_date if tx else None

    @property
    def ri_hormone_start(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="hormone").first()
        return tx.start_date if tx else None

    @property
    def ri_hormone_end(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="hormone").first()
        return tx.end_date if tx else None

    @property
    def ri_hormone_intention(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="hormone").first()
        return tx.intention if tx else None

    @property
    def ri_hormone_role(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="hormone").first()
        return tx.role if tx else None

    # RI Targeted Properties
    @property
    def ri_targeted_date(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="targeted").first()
        return tx.treatment_date if tx else None

    @property
    def ri_targeted_start(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="targeted").first()
        return tx.start_date if tx else None

    @property
    def ri_targeted_end(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="targeted").first()
        return tx.end_date if tx else None

    @property
    def ri_targeted_intention(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="targeted").first()
        return tx.intention if tx else None

    @property
    def ri_targeted_role(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="targeted").first()
        return tx.role if tx else None

    # RI Other Properties
    @property
    def ri_other_treatment_name(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="other").first()
        return tx.other_treatment_name if tx else None

    @property
    def ri_other_date(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="other").first()
        return tx.treatment_date if tx else None

    @property
    def ri_other_start(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="other").first()
        return tx.start_date if tx else None

    @property
    def ri_other_end(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="other").first()
        return tx.end_date if tx else None

    @property
    def ri_other_intention(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="other").first()
        return tx.intention if tx else None

    @property
    def ri_other_role(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="other").first()
        return tx.role if tx else None

    # Global RI Properties
    @property
    def ri_intention(self):
        tx = self.treatments_at_ri.exclude(intention=None).first()
        return tx.intention if tx else None

    @property
    def ri_role(self):
        tx = self.treatments_at_ri.exclude(role=None).first()
        return tx.role if tx else None

    @property
    def ri_cdt_details(self):
        tx = self.treatments_at_ri.filter(treatment_modality__code="surgery").first()
        return tx.cdt_details if tx else None

    def __str__(self):
        status = self.approval_status.label if self.approval_status else "no status"
        return (
            f"{self.hbcr_no or 'No HBCR'} - {self.full_name or 'Unnamed'} ({status})"
        )

    class Meta:
        db_table = 'dashboard_patientcoreform'
        verbose_name = "Cancer Registry"
        verbose_name_plural = "Cancer Registries"


class PatientIdentification(models.Model):
    patient = models.ForeignKey(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name="identifications"
    )
    id_type = models.ForeignKey(
        UniqueIdentificationType,
        on_delete=models.CASCADE
    )
    id_number = models.CharField(max_length=100)
    
    def __str__(self):
        return f"{self.patient} - {self.id_type}"

    class Meta:
        db_table = 'dashboard_patientidentification'


def patient_report_path(instance, filename):
    if hasattr(instance, 'demographics') and instance.demographics and instance.demographics.core_form:
        patient = instance.demographics.core_form
    elif hasattr(instance, 'patient') and instance.patient:
        patient = instance.patient
    else:
        return f"lab_reports/unknown_patient/{filename}"
    folder = f"{(patient.full_name or f'patient_{patient.id}').replace(' ', '_')}"
    return f"lab_reports/{folder}/{filename}"


class PatientDiagnosisMethod(models.Model):
    patient = models.ForeignKey(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name="diagnosis_methods"
    )
    diagnosis_method = models.ForeignKey(
        MethodOfDiagnosis,
        on_delete=models.CASCADE
    )

    def __str__(self):
        return f"{self.patient} - {self.diagnosis_method}"

    class Meta:
        db_table = 'dashboard_patientdiagnosismethod'


class PatientMicroscopicMethod(models.Model):
    patient = models.ForeignKey(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name="microscopic_methods"
    )
    microscopic_method = models.ForeignKey(
        MicroscopicMethod,
        on_delete=models.CASCADE
    )
    date = models.DateField(null=True)
    details = models.TextField(blank=True)
    report_file = models.FileField(
        upload_to=patient_report_path,
        blank=True,
        null=True
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Active (visible in forms)"
    )

    def __str__(self):
        return f"{self.patient} - {self.microscopic_method}"

    class Meta:
        db_table = 'dashboard_patientmicroscopicmethod'


class PatientXRayMethod(models.Model):
    patient = models.ForeignKey(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name="xray_methods"
    )
    date = models.DateField(null=True)
    xray_method = models.ForeignKey(
        XRayMethod,
        on_delete=models.CASCADE
    )
    details = models.TextField(blank=True)
    scan_file = models.FileField(
        upload_to=patient_report_path,
        blank=True,
        null=True
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Active (visible in forms)"
    )

    def __str__(self):
        return f"{self.patient} - {self.xray_method}"

    class Meta:
        db_table = 'dashboard_patientxraymethod'


class PatientDiagnosticOtherMethod(models.Model):
    patient = models.ForeignKey(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name="other_diagnostic_methods"
    )
    other_method = models.ForeignKey(
        DiagnosticOtherMethod,
        on_delete=models.CASCADE
    )
    date = models.DateField(null=True)
    details = models.TextField(blank=True)
    document = models.FileField(
        upload_to=patient_report_path,
        blank=True,
        null=True
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Active (visible in forms)"
    )

    def __str__(self):
        return f"{self.patient} - {self.other_method}"

    class Meta:
        db_table = 'dashboard_patientdiagnosticothermethod'


class TreatmentGivenPriorRI(models.Model):
    patient = models.ForeignKey(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name="treatments_prior"
    )
    treatment_modality = models.ForeignKey(
        'master.TreatmentModality',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="prior_treatments"
    )
    intention = models.ForeignKey(
        TreatmentIntention,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="prior_treatments_intention"
    )
    role = models.ForeignKey(
        TreatmentRole,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="prior_treatments_role"
    )
    cdt_details = models.ForeignKey(
        CDTDetails,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="prior_treatments_cdt"
    )
    treatment_date = models.DateField(blank=True, null=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    other_treatment_name = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        db_table = "treatment_given_prior_ri"
        verbose_name = "Treatment Given Prior to RI"
        verbose_name_plural = "Treatments Given Prior to RI"

    def __str__(self):
        return f"{self.patient} - {self.treatment_modality}"


class TreatmentGivenAtRI(models.Model):
    patient = models.ForeignKey(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name="treatments_at_ri"
    )
    treatment_modality = models.ForeignKey(
        'master.TreatmentModality',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ri_treatments"
    )
    intention = models.ForeignKey(
        TreatmentIntention,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ri_treatments_intention"
    )
    role = models.ForeignKey(
        TreatmentRole,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ri_treatments_role"
    )
    cdt_details = models.ForeignKey(
        CDTDetails,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ri_treatments_cdt"
    )
    treatment_date = models.DateField(blank=True, null=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    other_treatment_name = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        db_table = "treatment_given_at_ri"
        verbose_name = "Treatment Given At RI"
        verbose_name_plural = "Treatments Given At RI"

    def __str__(self):
        return f"{self.patient} - {self.treatment_modality}"
