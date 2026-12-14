import traceback
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from ICMR_HIS_NEW.decorators import hide_ids_in_url
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.utils import timezone
from datetime import date, datetime, timedelta
from django.db.models import Count, Value, CharField  # For tagging form types
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

# Models from core_from
from core_from.models import (
    PatientCoreForm,
    PatientIdentification,
    PatientDiagnosisMethod,
    PatientMicroscopicMethod,
    PatientXRayMethod,
    PatientDiagnosticOtherMethod,
    TreatmentGivenPriorRI,
    TreatmentGivenAtRI,
)

# Models from registration
from registration.models import PatientHabit, PatientCoMorbidity

# Models from dashboard
from dashboard.models import DepartmentSummary

# Models from registration
from registration.models import DemographicRegistrationForm, ClinicalRegistrationForm

# Models from accounts
from accounts.models import CustomUser

# Utilities
from dashboard.utils.hbcr import generate_hbcr_no

# Master models
from master.models import (
    Habits, HabitOptions, CoMorbidities, CoMorbiditieOptions,
    CaseRegistrationThrough, ReferralType, Gender, UniqueIdentificationType,
    ResidenceType, RelativeType, State, MaritalStatus, EducationLevel,
    CancerType, RelativeDegree, MethodOfDiagnosis, MicroscopicMethod,
    XRayMethod, DiagnosticOtherMethod, Laterality, LateralityPairedSite,
    SequenceType, ClinicalExtentOfDisease, StagingSystem, TreatmentAllopathicType,
    TargetedTherapyType, TreatmentIntention, TreatmentRole, CDTDetails,
    ECOGStatus, MethodOfFollowup, VitalStatus, DiseaseStatus, Treatment,
    TreatmentType, PlaceOfDeath, SourceOfInformation, CauseOfDeathInfo,
    ApprovalStatus, ScheduleUrgency, ICDOTopography, ICDOMorphology,
    RHBsAg, RAntiHCV, RHIV, RClinicalStage, RIMDCRiskScore, RDifferentiationGrade,
    RPrimaryImagingModality, RSurgeryPerformed, RRadiationTechnique,
    RLineofTherapy, RICIAgent, RFollowUpFrequency, RInformedConsentObtained,
    RPalliativeCareReferral, RTreatmentMain, RTreatmentSub, RClinicalTrail,
    RLymphovascularInvasion, RPerineuralInvasion, RSurgicalMargins, RMSIStatus,
    RHER2Status, REGFRMutation, RALKFusion, RROS1Fusion, RKRASMutation,
    RBRAFMutation, RSurgicalIntent, RLymphNodeDissection, RRadiationGiven,
    RICIFrequency
)

from FollowUp.models import (
    PatientFollowUpDocument as FollowUpDocModel, FollowupVisitForm
)


User = get_user_model()


# ─── MASTER TABLE FK HELPERS ──────────────────────────────────────────────────
def get_lookup(LookupModel, code):
    if not code or not code.strip():
        return None
    try:
        return LookupModel.objects.get(code=code.strip())
    except LookupModel.DoesNotExist:
        return None


def _sync_core_to_registration(core_form):
    """
    When the core form (user_home) is saved, push common fields
    back into the linked registration forms (DemographicRegistrationForm and
    ClinicalRegistrationForm) if they exist.
    This keeps the registration database in sync with any edits
    made via the core form.
    """
    from registration.models import (
        DemographicRegistrationForm,
        ClinicalRegistrationForm,
        LabsRegistrationForm,
        TreatmentRegistrationForm,
        FollowUpRegistrationForm
    )

    # 1. Sync DemographicRegistrationForm
    demo, _ = DemographicRegistrationForm.objects.get_or_create(core_form=core_form)
    demo.institute        = core_form.ri_name
    demo.hospital_reg_no  = core_form.hospital_reg
    demo.mdt_case_no      = core_form.mtdc_registration_number
    demo.first_name       = core_form.first_name
    demo.middle_name      = core_form.middle_name
    demo.last_name        = core_form.last_name
    demo.patient_fullname = core_form.full_name
    demo.age              = core_form.age
    demo.dob              = core_form.dob
    demo.sex              = core_form.Gender
    demo.height_cm        = core_form.height_cm
    demo.weight_kg        = core_form.weight_kg
    demo.phone_1          = core_form.mobile_no_1
    demo.phone_2          = core_form.mobile_no_2
    demo.marital_status   = core_form.marital_status
    demo.marital_status_others = core_form.marital_status_others
    demo.save()

    # 2. Sync ClinicalRegistrationForm
    clinical, _ = ClinicalRegistrationForm.objects.get_or_create(core_form=core_form)
    clinical.primary_organ      = core_form.primary_site_description
    clinical.pathological_stage  = core_form.pathology_slide_no
    clinical.t_category          = core_form.tnm_t
    clinical.n_category          = core_form.tnm_n
    clinical.m_category          = core_form.tnm_m
    clinical.tnm                 = core_form.tnm
    clinical.laterality          = core_form.laterality
    clinical.if_laterality_is_paired_site = core_form.if_laterality_is_paired_site
    clinical.ecog_ps             = core_form.ecog_status
    clinical.save()

    # 3. Ensure other registration forms exist
    LabsRegistrationForm.objects.get_or_create(core_form=core_form)
    TreatmentRegistrationForm.objects.get_or_create(core_form=core_form)
    FollowUpRegistrationForm.objects.get_or_create(core_form=core_form)


def get_latest_by_method(queryset, code_field, date_field='date'):
    latest = {}
    for entry in queryset:
        method_obj = getattr(entry, code_field, None)
        if method_obj:
            code = str(method_obj.code)
            if code not in latest:
                latest[code] = entry
            else:
                if entry.id > latest[code].id:
                    latest[code] = entry
    return latest


# ─── CORE VIEW FUNCTIONS ──────────────────────────────────────────────────────

@login_required
def user_home_view(request):
    """Legacy redirect — routes each role to their correct home."""
    if request.user.is_superuser or request.user.role_code == "admin":
        return redirect("dashboard:admin_home")
    elif request.user.role_code == "doctor":
        return redirect("dashboard:doctor_dashboard")
    elif request.user.role_code == "resident":
        return redirect("dashboard:resident_home")
    elif request.user.role_code == "receptionist":
        return redirect("dashboard:receptionist_dashboard")
    else:
        # Fallback for unknown roles
        return redirect("accounts:login")


@login_required
def core_form_view(request):
    """
    Handles the complete Patient Core Form submission.
    Maps split names, multi-select checkboxes, file uploads, and the treatment grid.
    """
    is_doctor = request.user.role_code == "doctor"
    is_receptionist = request.user.role_code == "receptionist"
    is_resident = request.user.role_code == "resident"
    
    if not (is_doctor or is_receptionist or is_resident):
        if request.user.role_code == "admin" or request.user.is_superuser:
            messages.error(request, "Access denied: Admins do not have access to patient forms.")
            return redirect("dashboard:admin_home")
        messages.error(request, "Access denied.")
        return redirect("accounts:login")

    core_form = PatientCoreForm(submitted_by=request.user)

    if request.method == "POST":
        # ── Helpers ──────────────────────────────────────────────────────────
        def clean_value(value):
            return value if value and value.strip() else None

        def clean_date(date_str):
            if not date_str: return None
            try:
                return datetime.strptime(date_str, "%d/%m/%Y").date()
            except ValueError:
                try: return datetime.strptime(date_str, "%Y-%m-%d").date()
                except ValueError: return None

        def clean_int(int_str):
            try: return int(int_str) if int_str and int_str.strip() else None
            except (ValueError, TypeError): return None

        def lk(Model, field_name):
            """Shorthand: Resolve code from POST to Master Model Instance"""
            code = request.POST.get(field_name)
            if not code: return None
            try: return Model.objects.get(code=code)
            except Model.DoesNotExist: return None

        def lk_icdo(Model, field_name):
            """Lookup for ICDO models that use icdo_code field"""
            code = request.POST.get(field_name)
            if not code: return None
            try: return Model.objects.get(icdo_code=code)
            except Model.DoesNotExist: return None

        # ══════════════════════════════════════════════════════════════════════
        # SECTION I: IDENTIFYING INFORMATION & REFERRAL
        # ══════════════════════════════════════════════════════════════════════
        core_form.ri_name = clean_value(request.POST.get("ri_name"))
        core_form.centre_code = clean_value(request.POST.get("centre_code"))
        core_form.hbcr_no = clean_value(request.POST.get("hbcr_no"))
        core_form.department_name = clean_value(request.POST.get("department_name"))
        core_form.unit_number = clean_value(request.POST.get("unit_number"))
        core_form.hospital_reg = clean_value(request.POST.get("hospital_reg"))
        core_form.date_reg = clean_date(request.POST.get("date_reg"))

        core_form.case_reg_through = lk(CaseRegistrationThrough, "case_reg_through")
        core_form.case_reg_through_others = clean_value(request.POST.get("case_reg_through_others"))

        core_form.type_of_referral = lk(ReferralType, "type_of_referral")
        core_form.name_of_the_facility = clean_value(request.POST.get("referral_facility_name"))
        core_form.facility_city = clean_value(request.POST.get("referral_city"))
        core_form.facility_district = clean_value(request.POST.get("referral_district"))
        core_form.facility_pin_code = clean_value(request.POST.get("referral_pincode"))
        
        core_form.date_of_first_diagnosis = clean_date(request.POST.get("date_of_first_diagnosis"))

        # ══════════════════════════════════════════════════════════════════════
        # SECTION II: PATIENT DEMOGRAPHICS
        # ══════════════════════════════════════════════════════════════════════
        fname = clean_value(request.POST.get("fname")) or ""
        mname = clean_value(request.POST.get("mname")) or ""
        lname = clean_value(request.POST.get("lname")) or ""

        # Store individual parts
        core_form.first_name = fname
        core_form.middle_name = mname
        core_form.last_name = lname

        # Combine them for the full_name field
        name_combined = f"{fname} {mname} {lname}".strip().replace('  ', ' ')
        core_form.full_name = name_combined

        core_form.age = clean_int(request.POST.get("age"))
        core_form.dob = clean_date(request.POST.get("dob"))
        core_form.Gender = lk(Gender, "sex") or lk(Gender, "Gender")

        core_form.name_of_relative_type = lk(RelativeType, "name_of_relative_type") # e.g., Father/Mother
        core_form.name_of_relative = clean_value(request.POST.get("name_of_relative")) # The actual name

        core_form.residence_type = lk(ResidenceType, "residence_type")
        core_form.house_no = clean_value(request.POST.get("house_no"))
        core_form.road_street_name = clean_value(request.POST.get("road_street_name"))
        core_form.area_locality_panchayat = clean_value(request.POST.get("area_locality_panchayat"))
        core_form.ward_corporation = clean_value(request.POST.get("ward_corporation"))
        core_form.village_city_town = clean_value(request.POST.get("village_city_town"))
        core_form.sub_unit_district = clean_value(request.POST.get("sub_unit_district"))
        core_form.district = clean_value(request.POST.get("district"))
        core_form.pin_code = clean_value(request.POST.get("pin_code"))

        core_form.state_ut = lk(State, "state_ut")

        core_form.mobile_no_1 = clean_value(request.POST.get("mobile_no_1"))
        core_form.mobile_no_2 = clean_value(request.POST.get("mobile_no_2"))
        core_form.email = clean_value(request.POST.get("email"))
        core_form.duration_of_stay_years = clean_int(request.POST.get("duration_of_stay_years"))

        core_form.permanent_village_town_city = clean_value(request.POST.get("permanent_village_town_city"))
        core_form.permanent_district = clean_value(request.POST.get("permanent_district"))
        core_form.permanent_pin_code = clean_value(request.POST.get("permanent_pin_code"))
        core_form.permanent_state_ut = lk(State, "permanent_state_ut")
        
        core_form.other_village_town_city = clean_value(request.POST.get("other_village_town_city"))
        core_form.other_district = clean_value(request.POST.get("other_district"))
        core_form.other_pin_code = clean_value(request.POST.get("other_pin_code"))
        core_form.other_state_ut = lk(State, "other_state_ut")

        core_form.marital_status = lk(MaritalStatus, "marital_status")
        core_form.marital_status_others = clean_value(request.POST.get("marital_status_others"))
        core_form.education = lk(EducationLevel, "education")
        core_form.education_others = clean_value(request.POST.get("education_others"))

        # ══════════════════════════════════════════════════════════════════════
        # SECTION III: HABITS, DIAGNOSIS & FILES
        # ══════════════════════════════════════════════════════════════════════
        core_form.height_cm = clean_value(request.POST.get("height_cm"))
        core_form.weight_kg = clean_value(request.POST.get("weight_kg"))

        core_form.has_familial_cancer = lk(CoMorbiditieOptions, "has_familial_cancer")
        core_form.cancer_type = lk(CancerType, "cancer_type")
        core_form.relative_degree = lk(RelativeDegree, "relative_degree")
        core_form.relative_degree_other = clean_value(request.POST.get("relative_degree_others"))
        core_form.primary_tumor_site = clean_value(request.POST.get("primary_tumor_site"))
        core_form.age_at_diagnosis = clean_int(request.POST.get("age_at_diagnosis"))
        core_form.date_of_diagnosis = clean_date(request.POST.get("date_of_diagnosis"))
        core_form.microscopic_confirmation_later = lk(CoMorbiditieOptions, "microscopic_confirmation_later")

        core_form.longest_duration_of_symptoms = clean_int(request.POST.get("longest_duration_of_symptoms"))
        core_form.anatomical_site_of_specimen = clean_value(request.POST.get("anatomical_site_of_specimen"))
        core_form.primary_site_description = clean_value(request.POST.get("primary_site_description"))
        core_form.morphology_description = clean_value(request.POST.get("morphology_description"))
        core_form.icdo3_primary_site_code = lk_icdo(ICDOTopography, "icdo3_primary_site")
        core_form.topography_description = clean_value(request.POST.get("topography_description"))
        core_form.icdo3_primary_histology_code = lk_icdo(ICDOMorphology, "icdo3_primary_histology")
        core_form.primary_histology_morphology_description = clean_value(request.POST.get("primary_histology_morphology_description"))
        core_form.icdo3_secondary_site_topography_code = lk_icdo(ICDOTopography, "icdo3_secondary_site")
        core_form.secondary_site_description = clean_value(request.POST.get("secondary_site_description"))
        core_form.icdo3_metastasis_morphology_code = lk_icdo(ICDOMorphology, "icdo3_metastasis_morphology")
        core_form.morphology_of_metastasis_description = clean_value(request.POST.get("morphology_of_metastasis_description"))
        core_form.pathology_slide_no = clean_value(request.POST.get("pathology_slide_no"))
        core_form.date_of_reporting = clean_date(request.POST.get("date_of_reporting"))
        core_form.primary_site_description = clean_value(request.POST.get("primary_site_description"))
        core_form.morphology_description = clean_value(request.POST.get("morphology_description"))
                
        # ── ICD-O-3 AUTO-FILL ──
        icd10_code = None
        primary_topo = lk_icdo(ICDOTopography, "icdo3_primary_site")
        core_form.icdo3_primary_site_code = primary_topo
        if primary_topo:
            core_form.topography_description = primary_topo.description
            if primary_topo.icd10_code:
                icd10_code = primary_topo.icd10_code
        else:
            core_form.topography_description = None
        
        primary_morph = lk_icdo(ICDOMorphology, "icdo3_primary_histology")
        core_form.icdo3_primary_histology_code = primary_morph
        if primary_morph:
            core_form.primary_histology_morphology_description = primary_morph.description
            if primary_morph.icd10_code and not icd10_code:
                icd10_code = primary_morph.icd10_code
        else:
            core_form.primary_histology_morphology_description = None
        
        secondary_topo = lk_icdo(ICDOTopography, "icdo3_secondary_site")
        core_form.icdo3_secondary_site_topography_code = secondary_topo
        if secondary_topo:
            core_form.secondary_site_description = secondary_topo.description
            if secondary_topo.icd10_code and not icd10_code:
                icd10_code = secondary_topo.icd10_code
        else:
            core_form.secondary_site_description = None
        
        metastasis_morph = lk_icdo(ICDOMorphology, "icdo3_metastasis_morphology")
        core_form.icdo3_metastasis_morphology_code = metastasis_morph
        if metastasis_morph:
            core_form.morphology_of_metastasis_description = metastasis_morph.description
            if metastasis_morph.icd10_code and not icd10_code:
                icd10_code = metastasis_morph.icd10_code
        else:
            core_form.morphology_of_metastasis_description = None
        
        core_form.icd10_tumor_site_code = icd10_code
        core_form.laterality = lk(Laterality, "laterality")
        core_form.if_laterality_is_paired_site = lk(LateralityPairedSite, "if_laterality_is_paired_site")
        core_form.sequence = lk(SequenceType, "sequence")

        # ══════════════════════════════════════════════════════════════════════
        # SECTION IV: CLINICAL STAGE & RI TREATMENT GRID
        # ══════════════════════════════════════════════════════════════════════
        core_form.ceod_before_cancer_treatment = lk(ClinicalExtentOfDisease, "clinical_extent_of_disease_before_cancer_directed_treatment")
        core_form.ceod_before_cancer_treatment_others = clean_value(request.POST.get("clinical_extent_of_disease_before_cancer_directed_treatment_others"))
        core_form.staging_system = lk(StagingSystem, "staging_system")
        core_form.staging_system_others = clean_value(request.POST.get("staging_system_others"))
        
        core_form.tnm_t = clean_value(request.POST.get("tnm_t")) or ""
        core_form.tnm_n = clean_value(request.POST.get("tnm_n")) or ""
        core_form.tnm_m = clean_value(request.POST.get("tnm_m")) or ""
        core_form.tnm = f"{core_form.tnm_t},{core_form.tnm_n},{core_form.tnm_m}"
        core_form.composite_stage = clean_value(request.POST.get("composite_stage"))
        
        core_form.treatment_given_prior_to_registration_at_ri = lk(CoMorbiditieOptions, "treatment_given_prior_to_registration_at_ri")
        core_form.prior_treatment_type = lk(TreatmentAllopathicType, "prior_treatment_type")
        core_form.prior_types_of_targeted_therapy = lk(TargetedTherapyType, "prior_types_of_targeted_therapy")
        core_form.prior_types_of_targeted_therapy_others = clean_value(request.POST.get("prior_target_therapy_others"))
        
        core_form.ri_treatment_type = lk(TreatmentAllopathicType, "ri_treatment_type")
        core_form.ri_types_of_targeted_therapy = lk(TargetedTherapyType, "ri_types_of_targeted_therapy")
        core_form.ri_types_of_targeted_therapy_others = clean_value(request.POST.get("ri_target_therapy_others"))

        # ══════════════════════════════════════════════════════════════════════
        # SECTION V & VI: ECOG & ADMIN
        # ══════════════════════════════════════════════════════════════════════
        ecog_val = request.POST.get("ecog_known")
        if ecog_val == "known":
            core_form.ecog_status_known = True
            core_form.ecog_status = lk(ECOGStatus, "ecog_status")
        else:
            core_form.ecog_status_known = False

        core_form.date_of_death = clean_date(request.POST.get("date_of_death"))
        core_form.name_of_person_completing_form = clean_value(request.POST.get("name_of_person_completing_form"))
        core_form.date_of_completion_of_this_form = clean_date(request.POST.get("date_of_completion_of_this_form"))
        core_form.signature = clean_value(request.POST.get("name_of_person_completing_form"))

        core_form.mtdc_registration_number = clean_value(request.POST.get("mtdc_registration_number"))
        core_form.mtdc_patient_id = clean_value(request.POST.get("mtdc_patient_id"))
        core_form.remarks = clean_value(request.POST.get("remarks"))

        if request.user.role.code in ["doctor", "resident"]:
            core_form.is_complete = True
            core_form.appointed_doctor = None
        else:
            core_form.is_complete = False
            if request.user.role.code == "receptionist":
                assigned_doctor_id = request.POST.get("appointed_doctor") or request.POST.get("assigned_doctor")
                if assigned_doctor_id:
                    try:
                        core_form.appointed_doctor = User.objects.get(id=assigned_doctor_id)
                    except (User.DoesNotExist, ValueError):
                        core_form.appointed_doctor = None
            else:
                core_form.appointed_doctor = None
        core_form.approval_status = ApprovalStatus.objects.get(code="pending")
        
        try:
            core_form.created_by = request.user 
            core_form.updated_by = request.user
            core_form.save()
            _sync_core_to_registration(core_form)
            save_patient_habits_and_comorbidities(core_form, request)
            save_patient_treatments(core_form, request)
            
            selected_ids = request.POST.getlist("id_type")
            for uid in selected_ids:
                if uid == "others":
                    other_name = request.POST.get("other_id_name")
                    other_number = request.POST.get("other_id_no")

                    if other_name and other_number:
                        id_type = UniqueIdentificationType.objects.get(code="others")
                        PatientIdentification.objects.create(
                            patient=core_form,
                            id_type=id_type,
                            id_number=f"{other_name}: {other_number}"
                        )
                else:
                    number = request.POST.get(f"{uid}_no")
                    if number:
                        id_type = UniqueIdentificationType.objects.get(code=uid)
                        PatientIdentification.objects.create(
                            patient=core_form,
                            id_type=id_type,
                            id_number=number
                        )
            
            # ------------------------------
            # MAIN DIAGNOSIS METHODS
            # ------------------------------
            selected_methods = list(request.POST.getlist("method_of_diagnosis"))
            if request.POST.getlist("microscopic_method_type") and "microscopic" not in selected_methods:
                selected_methods.append("microscopic")
            if request.POST.getlist("xray_method_type") and "x_ray_imaging" not in selected_methods:
                selected_methods.append("x_ray_imaging")
            if request.POST.getlist("diag_others_method_type") and "others" not in selected_methods:
                selected_methods.append("others")
            for code in selected_methods:
                method = MethodOfDiagnosis.objects.get(code=code)
                PatientDiagnosisMethod.objects.create(
                    patient=core_form,
                    diagnosis_method=method
                )

            # ------------------------------
            # MICROSCOPIC METHODS
            # ------------------------------
            selected_micro = request.POST.getlist("microscopic_method_type")
            for code in selected_micro:
                try:
                    method = MicroscopicMethod.objects.get(code=code)
                except MicroscopicMethod.DoesNotExist:
                    continue

                date_str = request.POST.get(f"micro_date_{code}")
                specify = request.POST.get(f"micro_specify_{code}")
                file = request.FILES.get(f"micro_file_{code}")

                date_obj = None
                if date_str:
                    try:
                        date_obj = datetime.strptime(date_str, "%d/%m/%Y").date()
                    except ValueError:
                        date_obj = None

                PatientMicroscopicMethod.objects.create(
                    patient=core_form,
                    microscopic_method=method,
                    date=date_obj,
                    details=specify,
                    report_file=file
                )

            # ------------------------------
            # X-RAY METHODS
            # ------------------------------
            selected_xray = request.POST.getlist("xray_method_type")
            for code in selected_xray:
                try:
                    method = XRayMethod.objects.get(code=code)
                except XRayMethod.DoesNotExist:
                    continue

                date_str = request.POST.get(f"xray_date_{code}")
                specify = request.POST.get(f"xray_specify_{code}")
                file = request.FILES.get(f"xray_file_{code}")

                date_obj = None
                if date_str:
                    try:
                        date_obj = datetime.strptime(date_str, "%d/%m/%Y").date()
                    except ValueError:
                        date_obj = None

                PatientXRayMethod.objects.create(
                    patient=core_form,
                    xray_method=method,
                    date=date_obj,
                    details=specify,
                    scan_file=file
                )

            # ------------------------------
            # OTHER DIAGNOSTIC METHODS
            # ------------------------------
            selected_other = request.POST.getlist("diag_others_method_type")
            for code in selected_other:
                try:
                    method = DiagnosticOtherMethod.objects.get(code=code)
                except DiagnosticOtherMethod.DoesNotExist:
                    continue

                date_str = request.POST.get(f"others_date_{code}")
                specify = request.POST.get(f"others_specify_{code}")
                file = request.FILES.get(f"others_file_{code}")

                date_obj = None
                if date_str:
                    try:
                        date_obj = datetime.strptime(date_str, "%d/%m/%Y").date()
                    except ValueError:
                        date_obj = None

                PatientDiagnosticOtherMethod.objects.create(
                    patient=core_form,
                    other_method=method,
                    date=date_obj,
                    details=specify,
                    document=file
                )
            messages.success(request, "Form submitted successfully!")
            if request.user.role_code == "doctor":
                return redirect("dashboard:doctor_dashboard")
            if request.user.role_code == "receptionist":
                return redirect("dashboard:receptionist_dashboard")
            if request.user.role_code == "resident":
                return redirect("dashboard:resident_home")  
        except Exception as e:
            messages.error(request, f"Error saving form: {str(e)}")
            if request.user.role_code == "receptionist":
                return redirect("dashboard:receptionist_dashboard")
            if request.user.role_code == "doctor":
                return redirect("dashboard:doctor_dashboard")
            if request.user.role_code == "resident":
                return redirect("dashboard:resident_home")

    doctors_and_residents = User.objects.filter(
        Q(role__code="doctor") | Q(role__code="resident")
    ).order_by("username")

    context = {
        "doctors_and_residents": doctors_and_residents,
        "hbcr_no": generate_hbcr_no(),
        "core_form": core_form,
        "case_reg_options": CaseRegistrationThrough.objects.all().order_by("id"),
        "referral_options": ReferralType.objects.all().order_by("id"),
        "gender_options": Gender.objects.all().order_by("id"),
        "uid_options": UniqueIdentificationType.objects.all().order_by("id"),
        "residence_options": ResidenceType.objects.all().order_by("id"),
        "states": State.objects.all(),
        "relative_types": RelativeType.objects.all().order_by("id"),
        "marital_options": MaritalStatus.objects.all().order_by("id"),
        "education_options": EducationLevel.objects.all().order_by("id"),
        "habit_options": HabitOptions.objects.all().order_by("id"),
        "comorbidity_options": CoMorbiditieOptions.objects.all().order_by("id"),
        "cancer_type_options": CancerType.objects.all().order_by("id"),
        "relative_degree_options": RelativeDegree.objects.all().order_by("id"),
        "diagnosis_options": MethodOfDiagnosis.objects.all().order_by("id"),
        "microscopic_method_options": MicroscopicMethod.objects.all().order_by("id"),
        "xray_method_options": XRayMethod.objects.all().order_by("id"),
        "diag_others_method_options": DiagnosticOtherMethod.objects.all().order_by("id"),
        "laterality_options": Laterality.objects.all().order_by("id"),
        "laterality_paired_options": LateralityPairedSite.objects.all().order_by("id"),
        "sequence_options": SequenceType.objects.all().order_by("id"),
        "ceod_options": ClinicalExtentOfDisease.objects.all().order_by("id"),
        "staging_options": StagingSystem.objects.all().order_by("id"),
        "treatment_type_options": TreatmentAllopathicType.objects.all().order_by("id"),
        "targeted_therapy_options": TargetedTherapyType.objects.all().order_by("id"),
        "ecog_options": ECOGStatus.objects.all().order_by("id"),
        "intention_options": TreatmentIntention.objects.all().order_by("id"),
        "role_options": TreatmentRole.objects.all().order_by("id"),
        "cdt_options": CDTDetails.objects.all().order_by("id"),
        "icdo_topography_options": ICDOTopography.objects.all().order_by("icdo_code"),
        "icdo_morphology_options": ICDOMorphology.objects.all().order_by("icdo_code"),
    }
    
    return render(request, "core_from/user_home.html", context)


@login_required
@hide_ids_in_url({'patient_id': 'patient_id'}, model_classes={'patient_id': PatientCoreForm})
def patient_detail_view(request, patient_id, mode='view'):
    """
    Unified View/Edit for PatientCoreForm.
    `mode` comes from the URL path ('view' or 'edit') and controls whether
    the form is rendered read-only or editable. On POST, fields are updated
    regardless of mode (the form is only submittable when not read-only).
    """
    is_doctor       = request.user.role_code == "doctor"
    is_receptionist = request.user.role_code == "receptionist"
    is_resident     = request.user.role_code == "resident"

    if not (is_doctor or is_receptionist or is_resident):
        if request.user.role_code == "admin" or request.user.is_superuser:
            messages.error(request, "Access denied: Admins do not have access to patient forms.")
            return redirect("dashboard:admin_home")
        messages.error(request, "Access denied.")
        return redirect("core_from:user_home")

    referrer = request.GET.get('from', 'doctor')
    core_form = get_object_or_404(PatientCoreForm, id=patient_id)

    # Track recently visited patients in the session
    recent = request.session.get('recent_patients', [])
    recent = [p for p in recent if p.get('id') != core_form.id]
    recent.insert(0, {
        'id': core_form.id,
        'name': core_form.full_name or "Unnamed Patient",
        'hbcr_no': core_form.hbcr_no or "N/A"
    })
    request.session['recent_patients'] = recent[:5]


    other_data = {
        "other_id_name": "",
        "other_id_no": ""
    }

    obj = PatientIdentification.objects.filter(
        patient=core_form,
        id_type__code="others"
    ).first()

    if obj and obj.id_number:
        if ":" in obj.id_number:
            name, number = obj.id_number.split(":", 1)
            other_data["other_id_name"] = name.strip()
            other_data["other_id_no"] = number.strip()

    if request.method == "POST":
        def clean_value(value):
            return value if value and value.strip() else None

        def clean_date(date_str):
            if not date_str:
                return None
            for fmt in ["%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"]:
                try:
                    return datetime.strptime(date_str, fmt).date()
                except ValueError:
                    continue
            return None

        def clean_int(int_str):
            try:
                return int(int_str) if int_str and int_str.strip() else None
            except (ValueError, TypeError):
                return None

        def lk(Model, field_name):
            return get_lookup(Model, request.POST.get(field_name))

        def lk_icdo(Model, field_name):
            code = request.POST.get(field_name)
            if not code: return None
            try: return Model.objects.get(icdo_code=code)
            except Model.DoesNotExist: return None

        # Section I
        core_form.ri_name = clean_value(request.POST.get("ri_name"))
        core_form.centre_code = clean_value(request.POST.get("centre_code"))
        core_form.hbcr_no = clean_value(request.POST.get("hbcr_no"))
        core_form.department_name = clean_value(request.POST.get("department_name"))
        core_form.unit_number = clean_value(request.POST.get("unit_number"))
        core_form.hospital_reg = clean_value(request.POST.get("hospital_reg"))
        core_form.date_reg = clean_date(request.POST.get("date_reg"))

        core_form.case_reg_through = lk(CaseRegistrationThrough, "case_reg_through")
        if request.POST.get("case_reg_through") == "other":
            core_form.case_reg_through_others = clean_value(request.POST.get("case_reg_through_others"))
        else:
            core_form.case_reg_through_others = None

        core_form.type_of_referral = lk(ReferralType, "type_of_referral")
        if request.POST.get("type_of_referral") == "other_hospital_health_facility" or request.POST.get("type_of_referral") == "screen_detected":
            core_form.name_of_the_facility = clean_value(request.POST.get("referral_facility_name"))
            core_form.facility_city = clean_value(request.POST.get("referral_city"))
            core_form.facility_district = clean_value(request.POST.get("referral_district"))
            core_form.facility_pin_code = clean_value(request.POST.get("referral_pincode"))
        else:
            core_form.name_of_the_facility = None
            core_form.facility_city = None
            core_form.facility_district = None
            core_form.facility_pin_code = None

        core_form.date_of_first_diagnosis = clean_date(request.POST.get("date_of_first_diagnosis"))

        # Section II
        fname = clean_value(request.POST.get("first_name")) or ""
        mname = clean_value(request.POST.get("middle_name")) or ""
        lname = clean_value(request.POST.get("last_name")) or ""

        core_form.first_name = fname
        core_form.middle_name = mname
        core_form.last_name = lname

        name_combined = f"{fname} {mname} {lname}".strip().replace('  ', ' ')
        core_form.full_name = name_combined

        core_form.age = clean_int(request.POST.get("age"))
        core_form.dob = clean_date(request.POST.get("dob"))
        core_form.Gender = lk(Gender, "sex") or lk(Gender, "Gender")

        core_form.name_of_relative_type = lk(RelativeType, "name_of_relative_type")
        core_form.name_of_relative = clean_value(request.POST.get("name_of_relative"))

        core_form.residence_type = lk(ResidenceType, "residence_type")
        core_form.house_no = clean_value(request.POST.get("house_no"))
        core_form.road_street_name = clean_value(request.POST.get("road_street_name"))
        core_form.area_locality_panchayat = clean_value(request.POST.get("area_locality_panchayat"))
        core_form.ward_corporation = clean_value(request.POST.get("ward_corporation"))
        core_form.village_city_town = clean_value(request.POST.get("village_city_town"))
        core_form.sub_unit_district = clean_value(request.POST.get("sub_unit_district"))
        core_form.district = clean_value(request.POST.get("district"))
        core_form.pin_code = clean_value(request.POST.get("pin_code"))

        core_form.state_ut = lk(State, "state_ut")

        core_form.mobile_no_1 = clean_value(request.POST.get("mobile_no_1"))
        core_form.mobile_no_2 = clean_value(request.POST.get("mobile_no_2"))
        core_form.email = clean_value(request.POST.get("email"))
        core_form.duration_of_stay_years = clean_int(request.POST.get("duration_of_stay_years"))

        core_form.permanent_village_town_city = clean_value(request.POST.get("permanent_village_town_city"))
        core_form.permanent_district = clean_value(request.POST.get("permanent_district"))
        core_form.permanent_pin_code = clean_value(request.POST.get("permanent_pin_code"))
        core_form.permanent_state_ut = lk(State, "permanent_state_ut")

        core_form.other_village_town_city = clean_value(request.POST.get("other_village_town_city"))
        core_form.other_district = clean_value(request.POST.get("other_district"))
        core_form.other_pin_code = clean_value(request.POST.get("other_pin_code"))
        core_form.other_state_ut = lk(State, "other_state_ut")

        core_form.marital_status = lk(MaritalStatus, "marital_status")
        if request.POST.get("marital_status") == "other":
            core_form.marital_status_others = clean_value(request.POST.get("marital_status_others"))
        else:
            core_form.marital_status_others = None

        core_form.education = lk(EducationLevel, "education")
        if request.POST.get("education") == "other":
            core_form.education_others = clean_value(request.POST.get("education_others"))
        else:
            core_form.education_others = None

        # Section III
        core_form.height_cm = clean_value(request.POST.get("height_cm"))
        core_form.weight_kg = clean_value(request.POST.get("weight_kg"))

        core_form.has_familial_cancer = lk(CoMorbiditieOptions, "has_familial_cancer")
        if request.POST.get("has_familial_cancer") == "yes":
            core_form.cancer_type = lk(CancerType, "cancer_type")
            core_form.relative_degree = lk(RelativeDegree, "relative_degree")
            if request.POST.get("relative_degree") == "other":
                core_form.relative_degree_other = clean_value(request.POST.get("relative_degree_others"))
            else:
                core_form.relative_degree_other = None
            core_form.primary_tumor_site = clean_value(request.POST.get("primary_tumor_site"))
            core_form.age_at_diagnosis = clean_int(request.POST.get("age_at_diagnosis"))
            core_form.date_of_diagnosis = clean_date(request.POST.get("date_of_diagnosis"))
        else:
            core_form.cancer_type = None
            core_form.relative_degree = None
            core_form.relative_degree_other = None
            core_form.primary_tumor_site = None
            core_form.age_at_diagnosis = None
            core_form.date_of_diagnosis = None

        core_form.microscopic_confirmation_later = lk(CoMorbiditieOptions, "microscopic_confirmation_later")

        core_form.longest_duration_of_symptoms = clean_int(request.POST.get("longest_duration_of_symptoms"))
        core_form.anatomical_site_of_specimen = clean_value(request.POST.get("anatomical_site_of_specimen"))
        core_form.pathology_slide_no = clean_value(request.POST.get("pathology_slide_no"))
        core_form.date_of_reporting = clean_date(request.POST.get("date_of_reporting"))
        core_form.primary_site_description = clean_value(request.POST.get("primary_site_description"))
        core_form.morphology_description = clean_value(request.POST.get("morphology_description"))

        # ICD-O-3 Coding
        icd10_code = None

        primary_topo = lk_icdo(ICDOTopography, "icdo3_primary_site")
        core_form.icdo3_primary_site_code = primary_topo
        if primary_topo:
            core_form.topography_description = primary_topo.description
            if primary_topo.icd10_code:
                icd10_code = primary_topo.icd10_code
        else:
            core_form.topography_description = clean_value(request.POST.get("topography_description"))

        primary_morph = lk_icdo(ICDOMorphology, "icdo3_primary_histology")
        core_form.icdo3_primary_histology_code = primary_morph
        if primary_morph:
            core_form.primary_histology_morphology_description = primary_morph.description
            if primary_morph.icd10_code and not icd10_code:
                icd10_code = primary_morph.icd10_code
        else:
            core_form.primary_histology_morphology_description = clean_value(
                request.POST.get("primary_histology_morphology_description") or
                request.POST.get("tumor_morphology_description")
            )

        secondary_topo = lk_icdo(ICDOTopography, "icdo3_secondary_site")
        core_form.icdo3_secondary_site_topography_code = secondary_topo
        if secondary_topo:
            core_form.secondary_site_description = secondary_topo.description
            if secondary_topo.icd10_code and not icd10_code:
                icd10_code = secondary_topo.icd10_code
        else:
            core_form.secondary_site_description = clean_value(request.POST.get("secondary_site_description"))

        metastasis_morph = lk_icdo(ICDOMorphology, "icdo3_metastasis_morphology")
        core_form.icdo3_metastasis_morphology_code = metastasis_morph
        if metastasis_morph:
            core_form.morphology_of_metastasis_description = metastasis_morph.description
            if metastasis_morph.icd10_code and not icd10_code:
                icd10_code = metastasis_morph.icd10_code
        else:
            core_form.morphology_of_metastasis_description = clean_value(request.POST.get("morphology_of_metastasis_description"))

        core_form.icd10_tumor_site_code = icd10_code or clean_value(request.POST.get("icd10_tumor_site_code"))
        core_form.laterality = lk(Laterality, "laterality")
        core_form.if_laterality_is_paired_site = lk(LateralityPairedSite, "if_laterality_is_paired_site")
        core_form.sequence = lk(SequenceType, "sequence")

        # Section IV
        core_form.ceod_before_cancer_treatment = lk(ClinicalExtentOfDisease, "clinical_extent_of_disease_before_cancer_directed_treatment")
        if request.POST.get("clinical_extent_of_disease_before_cancer_directed_treatment") == "other":
            core_form.ceod_before_cancer_treatment_others = clean_value(request.POST.get("clinical_extent_of_disease_before_cancer_directed_treatment_others"))
        else:
            core_form.ceod_before_cancer_treatment_others = None

        core_form.staging_system = lk(StagingSystem, "staging_system")
        if request.POST.get("staging_system") == "other":
            core_form.staging_system_others = clean_value(request.POST.get("staging_system_others"))
        else:
            core_form.staging_system_others = None

        core_form.tnm_t = clean_value(request.POST.get("t"))
        core_form.tnm_n = clean_value(request.POST.get("n"))
        core_form.tnm_m = clean_value(request.POST.get("m"))
        core_form.tnm = f"{core_form.tnm_t},{core_form.tnm_n},{core_form.tnm_m}"
        core_form.composite_stage = clean_value(request.POST.get("composite_stage"))

        # Prior Treatment
        core_form.treatment_given_prior_to_registration_at_ri = lk(CoMorbiditieOptions, "treatment_given_prior_to_registration_at_ri")

        if request.POST.get("treatment_given_prior_to_registration_at_ri") == "yes":
            core_form.prior_treatment_type = lk(TreatmentAllopathicType, "prior_treatment_type")
            core_form.prior_types_of_targeted_therapy = lk(TargetedTherapyType, "prior_types_of_targeted_therapy")
            if request.POST.get("prior_types_of_targeted_therapy") == "other":
                core_form.prior_types_of_targeted_therapy_others = clean_value(request.POST.get("prior_target_therapy_others"))
            else:
                core_form.prior_types_of_targeted_therapy_others = None
        else:
            core_form.prior_treatment_type = None
            core_form.prior_types_of_targeted_therapy = None
            core_form.prior_types_of_targeted_therapy_others = None

        # RI
        core_form.ri_treatment_type = lk(TreatmentAllopathicType, "ri_treatment_type")
        core_form.ri_types_of_targeted_therapy = lk(TargetedTherapyType, "ri_types_of_targeted_therapy")
        if request.POST.get("ri_types_of_targeted_therapy") == "other":
            core_form.ri_types_of_targeted_therapy_others = clean_value(request.POST.get("ri_target_therapy_others"))
        else:
            core_form.ri_types_of_targeted_therapy_others = None

        # Section V & VI
        ecog_val = request.POST.get("ecog_known")
        if ecog_val == "known":
            core_form.ecog_status_known = True
            core_form.ecog_status = lk(ECOGStatus, "ecog_status")

            if request.POST.get("ecog_status") == "death":
                core_form.date_of_death = clean_date(request.POST.get("date_of_death"))
            else:
                core_form.date_of_death = None
        else:
            core_form.ecog_status_known = False
            core_form.date_of_death = None
            core_form.ecog_status = None

        core_form.name_of_person_completing_form = clean_value(request.POST.get("name_of_person_completing_form"))
        core_form.signature = clean_value(request.POST.get("name_of_person_completing_form"))
        core_form.date_of_completion_of_this_form = clean_date(request.POST.get("date_of_completion_of_this_form"))

        core_form.mtdc_registration_number = clean_value(request.POST.get("mtdc_registration_number"))
        core_form.mtdc_patient_id = clean_value(request.POST.get("mtdc_patient_id"))
        core_form.remarks = clean_value(request.POST.get("remarks"))

        if request.user.role.code in ["doctor", "resident"]:
            core_form.is_complete = True
        else:
            core_form.is_complete = False

        try:
            core_form.updated_by = request.user
            core_form.save()
            _sync_core_to_registration(core_form)
            save_patient_habits_and_comorbidities(core_form, request)
            save_patient_treatments(core_form, request)

            core_form.identifications.all().delete()

            selected_ids = request.POST.getlist("id_type")
            for uid in selected_ids:
                if uid == "others":
                    other_name = request.POST.get("other_id_name")
                    other_number = request.POST.get("other_id_no")
                    if other_name and other_number:
                        id_type = UniqueIdentificationType.objects.get(code="others")
                        PatientIdentification.objects.create(
                            patient=core_form,
                            id_type=id_type,
                            id_number=f"{other_name}: {other_number}"
                        )
                else:
                    number = request.POST.get(f"{uid}_no")
                    if number:
                        id_type = UniqueIdentificationType.objects.get(code=uid)
                        PatientIdentification.objects.create(
                            patient=core_form,
                            id_type=id_type,
                            id_number=number
                        )

            # diagnosis methods
            core_form.diagnosis_methods.all().delete()
            selected_methods = list(request.POST.getlist("method_of_diagnosis"))
            if request.POST.getlist("microscopic_method_type") and "microscopic" not in selected_methods:
                selected_methods.append("microscopic")
            if request.POST.getlist("xray_method_type") and "x_ray_imaging" not in selected_methods:
                selected_methods.append("x_ray_imaging")
            if request.POST.getlist("diag_others_method_type") and "others" not in selected_methods:
                selected_methods.append("others")
            for code in selected_methods:
                method = MethodOfDiagnosis.objects.get(code=code)
                PatientDiagnosisMethod.objects.create(
                    patient=core_form,
                    diagnosis_method=method
                )

            # microscopic methods — soft-delete deselected ones
            selected_micro = request.POST.getlist("microscopic_method_type")
            core_form.microscopic_methods.filter(is_active=True).exclude(microscopic_method__code__in=selected_micro).update(is_active=False)
            for code in selected_micro:
                try:
                    method = MicroscopicMethod.objects.get(code=code)
                except MicroscopicMethod.DoesNotExist:
                    continue

                date_str = request.POST.get(f"micro_date_{code}")
                specify = request.POST.get(f"micro_specify_{code}")
                file = request.FILES.get(f"micro_file_{code}")

                date_obj = None
                if date_str:
                    try:
                        date_obj = datetime.strptime(date_str, "%d/%m/%Y").date()
                    except ValueError:
                        date_obj = None

                # Only look at the currently active record for this method
                existing_record = core_form.microscopic_methods.filter(
                    microscopic_method=method, is_active=True
                ).order_by("-id").first()

                # Check if there's an inactive record we can reactivate
                inactive_record = None
                if not existing_record:
                    inactive_record = core_form.microscopic_methods.filter(
                        microscopic_method=method, is_active=False
                    ).order_by("-id").first()

                if existing_record:
                    if file or (date_obj != existing_record.date):
                        PatientMicroscopicMethod.objects.create(
                            patient=core_form,
                            microscopic_method=method,
                            date=date_obj,
                            details=specify,
                            report_file=file,
                            is_active=True
                        )
                    else:
                        existing_record.details = specify
                        existing_record.save()
                elif inactive_record:
                    # Reactivate: re-selected after being deselected
                    inactive_record.is_active = True
                    inactive_record.details = specify or inactive_record.details
                    if date_obj:
                        inactive_record.date = date_obj
                    if file:
                        PatientMicroscopicMethod.objects.create(
                            patient=core_form,
                            microscopic_method=method,
                            date=date_obj,
                            details=specify,
                            report_file=file,
                            is_active=True
                        )
                    else:
                        inactive_record.save()
                else:
                    PatientMicroscopicMethod.objects.create(
                        patient=core_form,
                        microscopic_method=method,
                        date=date_obj,
                        details=specify,
                        report_file=file,
                        is_active=True
                    )

            # xray methods — soft-delete deselected ones
            selected_xray = request.POST.getlist("xray_method_type")
            core_form.xray_methods.filter(is_active=True).exclude(xray_method__code__in=selected_xray).update(is_active=False)
            for code in selected_xray:
                try:
                    method = XRayMethod.objects.get(code=code)
                except XRayMethod.DoesNotExist:
                    continue

                date_str = request.POST.get(f"xray_date_{code}")
                specify = request.POST.get(f"xray_specify_{code}")
                file = request.FILES.get(f"xray_file_{code}")

                date_obj = None
                if date_str:
                    try:
                        date_obj = datetime.strptime(date_str, "%d/%m/%Y").date()
                    except ValueError:
                        date_obj = None

                # Only look at the currently active record for this method
                existing_record = core_form.xray_methods.filter(
                    xray_method=method, is_active=True
                ).order_by("-id").first()

                # Check if there's an inactive record we can reactivate
                inactive_record = None
                if not existing_record:
                    inactive_record = core_form.xray_methods.filter(
                        xray_method=method, is_active=False
                    ).order_by("-id").first()

                if existing_record:
                    if file or (date_obj != existing_record.date):
                        PatientXRayMethod.objects.create(
                            patient=core_form,
                            xray_method=method,
                            date=date_obj,
                            details=specify,
                            scan_file=file,
                            is_active=True
                        )
                    else:
                        existing_record.details = specify
                        existing_record.save()
                elif inactive_record:
                    # Reactivate: re-selected after being deselected
                    inactive_record.is_active = True
                    inactive_record.details = specify or inactive_record.details
                    if date_obj:
                        inactive_record.date = date_obj
                    if file:
                        PatientXRayMethod.objects.create(
                            patient=core_form,
                            xray_method=method,
                            date=date_obj,
                            details=specify,
                            scan_file=file,
                            is_active=True
                        )
                    else:
                        inactive_record.save()
                else:
                    PatientXRayMethod.objects.create(
                        patient=core_form,
                        xray_method=method,
                        date=date_obj,
                        details=specify,
                        scan_file=file,
                        is_active=True
                    )

            # other diagnostic — soft-delete deselected ones
            selected_other = request.POST.getlist("diag_others_method_type")
            core_form.other_diagnostic_methods.filter(is_active=True).exclude(other_method__code__in=selected_other).update(is_active=False)
            for code in selected_other:
                try:
                    method = DiagnosticOtherMethod.objects.get(code=code)
                except DiagnosticOtherMethod.DoesNotExist:
                    continue

                date_str = request.POST.get(f"others_date_{code}")
                specify = request.POST.get(f"others_specify_{code}")
                file = request.FILES.get(f"others_file_{code}")

                date_obj = None
                if date_str:
                    try:
                        date_obj = datetime.strptime(date_str, "%d/%m/%Y").date()
                    except ValueError:
                        date_obj = None

                # Only look at the currently active record for this method
                existing_record = core_form.other_diagnostic_methods.filter(
                    other_method=method, is_active=True
                ).order_by("-id").first()

                # Check if there's an inactive record we can reactivate
                inactive_record = None
                if not existing_record:
                    inactive_record = core_form.other_diagnostic_methods.filter(
                        other_method=method, is_active=False
                    ).order_by("-id").first()

                if existing_record:
                    if file or (date_obj != existing_record.date):
                        PatientDiagnosticOtherMethod.objects.create(
                            patient=core_form,
                            other_method=method,
                            date=date_obj,
                            details=specify,
                            document=file,
                            is_active=True
                        )
                    else:
                        existing_record.details = specify
                        existing_record.save()
                elif inactive_record:
                    # Reactivate: re-selected after being deselected
                    inactive_record.is_active = True
                    inactive_record.details = specify or inactive_record.details
                    if date_obj:
                        inactive_record.date = date_obj
                    if file:
                        PatientDiagnosticOtherMethod.objects.create(
                            patient=core_form,
                            other_method=method,
                            date=date_obj,
                            details=specify,
                            document=file,
                            is_active=True
                        )
                    else:
                        inactive_record.save()
                else:
                    PatientDiagnosticOtherMethod.objects.create(
                        patient=core_form,
                        other_method=method,
                        date=date_obj,
                        details=specify,
                        document=file,
                        is_active=True
                    )

            messages.success(request, "Patient record updated successfully.")
            return redirect("core_from:patient_detail", patient_id=core_form.id)
        except Exception as e:
            messages.error(request, f"Error saving: {str(e)}")

    latest_microscopic = get_latest_by_method(
        core_form.microscopic_methods.filter(is_active=True), 'microscopic_method'
    )
    latest_xray = get_latest_by_method(
        core_form.xray_methods.filter(is_active=True), 'xray_method'
    )
    latest_others = get_latest_by_method(
        core_form.other_diagnostic_methods.filter(is_active=True), 'other_method'
    )

    existing_habits = {
        h.habit.code: h for h in core_form.patient_habits.select_related("habit", "habit_option")
    }
    existing_comorbidities = {
        c.co_morbidity.code: c for c in core_form.patient_co_morbidities.select_related("co_morbidity", "co_morbidity_option")
    }

    prior_tx_records = TreatmentGivenPriorRI.objects.filter(patient=core_form)
    prior_tx_dict = {}
    prior_tx_others = []
    for tx in prior_tx_records:
        modality_code = tx.treatment_modality.code if tx.treatment_modality else None
        if modality_code == "other":
            prior_tx_others.append(tx)
        elif modality_code:
            prior_tx_dict[modality_code] = tx
            
    ri_tx_records = TreatmentGivenAtRI.objects.filter(patient=core_form)
    ri_tx_dict = {}
    ri_tx_others = []
    for tx in ri_tx_records:
        modality_code = tx.treatment_modality.code if tx.treatment_modality else None
        if modality_code == "other":
            ri_tx_others.append(tx)
        elif modality_code:
            ri_tx_dict[modality_code] = tx

    context = {
        "core_form": core_form,
        "patient": core_form,
        "prior_tx_dict": prior_tx_dict,
        "prior_tx_others": prior_tx_others,
        "ri_tx_dict": ri_tx_dict,
        "ri_tx_others": ri_tx_others,
        "edit_mode": True,
        "read_only": mode != 'edit',
        "mode": mode,
        "referrer": referrer,
        "existing_habits": existing_habits,
        "existing_comorbidities": existing_comorbidities,
        "case_reg_options": CaseRegistrationThrough.objects.all().order_by("id"),
        "referral_options": ReferralType.objects.all().order_by("id"),
        "gender_options": Gender.objects.all().order_by("id"),
        "uid_options": UniqueIdentificationType.objects.all().order_by("id"),
        "residence_options": ResidenceType.objects.all().order_by("id"),
        "states": State.objects.all(),
        "relative_types": RelativeType.objects.all().order_by("id"),
        "marital_options": MaritalStatus.objects.all().order_by("id"),
        "education_options": EducationLevel.objects.all().order_by("id"),
        "habits": Habits.objects.all().order_by("id"),
        "habit_options": HabitOptions.objects.all().order_by("id"),
        "comorbidities": CoMorbidities.objects.all().order_by("id"),
        "comorbidity_options": CoMorbiditieOptions.objects.all().order_by("id"),
        "cancer_type_options": CancerType.objects.all().order_by("id"),
        "relative_degree_options": RelativeDegree.objects.all().order_by("id"),
        "diagnosis_options": MethodOfDiagnosis.objects.all().order_by("id"),
        "microscopic_method_options": MicroscopicMethod.objects.all().order_by("id"),
        "xray_method_options": XRayMethod.objects.all().order_by("id"),
        "diag_others_method_options": DiagnosticOtherMethod.objects.all().order_by("id"),
        "laterality_options": Laterality.objects.all().order_by("id"),
        "laterality_paired_options": LateralityPairedSite.objects.all().order_by("id"),
        "sequence_options": SequenceType.objects.all().order_by("id"),
        "ceod_options": ClinicalExtentOfDisease.objects.all().order_by("id"),
        "staging_options": StagingSystem.objects.all().order_by("id"),
        "treatment_type_options": TreatmentAllopathicType.objects.all().order_by("id"),
        "targeted_therapy_options": TargetedTherapyType.objects.all().order_by("id"),
        "ecog_options": ECOGStatus.objects.all().order_by("id"),
        "intention_options": TreatmentIntention.objects.all().order_by("id"),
        "role_options": TreatmentRole.objects.all().order_by("id"),
        "cdt_options": CDTDetails.objects.all().order_by("id"),
        "icdo_topography_options": ICDOTopography.objects.all().order_by("icdo_code"),
        "icdo_morphology_options": ICDOMorphology.objects.all().order_by("icdo_code"),
        "other_data": other_data,
        "latest_microscopic": latest_microscopic,
        "latest_xray": latest_xray,
        "latest_others": latest_others,
    }
    return render(request, "core_from/edit_core_form.html", context)


@login_required
@hide_ids_in_url({'patient_id': 'patient_id'}, model_classes={'patient_id': PatientCoreForm})
def patient_delete(request, patient_id):
    """Delete a PatientCoreForm. Receptionist, doctor, resident only."""
    is_receptionist = request.user.role_code == "receptionist"
    is_doctor = request.user.role_code == "doctor"
    is_resident = request.user.role_code == "resident"

    if not (is_receptionist or is_doctor or is_resident):
        if request.user.role_code == "admin" or request.user.is_superuser:
            messages.error(request, "Access denied: Admins do not have access to patient forms.")
            return redirect("dashboard:admin_home")
        return redirect("core_from:user_home")

    patient = get_object_or_404(PatientCoreForm, id=patient_id)

    if request.method == "POST":
        name = patient.full_name or "Unknown"
        patient.delete()
        
        # Remove from recent_patients list in session
        recent = request.session.get('recent_patients', [])
        recent = [p for p in recent if p.get('id') != patient_id]
        request.session['recent_patients'] = recent
        
        messages.success(request, f"Patient '{name}' deleted successfully.")
        if is_doctor or is_resident:
            return redirect("dashboard:all_patients")
        if is_receptionist:
            return redirect("dashboard:receptionist_dashboard")

    # Fallback redirect
    return redirect("core_from:patient_detail", patient_id=patient.id)


@login_required
def submit_core(request):
    if request.method == "POST":
        request.session["core_submitted"] = True
    return redirect("core_from:user_home")


@login_required
def reset_form(request):
    request.session["core_submitted"] = False
    return redirect("core_from:user_home")


def save_patient_habits_and_comorbidities(core_form, request):
    from registration.models import DemographicRegistrationForm
    demo, _ = DemographicRegistrationForm.objects.get_or_create(core_form=core_form)

    # Process habits
    habit_mappings = [
        ("smoking", "smoking"),
        ("smokeless", "smokeless"),
        ("betel_nut_wit_tobacco", "betel_nut_with_tobacco"),
        ("betel_nut_without_tobacco", "betel_nut_without_tobacco"),
        ("alcohol_use", "alcohol_use"),
    ]
    
    # Delete existing ones for this demographics first
    PatientHabit.objects.filter(demographics=demo).delete()
    
    for master_code, html_name in habit_mappings:
        option_code = request.POST.get(html_name)
        if option_code:
            from master.models import Habits, HabitOptions
            habit_obj = Habits.objects.filter(code=master_code).first()
            option_obj = HabitOptions.objects.filter(code=option_code).first()
            
            # Clean duration
            duration_str = request.POST.get(f"{html_name}_duration_months")
            duration = None
            if duration_str and duration_str.strip():
                try:
                    duration = int(duration_str)
                except (ValueError, TypeError):
                    duration = None
        
            if habit_obj and option_obj:
                PatientHabit.objects.create(
                    demographics=demo,
                    habit=habit_obj,
                    habit_option=option_obj,
                    duration_months=duration
                )
                
    # Process comorbidities
    comorbidity_mappings = [
        ("tuberculosis", "tuberculosis"),
        ("hypertension", "hypertension"),
        ("diabetes", "diabetes"),
        ("ischemic_heart_disease", "ischemic_heart_disease"),
        ("bronchial_asthma_copd", "bronchial_asthma_copd"),
        ("stroke", "stroke"),
        ("depression", "depression"),
        ("chronic_hepatitis_b", "chronic_hepatitis_b"),
        ("chronic_hepatitis_c", "chronic_hepatitis_c"),
        ("nafld", "nafld"),
        ("chronic_kidney_diseases", "chronic_kidney_diseases"),
        ("hiv_aids", "hiv_aids"),
        ("hypothyroidism", "hypothyroidism"),
        ("other", "comorbidities_others"),
    ]
    
    # Delete existing ones for this demographics first
    PatientCoMorbidity.objects.filter(demographics=demo).delete()
    
    for master_code, html_name in comorbidity_mappings:
        option_code = request.POST.get(html_name)
        if option_code:
            from master.models import CoMorbidities, CoMorbiditieOptions
            comorb_obj = CoMorbidities.objects.filter(code=master_code).first()
            option_obj = CoMorbiditieOptions.objects.filter(code=option_code).first()
            
            # Clean duration
            duration_str = request.POST.get(f"{html_name}_duration_months")
            duration = None
            if duration_str and duration_str.strip():
                try:
                    duration = int(duration_str)
                except (ValueError, TypeError):
                    duration = None
            
            # Specify
            if master_code == "other":
                specify = request.POST.get("comorbidities_others_specify")
                if specify:
                    demo.comorbidities_others_specify = specify.strip() or None
                    demo.save()
            
            if comorb_obj and option_obj:
                PatientCoMorbidity.objects.create(
                    demographics=demo,
                    co_morbidity=comorb_obj,
                    co_morbidity_option=option_obj,
                    duration_months=duration
                )


def save_patient_treatments(core_form, request):
    from master.models import TreatmentIntention, TreatmentRole, CDTDetails, TreatmentModality
    from .models import TreatmentGivenPriorRI, TreatmentGivenAtRI
    from datetime import datetime

    def clean_value(value):
        return value if value and value.strip() else None

    def clean_date(date_str):
        if not date_str: return None
        try:
            return datetime.strptime(date_str, "%d/%m/%Y").date()
        except ValueError:
            try: return datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError: return None

    # 1. Process Prior Treatment
    TreatmentGivenPriorRI.objects.filter(patient=core_form).delete()

    if request.POST.get("treatment_given_prior_to_registration_at_ri") == "yes":
        modalities_prior = [
            ("surgery", "surgery_prior", "prior_surgery"),
            ("radio", "radiotherapy_prior", "prior_radio"),
            ("chemo", "chemotherapy_prior", "prior_chemo"),
            ("hormone", "hormonetherapy_prior", "prior_hormone"),
            ("targeted", "targetedtherapy_prior", "prior_targeted"),
        ]

        for modality, form_prefix, field_prefix in modalities_prior:
            is_selected = request.POST.get(f"prior_{modality}_selected") == "on"
            
            intention_code = (
                request.POST.get(f"{form_prefix}_intention")
                or request.POST.get(f"r{form_prefix[1:]}_intention")
                or request.POST.get("prior_intention")
            )
            role_code = (
                request.POST.get(f"{form_prefix}_role")
                or request.POST.get(f"r{form_prefix[1:]}_role")
                or request.POST.get("prior_role")
            )
            cdt_code = request.POST.get(f"{form_prefix}_cdt_details") or request.POST.get("prior_cdt_details") if modality == "surgery" else None
            
            date_val = clean_date(request.POST.get(f"{field_prefix}_date"))
            start_val = clean_date(request.POST.get(f"{field_prefix}_start"))
            end_val = clean_date(request.POST.get(f"{field_prefix}_end"))
            
            has_data = any([intention_code, role_code, cdt_code, date_val, start_val, end_val])
            
            if is_selected or has_data:
                modality_obj = TreatmentModality.objects.filter(code=modality).first()
                TreatmentGivenPriorRI.objects.create(
                    patient=core_form,
                    treatment_modality=modality_obj,
                    intention=TreatmentIntention.objects.filter(code=intention_code).first() if intention_code else None,
                    role=TreatmentRole.objects.filter(code=role_code).first() if role_code else None,
                    cdt_details=CDTDetails.objects.filter(code=cdt_code).first() if cdt_code else None,
                    treatment_date=date_val,
                    start_date=start_val,
                    end_date=end_val,
                    other_treatment_name=None
                )

        # Process multiple Prior Others rows
        other_names = request.POST.getlist("prior_other_treatment_name")
        other_intentions = request.POST.getlist("others_prior_intention")
        other_roles = request.POST.getlist("others_prior_role")
        other_dates = request.POST.getlist("prior_other_date")
        other_starts = request.POST.getlist("prior_other_start")
        other_ends = request.POST.getlist("prior_other_end")

        other_modality = TreatmentModality.objects.filter(code="other").first()

        for i in range(len(other_names)):
            name_val = clean_value(other_names[i])
            intention_code = other_intentions[i] if i < len(other_intentions) else None
            role_code = other_roles[i] if i < len(other_roles) else None
            date_val = clean_date(other_dates[i]) if i < len(other_dates) else None
            start_val = clean_date(other_starts[i]) if i < len(other_starts) else None
            end_val = clean_date(other_ends[i]) if i < len(other_ends) else None

            has_data = any([intention_code, role_code, date_val, start_val, end_val, name_val])
            if has_data:
                TreatmentGivenPriorRI.objects.create(
                    patient=core_form,
                    treatment_modality=other_modality,
                    intention=TreatmentIntention.objects.filter(code=intention_code).first() if intention_code else None,
                    role=TreatmentRole.objects.filter(code=role_code).first() if role_code else None,
                    cdt_details=None,
                    treatment_date=date_val,
                    start_date=start_val,
                    end_date=end_val,
                    other_treatment_name=name_val
                )

    # 2. Process RI Treatment
    TreatmentGivenAtRI.objects.filter(patient=core_form).delete()
    modalities_ri = [
        ("surgery", "surgery_ri", "ri_surgery"),
        ("radio", "radiotherapy_ri", "ri_radio"),
        ("chemo", "chemotherapy_ri", "ri_chemo"),
        ("hormone", "hormonetherapy_ri", "ri_hormone"),
        ("targeted", "targetedtherapy_ri", "ri_targeted"),
    ]

    for modality, form_prefix, field_prefix in modalities_ri:
        is_selected = request.POST.get(f"ri_{modality}_selected") == "on"
        
        intention_code = request.POST.get(f"{form_prefix}_intention") or request.POST.get("ri_intention")
        role_code = request.POST.get(f"{form_prefix}_role") or request.POST.get("ri_role")
        cdt_code = request.POST.get(f"{form_prefix}_cdt_details") or request.POST.get("ri_cdt_details") if modality == "surgery" else None
        
        date_val = clean_date(request.POST.get(f"{field_prefix}_date"))
        start_val = clean_date(request.POST.get(f"{field_prefix}_start"))
        end_val = clean_date(request.POST.get(f"{field_prefix}_end"))
        
        has_data = any([intention_code, role_code, cdt_code, date_val, start_val, end_val])
        
        if is_selected or has_data:
            modality_obj = TreatmentModality.objects.filter(code=modality).first()
            TreatmentGivenAtRI.objects.create(
                patient=core_form,
                treatment_modality=modality_obj,
                intention=TreatmentIntention.objects.filter(code=intention_code).first() if intention_code else None,
                role=TreatmentRole.objects.filter(code=role_code).first() if role_code else None,
                cdt_details=CDTDetails.objects.filter(code=cdt_code).first() if cdt_code else None,
                treatment_date=date_val,
                start_date=start_val,
                end_date=end_val,
                other_treatment_name=None
            )

    # Process multiple RI Others rows
    ri_other_names = request.POST.getlist("ri_other_treatment_name")
    ri_other_intentions = request.POST.getlist("others_ri_intention")
    ri_other_roles = request.POST.getlist("others_ri_role")
    ri_other_dates = request.POST.getlist("ri_other_date")
    ri_other_starts = request.POST.getlist("ri_other_start")
    ri_other_ends = request.POST.getlist("ri_other_end")

    other_modality = TreatmentModality.objects.filter(code="other").first()

    for i in range(len(ri_other_names)):
        name_val = clean_value(ri_other_names[i])
        intention_code = ri_other_intentions[i] if i < len(ri_other_intentions) else None
        role_code = ri_other_roles[i] if i < len(ri_other_roles) else None
        date_val = clean_date(ri_other_dates[i]) if i < len(ri_other_dates) else None
        start_val = clean_date(ri_other_starts[i]) if i < len(ri_other_starts) else None
        end_val = clean_date(ri_other_ends[i]) if i < len(ri_other_ends) else None

        has_data = any([intention_code, role_code, date_val, start_val, end_val, name_val])
        if has_data:
            TreatmentGivenAtRI.objects.create(
                patient=core_form,
                treatment_modality=other_modality,
                intention=TreatmentIntention.objects.filter(code=intention_code).first() if intention_code else None,
                role=TreatmentRole.objects.filter(code=role_code).first() if role_code else None,
                cdt_details=None,
                treatment_date=date_val,
                start_date=start_val,
                end_date=end_val,
                other_treatment_name=name_val
            )


@login_required
@hide_ids_in_url({'patient_id': 'patient_id'}, model_classes={'patient_id': PatientCoreForm})
def treatment_details(request, patient_id):
    # Permission check
    is_admin    = request.user.role_code == 'admin' or request.user.is_superuser
    is_doctor   = request.user.role_code == 'doctor'
    is_resident = request.user.role_code == 'resident'

    if not (is_admin or is_doctor or is_resident):
        messages.error(request, 'Access denied.')
        return redirect('core_from:user_home')

    patient = get_object_or_404(PatientCoreForm, id=patient_id)

    # Helper: same clean_date used in your core form view
    def clean_date(val):
        if not val or not val.strip():
            return None
        for fmt in ('%d/%m/%Y', '%Y-%m-%d', '%d-%m-%Y'):
            try:
                return datetime.strptime(val.strip(), fmt).date()
            except ValueError:
                continue
        return None

    def clean_value(val):
        if val is None:
            return None
        return val.strip() or None

    # Helper: resolve FK lookup (mirrors your lk() helper)
    def lk(model, field_name):
        code = request.POST.get(field_name, '').strip()
        if not code:
            return None
        return model.objects.filter(code=code).first()

    # Helper: format a date field back to DD/MM/YYYY for flatpickr
    def fmt_date(val):
        if val and hasattr(val, 'strftime'):
            return val.strftime('%d/%m/%Y')
        return val or ''

    # POST — update section 4 fields directly on PatientCoreForm
    if request.method == 'POST':
        try:
            # Q27
            patient.ceod_before_cancer_treatment = lk(
                ClinicalExtentOfDisease,
                'clinical_extent_of_disease_before_cancer_directed_treatment'
            )
            if request.POST.get('clinical_extent_of_disease_before_cancer_directed_treatment') == 'other':
                patient.ceod_before_cancer_treatment_others = clean_value(
                    request.POST.get('clinical_extent_of_disease_before_cancer_directed_treatment_others')
                )
            else:
                patient.ceod_before_cancer_treatment_others = None

            # Q28
            patient.staging_system = lk(StagingSystem, 'staging_system')
            if request.POST.get('staging_system') == 'other':
                patient.staging_system_others = clean_value(request.POST.get('staging_system_others'))
            else:
                patient.staging_system_others = None

            patient.tnm_t           = clean_value(request.POST.get('tnm_t'))
            patient.tnm_n           = clean_value(request.POST.get('tnm_n'))
            patient.tnm_m           = clean_value(request.POST.get('tnm_m'))
            patient.tnm             = f"{patient.tnm_t},{patient.tnm_n},{patient.tnm_m}"
            patient.composite_stage = clean_value(request.POST.get('composite_stage'))

            # Q29 — Prior Treatment
            patient.treatment_given_prior_to_registration_at_ri = lk(
                CoMorbiditieOptions,
                'treatment_given_prior_to_registration_at_ri'
            )

            if request.POST.get('treatment_given_prior_to_registration_at_ri') == 'yes':
                patient.prior_treatment_type  = lk(TreatmentAllopathicType, 'prior_treatment_type')
                patient.prior_types_of_targeted_therapy = lk(
                    TargetedTherapyType, 'prior_types_of_targeted_therapy'
                )
                if request.POST.get('prior_types_of_targeted_therapy') == 'other':
                    patient.prior_types_of_targeted_therapy_others = clean_value(
                        request.POST.get('prior_target_therapy_others')
                    )
                else:
                    patient.prior_types_of_targeted_therapy_others = None
            else:
                patient.prior_treatment_type = None
                patient.prior_types_of_targeted_therapy        = None
                patient.prior_types_of_targeted_therapy_others = None
            
            ecog_val = request.POST.get("ecog_known")
            if ecog_val == "known":
                patient.ecog_status_known = True
                patient.ecog_status = lk(ECOGStatus, "ecog_status")
            else:
                patient.ecog_status_known = False

            patient.date_of_death = clean_date(request.POST.get("date_of_death"))

            # Q30 — RI Treatment
            patient.ri_treatment_type = lk(TreatmentAllopathicType, 'ri_treatment_type')
            patient.ri_intention      = lk(TreatmentIntention, 'ri_intention')
            patient.ri_role           = lk(TreatmentRole, 'ri_role')
            patient.ri_cdt_details    = lk(CDTDetails, 'ri_cdt_details')

            patient.ri_types_of_targeted_therapy = lk(TargetedTherapyType, 'ri_types_of_targeted_therapy')
            if request.POST.get('ri_types_of_targeted_therapy') == 'other':
                patient.ri_types_of_targeted_therapy_others = clean_value(
                    request.POST.get('ri_target_therapy_others')
                )
            else:
                patient.ri_types_of_targeted_therapy_others = None
            
            patient.name_of_person_completing_form = clean_value(request.POST.get("name_of_person_completing_form"))
            patient.date_of_completion_of_this_form = clean_date(request.POST.get("date_of_completion_of_this_form"))
            
            patient.is_complete = True
            patient.save()

            # Save patient treatment rows using the master-relationship logic
            save_patient_treatments(patient, request)

            messages.success(request, 'Treatment details updated successfully.')
            return redirect('core_from:patient_detail', patient_id=patient.id)

        except Exception as e:
            messages.error(request, f'Error saving treatment details: {str(e)}')
            return redirect('core_from:treatment_details', patient_id=patient.id)

    # GET request — build form_data from existing PatientCoreForm FK fields
    def fk_code(field):
        val = getattr(patient, field, None)
        return val.code if val else ''

    from master.models import (
        TreatmentAllopathicType, TreatmentIntention, TreatmentRole, CDTDetails,
        TargetedTherapyType, ECOGStatus
    )

    form_data = {
        # Q27
        'clinical_extent_of_disease_before_cancer_directed_treatment':        fk_code('ceod_before_cancer_treatment'),
        'clinical_extent_of_disease_before_cancer_directed_treatment_others': patient.ceod_before_cancer_treatment_others or '',

        # Q28
        'staging_system':        fk_code('staging_system'),
        'staging_system_others': patient.staging_system_others or '',
        'tnm_t':                 patient.tnm_t or '',
        'tnm_n':                 patient.tnm_n or '',
        'tnm_m':                 patient.tnm_m or '',
        'composite_stage':       patient.composite_stage or '',

        # Q29
        'treatment_given_prior_to_registration_at_ri': fk_code('treatment_given_prior_to_registration_at_ri'),
        'prior_treatment_type':                        fk_code('prior_treatment_type'),
        'prior_intention':                             fk_code('prior_tx_intention'),
        'prior_role':                                  fk_code('prior_tx_role'),
        'prior_cdt_details':                           fk_code('prior_tx_cdt_details'),
        'prior_types_of_targeted_therapy':             fk_code('prior_types_of_targeted_therapy'),
        'prior_target_therapy_others':                 patient.prior_types_of_targeted_therapy_others or '',
        'prior_other_treatment_name':                  patient.prior_other_name or '',

        # ECOG
        'ecog_status_known':    patient.ecog_status_known or '',
        'ecog_status':   patient.ecog_status or '',
        'date_of_death': fmt_date(patient.date_of_death),

        # Q30
        'ri_treatment_type':            fk_code('ri_treatment_type'),
        'ri_intention':                 fk_code('ri_intention'),
        'ri_role':                      fk_code('ri_role'),
        'ri_cdt_details':               fk_code('ri_cdt_details'),
        'ri_types_of_targeted_therapy': fk_code('ri_types_of_targeted_therapy'),
        'ri_target_therapy_others':     patient.ri_types_of_targeted_therapy_others or '',
        'ri_other_treatment_name':      patient.ri_other_treatment_name or '',
    }

    # Fetch normalized relational records for pre-populating treatment tables
    prior_treatments = patient.treatments_prior.all()
    ri_treatments = patient.treatments_at_ri.all()

    existing_prior = {tx.treatment_modality.code: tx for tx in prior_treatments if tx.treatment_modality}
    existing_ri = {tx.treatment_modality.code: tx for tx in ri_treatments if tx.treatment_modality}

    others_prior = [tx for tx in prior_treatments if tx.treatment_modality and tx.treatment_modality.code == 'other']
    others_ri = [tx for tx in ri_treatments if tx.treatment_modality and tx.treatment_modality.code == 'other']

    return render(request, 'dashboard/treatment_details.html', {
        'patient':   patient,
        'form_data': form_data,
        'existing_prior': existing_prior,
        'existing_ri': existing_ri,
        'others_prior': others_prior,
        'others_ri': others_ri,
        'ceod_options':             ClinicalExtentOfDisease.objects.all(),
        'staging_options':          StagingSystem.objects.all(),
        'treatment_type_options':   TreatmentAllopathicType.objects.all(),
        'intention_options':        TreatmentIntention.objects.all(),
        'role_options':             TreatmentRole.objects.all(),
        'cdt_options':              CDTDetails.objects.all(),
        'targeted_therapy_options': TargetedTherapyType.objects.all(),
        'ecog_options':             ECOGStatus.objects.all(),
    })


@require_http_methods(["GET"])
@login_required
def icdo_options_api(request):
    """
    Returns filtered ICDO options based on search query (case-insensitive).
    
    Query Parameters:
      - type: 'topography' or 'morphology'
      - search: search string (filters by code OR description)
    
    Response:
      JSON with list of options:
        For Topography: {code, description, icd10}
        For Morphology: {code, description}
    """
    search = request.GET.get('search', '').strip()
    icdo_type = request.GET.get('type', 'topography').lower()
    
    # Determine model based on type
    if icdo_type == 'topography':
        model = ICDOTopography
    else:  # morphology
        model = ICDOMorphology
    
    # Filter options: case-insensitive search in code OR description
    if search:
        from django.db.models import Q
        query = Q(icdo_code__icontains=search) | Q(description__icontains=search)
        options = model.objects.filter(query).order_by('icdo_code')[:100]
    else:
        options = model.objects.all().order_by('icdo_code')[:100]
    
    # Build response
    result = []
    for opt in options:
        item = {
            'code': opt.icdo_code,
            'description': opt.description if hasattr(opt, 'description') else ''
        }
        # Add ICD-10 code if available (only for topography)
        if icdo_type == 'topography' and hasattr(opt, 'icd10_code'):
            item['icd10'] = opt.icd10_code if opt.icd10_code else ''
        result.append(item)
    
    return JsonResponse({'options': result})