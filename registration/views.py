import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from ICMR_HIS_NEW.decorators import hide_ids_in_url
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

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
    Habits,
    HabitOptions,
    CoMorbidities,
    CoMorbiditieOptions,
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
    UniqueIdentificationType,
)

from .models import (
    PatientCoreForm,
    DemographicRegistrationForm,
    PatientProblem,
    ClinicalRegistrationForm,
    LabsRegistrationForm,
    TreatmentRegistrationForm,
    FollowUpRegistrationForm,
)

from core_from.models import PatientCoreForm, PatientIdentification
from .models import PatientHabit, PatientCoMorbidity


# ─── HELPERS ─────────────────────────────────────────────────────────────────

def get_lookup(LookupModel, code):
    """
    Given a lookup model and the HTML form value (code string), return the
    corresponding master-table instance, or None if the code is blank/missing.
    """
    if not code or not str(code).strip():
        return None
    try:
        return LookupModel.objects.get(code=str(code).strip())
    except LookupModel.DoesNotExist:
        return None


def clean_value(value):
    return value if value and str(value).strip() else None


def clean_date(date_str):
    if not date_str:
        return None
    from datetime import datetime
    for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"]:
        try:
            return datetime.strptime(str(date_str).strip(), fmt).date()
        except ValueError:
            continue
    return None


def clean_int(int_str):
    try:
        return int(int_str) if int_str and str(int_str).strip() else None
    except (ValueError, TypeError):
        return None


def clean_decimal(val):
    from decimal import Decimal, InvalidOperation
    try:
        return Decimal(str(val).strip()) if val and str(val).strip() else None
    except (InvalidOperation, TypeError):
        return None


# ─── SHARED HELPERS ───────────────────────────────────────────────────────────

def _resolve_core_form(request, session):
    """
    Always returns a valid PatientCoreForm, creating one if needed.
    Persists the pk back into `session` so the caller can save it.
    """
    from django.utils import timezone
    core_form_id = session.get("core_form_id")
    core_form = None

    if core_form_id:
        try:
            core_form = PatientCoreForm.objects.get(pk=core_form_id)
        except PatientCoreForm.DoesNotExist:
            core_form = None

    if core_form is None:
        user_display_name = request.user.get_full_name() or request.user.username
        from dashboard.utils.hbcr import generate_hbcr_no
        core_form = PatientCoreForm.objects.create(
            submitted_by=request.user,
            created_by=request.user,
            updated_by=request.user,
            name_of_person_completing_form=user_display_name,
            signature=user_display_name,
            date_of_completion_of_this_form=timezone.localdate(),
            hbcr_no=generate_hbcr_no()
        )
        session["core_form_id"] = core_form.pk

    return core_form


def _resolve_section(SessionModel, session_key, session, core_form):
    """
    Resolves a section form object using ONLY the current session.

    - Session holds an ID  → load that exact record (user is editing this session's data).
    - No session ID        → return a fresh unsaved instance (new registration or
                             session expired/refreshed — always starts a new record).

    Intentionally does NOT fall back to querying by core_form, so that a page
    refresh or navigation away (which clears the session) always starts fresh
    rather than silently overwriting a previous registration's data.
    """
    obj_id = session.get(session_key)

    if obj_id:
        try:
            return SessionModel.objects.get(pk=obj_id)
        except SessionModel.DoesNotExist:
            pass  # record deleted mid-session — fall through to new instance

    # Fallback to existing related object on core_form if it exists to avoid UniqueViolation/IntegrityError
    if core_form:
        existing = SessionModel.objects.filter(core_form=core_form).first()
        if existing:
            return existing

    return SessionModel()  # fresh unsaved instance — new record on save


# ─── REGISTRATION VIEW ────────────────────────────────────────────────────────

@login_required
def registration_view(request):
    is_doctor = request.user.role_code == "doctor"
    is_resident = request.user.role_code == "resident"

    if not (is_doctor or is_resident):
        if request.user.role_code == "admin" or request.user.is_superuser:
            messages.error(request, "Access Denied: Admins do not have access to registration.")
            return redirect("dashboard:admin_home")
        messages.error(request, "Access Denied: You do not have permission to access registration.")
        return redirect("core_from:user_home")

    # ── Always start a fresh registration on every page load ─────────────────
    # Django sessions survive navigation away and back, so the session may
    # still hold IDs from a previous registration. Wiping it here guarantees:
    #   - refresh          → new registration
    #   - navigate away and return → new registration
    # Mid-flow section POSTs are unaffected — they hit their own endpoints
    # and carry the in-progress session with them.
    request.session.pop("registration_session", None)

    session = {}
    request.session["registration_session"] = session
    request.session.modified = True

    context = {
        "core_form_id": None,
        "gender_options":                   Gender.objects.all().order_by("id"),
        "maritalstatus_options":            MaritalStatus.objects.all().order_by("id"),
        "hbsag_options":                    RHBsAg.objects.all().order_by("id"),
        "antihcv_options":                  RAntiHCV.objects.all().order_by("id"),
        "hiv_options":                      RHIV.objects.all().order_by("id"),
        "status_options":                   RStatus.objects.all().order_by("id"),
        "laterality_options":               Laterality.objects.all().order_by("id"),
        "laterality_paired_options":        LateralityPairedSite.objects.all().order_by("id"),
        "clinical_stage_options":           RClinicalStage.objects.all().order_by("id"),
        "imdc_risk_score_options":          RIMDCRiskScore.objects.all().order_by("id"),
        "treatment_main_options":           RTreatmentMain.objects.all().order_by("id"),
        "treatment_sub_options":            RTreatmentSub.objects.all().order_by("id"),
        "clinical_trail_options":           RClinicalTrail.objects.all().order_by("id"),
        "ecog_status_options":              ECOGStatus.objects.all().order_by("id"),
        "differential_grade_options":       RDifferentiationGrade.objects.all().order_by("id"),
        "lymphovascular_invasion_options":  RLymphovascularInvasion.objects.all().order_by("id"),
        "perineural_invasion_options":      RPerineuralInvasion.objects.all().order_by("id"),
        "surgical_margins_options":         RSurgicalMargins.objects.all().order_by("id"),
        "msi_status_options":               RMSIStatus.objects.all().order_by("id"),
        "her2_status_options":              RHER2Status.objects.all().order_by("id"),
        "egfr_mutation_options":            REGFRMutation.objects.all().order_by("id"),
        "alk_fusion_options":               RALKFusion.objects.all().order_by("id"),
        "ros1_fusion_options":              RROS1Fusion.objects.all().order_by("id"),
        "kras_mutation_options":            RKRASMutation.objects.all().order_by("id"),
        "braf_mutation_options":            RBRAFMutation.objects.all().order_by("id"),
        "primary_imaging_modality_options": RPrimaryImagingModality.objects.all().order_by("id"),
        "surgery_performed_options":        RSurgeryPerformed.objects.all().order_by("id"),
        "surgical_intent_options":          RSurgicalIntent.objects.all().order_by("id"),
        "lymph_node_dissection_options":    RLymphNodeDissection.objects.all().order_by("id"),
        "radiation_given_options":          RRadiationGiven.objects.all().order_by("id"),
        "radiation_technique_options":      RRadiationTechnique.objects.all().order_by("id"),
        "line_of_therapy_options":          RLineofTherapy.objects.all().order_by("id"),
        "ici_agent_options":                RICIAgent.objects.all().order_by("id"),
        "ici_frequency_options":            RICIFrequency.objects.all().order_by("id"),
        "followup_frequency_options":       RFollowUpFrequency.objects.all().order_by("id"),
        "informed_consent_obtained_options":RInformedConsentObtained.objects.all().order_by("id"),
        "palliative_care_referral_options": RPalliativeCareReferral.objects.all().order_by("id"),
        "session_data": json.dumps(request.session.get("registration_session", {})),
    }
    return render(request, "registration/registration.html", context)



# ─── SECTION 1 — DEMOGRAPHICS ────────────────────────────────────────────────

@login_required
@require_http_methods(["POST"])
def save_section1(request):
    is_doctor = request.user.role_code == "doctor"
    is_resident = request.user.role_code == "resident"

    if not (is_doctor or is_resident):
        return JsonResponse({"success": False, "error": "Access Denied: You do not have permission to access registration."}, status=403)

    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({"success": False, "error": "Invalid JSON payload."}, status=400)

    session = request.session.get("registration_session", {})
    core_form = _resolve_core_form(request, session)

    # ── Resolve demographics record — works even if user skipped here first ──
    obj = _resolve_section(DemographicRegistrationForm, "demographics_id", session, core_form)
    obj.core_form = core_form
    if not obj.created_by:
        obj.created_by = request.user
    obj.updated_by = request.user
    core_form.updated_by = request.user

    obj.institute           = clean_value(data.get("r_institute"))
    obj.mdt_case_no         = clean_value(data.get("r_mdt"))
    obj.hospital_reg_no     = clean_value(data.get("r_reg_no"))
    fname = clean_value(data.get("r_fname"))
    mname = clean_value(data.get("r_mname"))
    lname = clean_value(data.get("r_lname"))
    fullname_parts = [part for part in [fname, mname, lname] if part]
    fullname = " ".join(fullname_parts) if fullname_parts else None

    obj.first_name          = fname
    obj.middle_name         = mname
    obj.last_name           = lname
    obj.patient_fullname    = fullname
    obj.dob                 = clean_date(data.get("r_dob"))
    obj.age                 = clean_int(data.get("r_age"))
    obj.sex                 = get_lookup(Gender, data.get("sex"))
    obj.marital_status      = get_lookup(MaritalStatus, data.get("r_marital"))
    obj.marital_status_others = clean_value(data.get("r_marital_others"))
    obj.height_cm           = clean_decimal(data.get("r_height"))
    obj.weight_kg           = clean_decimal(data.get("r_weight"))
    obj.bsa                 = clean_decimal(data.get("r_bsa"))
    obj.phone_1             = clean_value(data.get("r_phone1"))
    obj.phone_2             = clean_value(data.get("r_phone2"))
    obj.relation_contact    = clean_value(data.get("r_relation"))
    obj.address             = clean_value(data.get("r_address"))
    obj.occupation          = clean_value(data.get("r_occupation"))

    obj.smoking_pack_years      = clean_value(data.get("r_smoking_py"))
    obj.family_history_cancer   = clean_value(data.get("r_family_hx_ca"))
    obj.allergies               = clean_value(data.get("r_allergies"))
    obj.medications             = clean_value(data.get("r_medications"))
    obj.hbsag                   = get_lookup(RHBsAg, data.get("r_hbsag"))
    obj.anti_hcv                = get_lookup(RAntiHCV, data.get("r_hcv"))
    obj.hiv                     = get_lookup(RHIV, data.get("r_hiv"))

    core_form.ri_name           = clean_value(data.get("r_institute"))
    core_form.hospital_reg      = clean_value(data.get("r_reg_no"))
    core_form.mtdc_registration_number = clean_value(data.get("r_mdt"))
    core_form.first_name        = fname
    core_form.middle_name       = mname
    core_form.last_name         = lname
    core_form.full_name         = fullname
    core_form.age               = clean_int(data.get("r_age"))
    core_form.dob               = clean_date(data.get("r_dob"))
    core_form.Gender            = get_lookup(Gender, data.get("sex"))
    core_form.marital_status    = get_lookup(MaritalStatus, data.get("r_marital"))
    core_form.marital_status_others = clean_value(data.get("r_marital_others"))
    core_form.height_cm         = clean_decimal(data.get("r_height"))
    core_form.weight_kg         = clean_decimal(data.get("r_weight"))
    core_form.mobile_no_1       = clean_value(data.get("r_phone1"))
    core_form.mobile_no_2       = clean_value(data.get("r_phone2"))
    core_form.is_complete       = True
    try:
        core_form.save()
        obj.save()
        
        # Save Aadhaar to PatientIdentification
        aadhaar_no = clean_value(data.get("r_aadhaar"))
        PatientIdentification.objects.filter(patient=core_form, id_type__code="aadhaar").delete()
        if aadhaar_no:
            id_type = UniqueIdentificationType.objects.filter(code="aadhaar").first()
            if id_type:
                PatientIdentification.objects.create(
                    patient=core_form,
                    id_type=id_type,
                    id_number=aadhaar_no
                )
        
        # Save habits & comorbidities to one-to-many tables
        PatientHabit.objects.filter(demographics=obj).delete()
        PatientCoMorbidity.objects.filter(demographics=obj).delete()
        habit_mappings = [
            ("smoking", "smoking"),
            ("smokeless", "smokeless"),
            ("betel_nut_wit_tobacco", "betel_nut_with_tobacco"),
            ("betel_nut_without_tobacco", "betel_nut_without_tobacco"),
            ("alcohol_use", "alcohol_use"),
        ]
        for master_code, html_name in habit_mappings:
            option_code = data.get(html_name)
            if option_code:
                habit_obj = Habits.objects.filter(code=master_code).first()
                option_obj = HabitOptions.objects.filter(code=option_code).first()
                
                # Duration
                duration_str = data.get(f"{html_name}_duration_months")
                duration = None
                if duration_str:
                    try:
                        duration = int(duration_str)
                    except (ValueError, TypeError):
                        duration = None
                
                if habit_obj and option_obj:
                    PatientHabit.objects.create(
                        demographics=obj,
                        habit=habit_obj,
                        habit_option=option_obj,
                        duration_months=duration
                    )
                    
        # Save comorbidities specify
        obj.comorbidities_others_specify = clean_value(data.get("comorbidities_others_specify"))
        obj.save()

        # Comorbidities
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
        for master_code, html_name in comorbidity_mappings:
            option_code = data.get(html_name)
            if option_code:
                comorb_obj = CoMorbidities.objects.filter(code=master_code).first()
                option_obj = CoMorbiditieOptions.objects.filter(code=option_code).first()
                
                # Duration
                duration_str = data.get(f"{html_name}_duration_months")
                duration = None
                if duration_str:
                    try:
                        duration = int(duration_str)
                    except (ValueError, TypeError):
                        duration = None
                        
                if comorb_obj and option_obj:
                    PatientCoMorbidity.objects.create(
                        demographics=obj,
                        co_morbidity=comorb_obj,
                        co_morbidity_option=option_obj,
                        duration_months=duration
                    )

    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)

    # ── Problems (delete-and-recreate only when payload includes them) ────────
    problems_raw = data.get("r_problems", [])
    if isinstance(problems_raw, str):
        try:
            problems_raw = json.loads(problems_raw)
        except (json.JSONDecodeError, ValueError):
            problems_raw = []

    if problems_raw:
        obj.problems.all().delete()
        for p in problems_raw:
            name = clean_value(p.get("name"))
            if name:
                PatientProblem.objects.create(
                    demographics=obj,
                    added_by=request.user,
                    name=name,
                    status=clean_value(p.get("status")) or "",
                    date=clean_date(p.get("date")),
                    note=clean_value(p.get("note")) or "",
                )

    session["demographics_id"] = obj.pk
    request.session["registration_session"] = session
    request.session.modified = True

    return JsonResponse({"success": True, "demographics_id": obj.pk})


# ─── SECTION 2 — CLINICAL DETAILS ────────────────────────────────────────────

@login_required
@require_http_methods(["POST"])
def save_section2(request):
    is_doctor = request.user.role_code == "doctor"
    is_resident = request.user.role_code == "resident"

    if not (is_doctor or is_resident):
        return JsonResponse({"success": False, "error": "Access Denied: You do not have permission to access registration."}, status=403)

    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({"success": False, "error": "Invalid JSON payload."}, status=400)

    session = request.session.get("registration_session", {})
    core_form = _resolve_core_form(request, session)

    obj = _resolve_section(ClinicalRegistrationForm, "clinical_id", session, core_form)
    obj.core_form = core_form
    if not obj.created_by:
        obj.created_by = request.user
    obj.updated_by = request.user
    core_form.updated_by = request.user

    obj.clinical_summary            = clean_value(data.get("r_cs_combined"))
    obj.primary_diagnosis           = clean_value(data.get("r_diagnosis"))
    obj.primary_organ               = clean_value(data.get("r_organ"))
    obj.date_of_diagnosis           = clean_date(data.get("r_dt_diagnosis"))
    obj.laterality                  = get_lookup(Laterality, data.get("r_laterality"))
    obj.if_laterality_is_paired_site = get_lookup(LateralityPairedSite, data.get("r_laterality_paired"))
    obj.clinical_stage              = get_lookup(RClinicalStage, data.get("r_clin_stage"))
    obj.pathological_stage          = clean_value(data.get("r_path_stage"))
    t_cat = clean_value(data.get("r_t_cat")) or ""
    n_cat = clean_value(data.get("r_n_cat")) or ""
    m_cat = clean_value(data.get("r_m_cat")) or ""

    obj.t_category                  = t_cat
    obj.n_category                  = n_cat
    obj.m_category                  = m_cat
    obj.tnm                         = f"{t_cat}{n_cat}{m_cat}"
    obj.ecog_ps                     = get_lookup(ECOGStatus, data.get("ecog"))
    obj.metastatic_sites            = clean_value(data.get("r_mets"))
    obj.imdc_risk                   = get_lookup(RIMDCRiskScore, data.get("r_imdc"))
    obj.mdt_date                    = clean_date(data.get("r_mdt_date"))
    obj.mdt_recommendation          = clean_value(data.get("r_mdt_recommendation"))
    obj.mdt_notes                   = clean_value(data.get("r_mdt_notes"))
    obj.treatment_intent_main       = get_lookup(RTreatmentMain, data.get("intent_main"))
    obj.treatment_intent_if_curative= get_lookup(RTreatmentSub, data.get("intent_sub"))
    obj.clinical_trial_eligibility  = get_lookup(RClinicalTrail, data.get("trial"))
    obj.trial_name                  = clean_value(data.get("r_trial_name"))

    core_form.primary_site_description = clean_value(data.get("r_organ"))
    core_form.pathology_slide_no       = clean_value(data.get("r_path_stage"))
    core_form.tnm_t                    = t_cat
    core_form.tnm_n                    = n_cat
    core_form.tnm_m                    = m_cat
    core_form.tnm                      = f"{t_cat},{n_cat},{m_cat}"
    core_form.laterality               = obj.laterality
    core_form.if_laterality_is_paired_site = obj.if_laterality_is_paired_site
    core_form.ecog_status              = obj.ecog_ps
    core_form.is_complete       = True

    try:
        core_form.save()
        obj.save()
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)

    session["clinical_id"] = obj.pk
    request.session["registration_session"] = session
    request.session.modified = True

    return JsonResponse({"success": True, "clinical_id": obj.pk})


# ─── SECTION 3 — LABS & ONCOPATHOLOGY ────────────────────────────────────────

@login_required
@require_http_methods(["POST"])
def save_section3(request):
    is_doctor = request.user.role_code == "doctor"
    is_resident = request.user.role_code == "resident"

    if not (is_doctor or is_resident):
        return JsonResponse({"success": False, "error": "Access Denied: You do not have permission to access registration."}, status=403)

    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({"success": False, "error": "Invalid JSON payload."}, status=400)

    session = request.session.get("registration_session", {})
    core_form = _resolve_core_form(request, session)

    obj = _resolve_section(LabsRegistrationForm, "labs_id", session, core_form)
    obj.core_form = core_form
    if not obj.created_by:
        obj.created_by = request.user
    obj.updated_by = request.user
    core_form.updated_by = request.user

    # ── Haematology ──────────────────────────────────────────────────────────
    obj.hb              = clean_decimal(data.get("r_hb"))
    obj.tlc             = clean_decimal(data.get("r_tlc"))
    obj.anc             = clean_decimal(data.get("r_anc"))
    obj.nlr             = clean_decimal(data.get("r_nlr"))
    obj.platelet        = clean_decimal(data.get("r_platelet"))
    obj.plr             = clean_decimal(data.get("r_plr"))
    obj.mcv             = clean_decimal(data.get("r_mcv"))
    obj.pt_inr          = clean_decimal(data.get("r_inr"))

    # ── Biochemistry ─────────────────────────────────────────────────────────
    obj.albumin         = clean_decimal(data.get("r_albumin"))
    obj.globulin        = clean_decimal(data.get("r_globulin"))
    obj.ldh             = clean_decimal(data.get("r_ldh"))
    obj.crp             = clean_decimal(data.get("r_crp"))
    obj.creatinine      = clean_decimal(data.get("r_creatinine"))
    obj.egfr            = clean_decimal(data.get("r_egfr_lab"))
    obj.alt             = clean_decimal(data.get("r_alt"))
    obj.ast             = clean_decimal(data.get("r_ast"))
    obj.bilirubin_total = clean_decimal(data.get("r_bilirubin"))
    obj.alp             = clean_decimal(data.get("r_alp"))
    obj.uric_acid       = clean_decimal(data.get("r_uric"))
    obj.calcium         = clean_decimal(data.get("r_calcium"))
    obj.sodium          = clean_decimal(data.get("r_sodium"))
    obj.potassium       = clean_decimal(data.get("r_potassium"))
    obj.tsh             = clean_decimal(data.get("r_tsh_base"))
    obj.hba1c           = clean_decimal(data.get("r_hba1c"))

    # ── Tumour Markers ───────────────────────────────────────────────────────
    obj.cea             = clean_decimal(data.get("r_cea"))
    obj.ca_19_9         = clean_decimal(data.get("r_ca199"))
    obj.ca_125          = clean_decimal(data.get("r_ca125"))
    obj.afp             = clean_decimal(data.get("r_afp"))
    obj.psa             = clean_decimal(data.get("r_psa"))
    obj.ca_15_3         = clean_decimal(data.get("r_ca153"))
    obj.beta_hcg        = clean_decimal(data.get("r_bhcg"))
    obj.calcitonin      = clean_decimal(data.get("r_calcitonin"))

    # ── Oncopathology ────────────────────────────────────────────────────────
    obj.histology       = clean_value(data.get("r_histology"))
    obj.grade           = get_lookup(RDifferentiationGrade, data.get("r_grade"))
    obj.biopsy_site     = clean_value(data.get("r_biopsy_site"))
    obj.biopsy_date     = clean_date(data.get("r_biopsy_date"))
    obj.tumour_size     = clean_value(data.get("r_tumour_size"))
    obj.lvi             = get_lookup(RLymphovascularInvasion, data.get("r_lvi"))
    obj.pni             = get_lookup(RPerineuralInvasion, data.get("r_pni"))
    obj.surgical_margins= get_lookup(RSurgicalMargins, data.get("r_margins"))
    obj.ki67            = clean_value(data.get("r_ki67"))
    obj.ihc_profile     = clean_value(data.get("r_ihc_profile"))

    # ── Molecular / Biomarkers ───────────────────────────────────────────────
    obj.msi_status      = get_lookup(RMSIStatus, data.get("r_msi"))
    obj.pdl1            = clean_value(data.get("r_pdl1"))
    obj.tmb             = clean_value(data.get("r_tmb"))
    obj.her2_status     = get_lookup(RHER2Status, data.get("r_her2"))
    obj.egfr_mutation   = get_lookup(REGFRMutation, data.get("r_egfr"))
    obj.alk_fusion      = get_lookup(RALKFusion, data.get("r_alk"))
    obj.ros1_fusion     = get_lookup(RROS1Fusion, data.get("r_ros1"))
    obj.kras_mutation   = get_lookup(RKRASMutation, data.get("r_kras_status"))
    obj.braf_mutation   = get_lookup(RBRAFMutation, data.get("r_braf"))
    obj.molecular_profile = clean_value(data.get("r_mol_profile"))

    # ── Imaging ──────────────────────────────────────────────────────────────
    obj.primary_imaging = get_lookup(RPrimaryImagingModality, data.get("r_primary_imaging"))
    obj.imaging_date    = clean_date(data.get("r_imaging_date"))
    obj.imaging_summary = clean_value(data.get("r_imaging_summary"))

    core_form.is_complete       = True

    try:
        core_form.save()
        obj.save()
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)

    session["labs_id"] = obj.pk
    request.session["registration_session"] = session
    request.session.modified = True

    return JsonResponse({"success": True, "labs_id": obj.pk})


# ─── SECTION 4 — TREATMENT ───────────────────────────────────────────────────

@login_required
@require_http_methods(["POST"])
def save_section4(request):
    is_doctor = request.user.role_code == "doctor"
    is_resident = request.user.role_code == "resident"

    if not (is_doctor or is_resident):
        return JsonResponse({"success": False, "error": "Access Denied: You do not have permission to access registration."}, status=403)

    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({"success": False, "error": "Invalid JSON payload."}, status=400)

    session = request.session.get("registration_session", {})
    core_form = _resolve_core_form(request, session)

    obj = _resolve_section(TreatmentRegistrationForm, "treatment_id", session, core_form)
    obj.core_form = core_form
    if not obj.created_by:
        obj.created_by = request.user
    obj.updated_by = request.user
    core_form.updated_by = request.user

    # ── Surgery ──────────────────────────────────────────────────────────────
    obj.surgery                 = get_lookup(RSurgeryPerformed, data.get("surgery"))
    obj.surgical_procedure      = clean_value(data.get("r_surg_procedure"))
    obj.date_surgery            = clean_date(data.get("r_dt_surgery"))
    obj.surgical_intent         = get_lookup(RSurgicalIntent, data.get("r_surg_intent"))
    obj.lymph_node_dissection   = get_lookup(RLymphNodeDissection, data.get("r_lnd"))
    obj.nodes_removed_positive  = clean_value(data.get("r_nodes"))
    obj.surgery_notes           = clean_value(data.get("r_surgery_details"))
    obj.surgical_complications  = clean_value(data.get("r_surg_comp"))
    obj.hospital_stay_days      = clean_int(data.get("r_surg_stay"))

    # ── Radiation ────────────────────────────────────────────────────────────
    obj.radiation_given         = get_lookup(RRadiationGiven, data.get("rad"))
    obj.rad_technique           = get_lookup(RRadiationTechnique, data.get("r_rad_technique"))
    obj.rad_site                = clean_value(data.get("r_rad_site"))
    obj.rad_dose_gy             = clean_decimal(data.get("r_rad_dose"))
    obj.rad_fractions           = clean_int(data.get("r_rad_fractions"))
    obj.rad_dose_per_fraction   = clean_decimal(data.get("r_rad_dpf"))
    obj.date_rt_start           = clean_date(data.get("r_dt_rt_start"))
    obj.date_rt_end             = clean_date(data.get("r_dt_rt_end"))
    obj.rad_concurrent_therapy  = clean_value(data.get("r_rad_concurrent"))
    obj.radiation_notes         = clean_value(data.get("r_radiation"))

    # ── Chemotherapy ─────────────────────────────────────────────────────────
    obj.line_of_therapy         = get_lookup(RLineofTherapy, data.get("r_line_rx"))
    obj.primary_regimen         = clean_value(data.get("r_non_ici_agent"))
    obj.planned_cycles          = clean_value(data.get("r_planned_cycles"))
    obj.date_chemo_start        = clean_date(data.get("r_dt_chemo_start"))
    obj.chemo_dose_schedule     = clean_value(data.get("r_non_ici_dose"))

    # ── ICI / Immunotherapy ──────────────────────────────────────────────────
    obj.ici_agent               = get_lookup(RICIAgent, data.get("r_ici_used"))
    obj.ici_dose                = clean_value(data.get("r_dose"))
    obj.ici_frequency           = get_lookup(RICIFrequency, data.get("r_freq"))
    obj.ici_combination         = clean_value(data.get("r_ici_combo"))
    obj.date_ici_start          = clean_date(data.get("r_dt_ici_start"))

    # ── Targeted Therapy ─────────────────────────────────────────────────────
    obj.targeted_agent          = clean_value(data.get("r_targeted_agent"))
    obj.targeted_dose_schedule  = clean_value(data.get("r_targeted_dose"))
    obj.targeted_biomarker      = clean_value(data.get("r_targeted_biomarker"))

    # ── General ──────────────────────────────────────────────────────────────
    obj.full_regimen_details    = clean_value(data.get("r_non_ici_details"))
    obj.prior_treatment_history = clean_value(data.get("r_chemo_prior"))

    core_form.is_complete       = True

    try:
        core_form.save()
        obj.save()
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)

    session["treatment_id"] = obj.pk
    request.session["registration_session"] = session
    request.session.modified = True

    return JsonResponse({"success": True, "treatment_id": obj.pk})


# ─── SECTION 5 — FOLLOW-UP & FINAL SUBMIT ────────────────────────────────────

@login_required
@require_http_methods(["POST"])
def save_section5(request):
    is_doctor = request.user.role_code == "doctor"
    is_resident = request.user.role_code == "resident"

    if not (is_doctor or is_resident):
        return JsonResponse({"success": False, "error": "Access Denied: You do not have permission to access registration."}, status=403)

    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({"success": False, "error": "Invalid JSON payload."}, status=400)

    session = request.session.get("registration_session", {})
    core_form = _resolve_core_form(request, session)

    obj = _resolve_section(FollowUpRegistrationForm, "followup_id", session, core_form)
    obj.core_form = core_form
    if not obj.created_by:
        obj.created_by = request.user
    obj.updated_by = request.user
    core_form.updated_by = request.user

    obj.date_first_followup = clean_date(data.get("r_dt_first_fu"))
    obj.followup_frequency  = get_lookup(RFollowUpFrequency, data.get("r_fu_frequency"))
    obj.reassessment_plan   = clean_value(data.get("r_reassessment"))
    obj.registration_summary= clean_value(data.get("r_summary"))
    obj.informed_consent    = get_lookup(RInformedConsentObtained, data.get("consent"))
    obj.palliative_referral = get_lookup(RPalliativeCareReferral, data.get("pallref"))
    obj.counselling_notes   = clean_value(data.get("r_counselling"))

    core_form.is_complete       = True

    try:
        core_form.save()
        obj.save()
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=500)

    all_ids = {
        "core_form_id":     core_form.pk,
        "demographics_id":  session.get("demographics_id"),
        "clinical_id":      session.get("clinical_id"),
        "labs_id":          session.get("labs_id"),
        "treatment_id":     session.get("treatment_id"),
        "followup_id":      obj.pk,
    }

    # Do not pop session here so save_clinical_documents can access the clinical_id
    # session will be cleared on the next registration/edit initialization.
    pass

    return JsonResponse({
        "success": True,
        "followup_id": obj.pk,
        "all_ids": all_ids,
        "message": "Registration completed successfully.",
    })


# ─── SECTION 2b — CLINICAL DOCUMENT UPLOAD ───────────────────────────────────

@login_required
@require_http_methods(["POST"])
def save_clinical_documents(request):
    is_doctor = request.user.role_code == "doctor"
    is_resident = request.user.role_code == "resident"

    if not (is_doctor or is_resident):
        return JsonResponse({"success": False, "error": "Access Denied: You do not have permission to access registration."}, status=403)

    session = request.session.get("registration_session", {})

    # ── Resolve clinical record from session only ─────────────────────────────
    # If clinical_id is not in the session (expired / refreshed), we refuse
    # rather than silently attaching documents to an old registration.
    clinical_obj = None
    clinical_id = session.get("clinical_id")

    if clinical_id:
        try:
            clinical_obj = ClinicalRegistrationForm.objects.get(pk=clinical_id)
        except ClinicalRegistrationForm.DoesNotExist:
            clinical_obj = None

    if clinical_obj is None:
        return JsonResponse(
            {
                "success": False,
                "error": (
                    "No clinical record found in the current session. "
                    "Please save the Clinical Details section (section 2) before uploading documents."
                ),
            },
            status=400,
        )

    from .models import ClinicalDocument
    valid_doc_types = {"pathology", "molecular", "imaging", "other"}
    saved_count = 0

    for doc_type in valid_doc_types:
        files = request.FILES.getlist(doc_type)
        if files:
            # Soft-delete previous active documents of this doc_type
            ClinicalDocument.objects.filter(
                clinical_form=clinical_obj,
                doc_type=doc_type,
                is_active=True
            ).update(is_active=False)

        for f in files:
            ClinicalDocument.objects.create(
                clinical_form=clinical_obj,
                uploaded_by=request.user,
                doc_type=doc_type,
                file=f,
                original_filename=f.name,
            )
            saved_count += 1

    if clinical_obj.core_form:
        clinical_obj.core_form.updated_by = request.user
        clinical_obj.core_form.save()

    return JsonResponse({"success": True, "count": saved_count})


# @login_required
# def edit_registration(request, patient_id):
#     from django.shortcuts import get_object_or_404, redirect, render
#     from django.contrib import messages

#     is_admin = request.user.role_code == "admin" or request.user.is_superuser
#     is_doctor = request.user.role_code == "doctor"
#     is_resident = request.user.role_code == "resident"
#     is_receptionist = request.user.role_code == "receptionist"

#     if not (is_admin or is_doctor or is_receptionist or is_resident):
#         messages.error(request, "Access denied.")
#         return redirect("core_from:user_home")

#     referrer = request.GET.get('from', request.GET.get('referrer', 'doctor'))
#     patient = get_object_or_404(PatientCoreForm, id=patient_id)

#     # Fetch registration records associated with this patient
#     demographics = getattr(patient, 'demographics', None)
#     clinical = getattr(patient, 'clinical', None)
#     labs = getattr(patient, 'labs', None)
#     treatment = getattr(patient, 'treatment', None)
#     followup = getattr(patient, 'followup', None)

#     # Set up session
#     registration_session = {
#         "core_form_id": patient.id,
#     }
#     if demographics:
#         registration_session["demographics_id"] = demographics.pk
#     if clinical:
#         registration_session["clinical_id"] = clinical.pk
#     if labs:
#         registration_session["labs_id"] = labs.pk
#     if treatment:
#         registration_session["treatment_id"] = treatment.pk
#     if followup:
#         registration_session["followup_id"] = followup.pk

#     request.session["registration_session"] = registration_session
#     request.session.modified = True

#     prefill_data = {}

#     def fmt_date(d):
#         return d.strftime("%Y-%m-%d") if d else ""

#     def fmt_num(n):
#         return float(n) if n is not None else ""

#     def fmt_code(obj):
#         return obj.code if obj else ""

#     # --- Section 1: Demographics ---
#     if demographics:
#         prefill_data["r_institute"] = demographics.institute or ""
#         prefill_data["r_mdt"] = demographics.mdt_case_no or ""
#         prefill_data["r_reg_no"] = demographics.hospital_reg_no or ""
#         prefill_data["r_fname"] = demographics.first_name or ""
#         prefill_data["r_mname"] = demographics.middle_name or ""
#         prefill_data["r_lname"] = demographics.last_name or ""
#         prefill_data["r_dob"] = fmt_date(demographics.dob)
#         prefill_data["r_age"] = demographics.age if demographics.age is not None else ""
#         prefill_data["sex"] = fmt_code(demographics.sex)
#         prefill_data["r_marital"] = fmt_code(demographics.marital_status)
#         prefill_data["r_marital_others"] = demographics.marital_status_others or ""
#         prefill_data["r_height"] = fmt_num(demographics.height_cm)
#         prefill_data["r_weight"] = fmt_num(demographics.weight_kg)
#         prefill_data["r_bsa"] = fmt_num(demographics.bsa)
#         prefill_data["r_phone1"] = demographics.phone_1 or ""
#         prefill_data["r_phone2"] = demographics.phone_2 or ""
#         prefill_data["r_relation"] = demographics.relation_contact or ""
#         prefill_data["r_address"] = demographics.address or ""
#         prefill_data["r_occupation"] = demographics.occupation or ""
#         prefill_data["r_smoking_py"] = demographics.smoking_pack_years or ""
#         prefill_data["r_family_hx_ca"] = demographics.family_history_cancer or ""
#         prefill_data["r_allergies"] = demographics.allergies or ""
#         prefill_data["r_medications"] = demographics.medications or ""
#         prefill_data["r_hbsag"] = fmt_code(demographics.hbsag)
#         prefill_data["r_hcv"] = fmt_code(demographics.anti_hcv)
#         prefill_data["r_hiv"] = fmt_code(demographics.hiv)
#         prefill_data["comorbidities_others_specify"] = demographics.comorbidities_others_specify or ""

#         # Aadhaar
#         aadhaar_id = PatientIdentification.objects.filter(patient=patient, id_type__code="aadhaar").first()
#         prefill_data["r_aadhaar"] = aadhaar_id.id_number if aadhaar_id else ""

#         # Habits
#         habit_mappings = [
#             ("smoking", "smoking"),
#             ("smokeless", "smokeless"),
#             ("betel_nut_wit_tobacco", "betel_nut_with_tobacco"),
#             ("betel_nut_without_tobacco", "betel_nut_without_tobacco"),
#             ("alcohol_use", "alcohol_use"),
#         ]
#         for master_code, html_name in habit_mappings:
#             ph = demographics.patient_habits.filter(habit__code=master_code).first()
#             if ph:
#                 prefill_data[html_name] = fmt_code(ph.habit_option)
#                 prefill_data[f"{html_name}_duration_months"] = ph.duration_months if ph.duration_months is not None else ""

#         # Comorbidities
#         comorbidity_mappings = [
#             ("tuberculosis", "tuberculosis"),
#             ("hypertension", "hypertension"),
#             ("diabetes", "diabetes"),
#             ("ischemic_heart_disease", "ischemic_heart_disease"),
#             ("bronchial_asthma_copd", "bronchial_asthma_copd"),
#             ("stroke", "stroke"),
#             ("depression", "depression"),
#             ("chronic_hepatitis_b", "chronic_hepatitis_b"),
#             ("chronic_hepatitis_c", "chronic_hepatitis_c"),
#             ("nafld", "nafld"),
#             ("chronic_kidney_diseases", "chronic_kidney_diseases"),
#             ("hiv_aids", "hiv_aids"),
#             ("hypothyroidism", "hypothyroidism"),
#             ("other", "comorbidities_others"),
#         ]
#         for master_code, html_name in comorbidity_mappings:
#             pc = demographics.patient_co_morbidities.filter(co_morbidity__code=master_code).first()
#             if pc:
#                 prefill_data[html_name] = fmt_code(pc.co_morbidity_option)
#                 prefill_data[f"{html_name}_duration_months"] = pc.duration_months if pc.duration_months is not None else ""

#     # --- Section 2: Clinical ---
#     if clinical:
#         prefill_data["r_cs_combined"] = clinical.clinical_summary or ""
#         prefill_data["r_diagnosis"] = clinical.primary_diagnosis or ""
#         prefill_data["r_organ"] = clinical.primary_organ or ""
#         prefill_data["r_dt_diagnosis"] = fmt_date(clinical.date_of_diagnosis)
#         prefill_data["r_laterality"] = fmt_code(clinical.laterality)
#         prefill_data["r_laterality_paired"] = fmt_code(clinical.if_laterality_is_paired_site)
#         prefill_data["r_clin_stage"] = fmt_code(clinical.clinical_stage)
#         prefill_data["r_path_stage"] = clinical.pathological_stage or ""
#         prefill_data["r_t_cat"] = clinical.t_category or ""
#         prefill_data["r_n_cat"] = clinical.n_category or ""
#         prefill_data["r_m_cat"] = clinical.m_category or ""
#         prefill_data["ecog"] = fmt_code(clinical.ecog_ps)
#         prefill_data["r_mets"] = clinical.metastatic_sites or ""
#         prefill_data["r_imdc"] = fmt_code(clinical.imdc_risk)
#         prefill_data["r_mdt_date"] = fmt_date(clinical.mdt_date)
#         prefill_data["r_mdt_recommendation"] = clinical.mdt_recommendation or ""
#         prefill_data["r_mdt_notes"] = clinical.mdt_notes or ""
#         prefill_data["intent_main"] = fmt_code(clinical.treatment_intent_main)
#         prefill_data["intent_sub"] = fmt_code(clinical.treatment_intent_if_curative)
#         prefill_data["trial"] = fmt_code(clinical.clinical_trial_eligibility)
#         prefill_data["r_trial_name"] = clinical.trial_name or ""

#     # --- Section 3: Labs & Pathology ---
#     if labs:
#         prefill_data["r_hb"] = fmt_num(labs.hb)
#         prefill_data["r_tlc"] = fmt_num(labs.tlc)
#         prefill_data["r_anc"] = fmt_num(labs.anc)
#         prefill_data["r_nlr"] = fmt_num(labs.nlr)
#         prefill_data["r_platelet"] = fmt_num(labs.platelet)
#         prefill_data["r_plr"] = fmt_num(labs.plr)
#         prefill_data["r_mcv"] = fmt_num(labs.mcv)
#         prefill_data["r_inr"] = fmt_num(labs.pt_inr)
#         prefill_data["r_albumin"] = fmt_num(labs.albumin)
#         prefill_data["r_globulin"] = fmt_num(labs.globulin)
#         prefill_data["r_ldh"] = fmt_num(labs.ldh)
#         prefill_data["r_crp"] = fmt_num(labs.crp)
#         prefill_data["r_creatinine"] = fmt_num(labs.creatinine)
#         prefill_data["r_egfr_lab"] = fmt_num(labs.egfr)
#         prefill_data["r_alt"] = fmt_num(labs.alt)
#         prefill_data["r_ast"] = fmt_num(labs.ast)
#         prefill_data["r_bilirubin"] = fmt_num(labs.bilirubin_total)
#         prefill_data["r_alp"] = fmt_num(labs.alp)
#         prefill_data["r_uric"] = fmt_num(labs.uric_acid)
#         prefill_data["r_calcium"] = fmt_num(labs.calcium)
#         prefill_data["r_sodium"] = fmt_num(labs.sodium)
#         prefill_data["r_potassium"] = fmt_num(labs.potassium)
#         prefill_data["r_tsh_base"] = fmt_num(labs.tsh)
#         prefill_data["r_hba1c"] = fmt_num(labs.hba1c)
#         prefill_data["r_cea"] = fmt_num(labs.cea)
#         prefill_data["r_ca199"] = fmt_num(labs.ca_19_9)
#         prefill_data["r_ca125"] = fmt_num(labs.ca_125)
#         prefill_data["r_afp"] = fmt_num(labs.afp)
#         prefill_data["r_psa"] = fmt_num(labs.psa)
#         prefill_data["r_ca153"] = fmt_num(labs.ca_15_3)
#         prefill_data["r_bhcg"] = fmt_num(labs.beta_hcg)
#         prefill_data["r_calcitonin"] = fmt_num(labs.calcitonin)
#         prefill_data["r_histology"] = labs.histology or ""
#         prefill_data["r_grade"] = fmt_code(labs.grade)
#         prefill_data["r_biopsy_site"] = labs.biopsy_site or ""
#         prefill_data["r_biopsy_date"] = fmt_date(labs.biopsy_date)
#         prefill_data["r_tumour_size"] = labs.tumour_size or ""
#         prefill_data["r_lvi"] = fmt_code(labs.lvi)
#         prefill_data["r_pni"] = fmt_code(labs.pni)
#         prefill_data["r_margins"] = fmt_code(labs.surgical_margins)
#         prefill_data["r_ki67"] = labs.ki67 or ""
#         prefill_data["r_ihc_profile"] = labs.ihc_profile or ""
#         prefill_data["r_msi"] = fmt_code(labs.msi_status)
#         prefill_data["r_pdl1"] = labs.pdl1 or ""
#         prefill_data["r_tmb"] = labs.tmb or ""
#         prefill_data["r_her2"] = fmt_code(labs.her2_status)
#         prefill_data["r_egfr"] = fmt_code(labs.egfr_mutation)
#         prefill_data["r_alk"] = fmt_code(labs.alk_fusion)
#         prefill_data["r_ros1"] = fmt_code(labs.ros1_fusion)
#         prefill_data["r_kras_status"] = fmt_code(labs.kras_mutation)
#         prefill_data["r_braf"] = fmt_code(labs.braf_mutation)
#         prefill_data["r_mol_profile"] = labs.molecular_profile or ""
#         prefill_data["r_primary_imaging"] = fmt_code(labs.primary_imaging)
#         prefill_data["r_imaging_date"] = fmt_date(labs.imaging_date)
#         prefill_data["r_imaging_summary"] = labs.imaging_summary or ""

#     # --- Section 4: Treatment ---
#     if treatment:
#         prefill_data["surgery"] = fmt_code(treatment.surgery)
#         prefill_data["r_surg_procedure"] = treatment.surgical_procedure or ""
#         prefill_data["r_dt_surgery"] = fmt_date(treatment.date_surgery)
#         prefill_data["r_surg_intent"] = fmt_code(treatment.surgical_intent)
#         prefill_data["r_lnd"] = fmt_code(treatment.lymph_node_dissection)
#         prefill_data["r_nodes"] = treatment.nodes_removed_positive or ""
#         prefill_data["r_surgery_details"] = treatment.surgery_notes or ""
#         prefill_data["r_surg_comp"] = treatment.surgical_complications or ""
#         prefill_data["r_surg_stay"] = treatment.hospital_stay_days if treatment.hospital_stay_days is not None else ""
#         prefill_data["rad"] = fmt_code(treatment.radiation_given)
#         prefill_data["r_rad_technique"] = fmt_code(treatment.rad_technique)
#         prefill_data["r_rad_site"] = treatment.rad_site or ""
#         prefill_data["r_rad_dose"] = fmt_num(treatment.rad_dose_gy)
#         prefill_data["r_rad_fractions"] = treatment.rad_fractions if treatment.rad_fractions is not None else ""
#         prefill_data["r_rad_dpf"] = fmt_num(treatment.rad_dose_per_fraction)
#         prefill_data["r_dt_rt_start"] = fmt_date(treatment.date_rt_start)
#         prefill_data["r_dt_rt_end"] = fmt_date(treatment.date_rt_end)
#         prefill_data["r_rad_concurrent"] = treatment.rad_concurrent_therapy or ""
#         prefill_data["r_radiation"] = treatment.radiation_notes or ""
#         prefill_data["r_line_rx"] = fmt_code(treatment.line_of_therapy)
#         prefill_data["r_non_ici_agent"] = treatment.primary_regimen or ""
#         prefill_data["r_planned_cycles"] = treatment.planned_cycles or ""
#         prefill_data["r_dt_chemo_start"] = fmt_date(treatment.date_chemo_start)
#         prefill_data["r_non_ici_dose"] = treatment.chemo_dose_schedule or ""
#         prefill_data["r_ici_used"] = fmt_code(treatment.ici_agent)
#         prefill_data["r_dose"] = treatment.ici_dose or ""
#         prefill_data["r_freq"] = fmt_code(treatment.ici_frequency)
#         prefill_data["r_ici_combo"] = treatment.ici_combination or ""
#         prefill_data["r_dt_ici_start"] = fmt_date(treatment.date_ici_start)
#         prefill_data["r_targeted_agent"] = treatment.targeted_agent or ""
#         prefill_data["r_targeted_dose"] = treatment.targeted_dose_schedule or ""
#         prefill_data["r_targeted_biomarker"] = treatment.targeted_biomarker or ""
#         prefill_data["r_non_ici_details"] = treatment.full_regimen_details or ""
#         prefill_data["r_chemo_prior"] = treatment.prior_treatment_history or ""

#     # --- Section 5: FollowUp ---
#     if followup:
#         prefill_data["r_dt_first_fu"] = fmt_date(followup.date_first_followup)
#         prefill_data["r_fu_frequency"] = fmt_code(followup.followup_frequency)
#         prefill_data["r_reassessment"] = followup.reassessment_plan or ""
#         prefill_data["r_summary"] = followup.registration_summary or ""
#         prefill_data["consent"] = fmt_code(followup.informed_consent)
#         prefill_data["pallref"] = fmt_code(followup.palliative_referral)
#         prefill_data["r_counselling"] = followup.counselling_notes or ""

#     problems = []
#     if demographics:
#         for p in demographics.problems.all():
#             problems.append({
#                 "name": p.name,
#                 "status": p.status,
#                 "date": fmt_date(p.date),
#                 "note": p.note,
#             })

#     documents = []
#     if clinical:
#         for d in clinical.documents.all():
#             documents.append({
#                 "id": d.id,
#                 "doc_type": d.doc_type,
#                 "url": d.file.url if d.file else "",
#                 "filename": d.original_filename or (d.file.name.split("/")[-1] if d.file else "Document"),
#             })

#     context = {
#         "core_form_id": patient.id,
#         "gender_options":                   Gender.objects.all().order_by("id"),
#         "maritalstatus_options":            MaritalStatus.objects.all().order_by("id"),
#         "hbsag_options":                    RHBsAg.objects.all().order_by("id"),
#         "antihcv_options":                  RAntiHCV.objects.all().order_by("id"),
#         "hiv_options":                      RHIV.objects.all().order_by("id"),
#         "status_options":                   RStatus.objects.all().order_by("id"),
#         "laterality_options":               Laterality.objects.all().order_by("id"),
#         "laterality_paired_options":        LateralityPairedSite.objects.all().order_by("id"),
#         "clinical_stage_options":           RClinicalStage.objects.all().order_by("id"),
#         "imdc_risk_score_options":          RIMDCRiskScore.objects.all().order_by("id"),
#         "treatment_main_options":           RTreatmentMain.objects.all().order_by("id"),
#         "treatment_sub_options":            RTreatmentSub.objects.all().order_by("id"),
#         "clinical_trail_options":           RClinicalTrail.objects.all().order_by("id"),
#         "ecog_status_options":              ECOGStatus.objects.all().order_by("id"),
#         "differential_grade_options":       RDifferentiationGrade.objects.all().order_by("id"),
#         "lymphovascular_invasion_options":  RLymphovascularInvasion.objects.all().order_by("id"),
#         "perineural_invasion_options":      RPerineuralInvasion.objects.all().order_by("id"),
#         "surgical_margins_options":         RSurgicalMargins.objects.all().order_by("id"),
#         "msi_status_options":               RMSIStatus.objects.all().order_by("id"),
#         "her2_status_options":              RHER2Status.objects.all().order_by("id"),
#         "egfr_mutation_options":            REGFRMutation.objects.all().order_by("id"),
#         "alk_fusion_options":               RALKFusion.objects.all().order_by("id"),
#         "ros1_fusion_options":              RROS1Fusion.objects.all().order_by("id"),
#         "kras_mutation_options":            RKRASMutation.objects.all().order_by("id"),
#         "braf_mutation_options":            RBRAFMutation.objects.all().order_by("id"),
#         "primary_imaging_modality_options": RPrimaryImagingModality.objects.all().order_by("id"),
#         "surgery_performed_options":        RSurgeryPerformed.objects.all().order_by("id"),
#         "surgical_intent_options":          RSurgicalIntent.objects.all().order_by("id"),
#         "lymph_node_dissection_options":    RLymphNodeDissection.objects.all().order_by("id"),
#         "radiation_given_options":          RRadiationGiven.objects.all().order_by("id"),
#         "radiation_technique_options":      RRadiationTechnique.objects.all().order_by("id"),
#         "line_of_therapy_options":          RLineofTherapy.objects.all().order_by("id"),
#         "ici_agent_options":                RICIAgent.objects.all().order_by("id"),
#         "ici_frequency_options":            RICIFrequency.objects.all().order_by("id"),
#         "followup_frequency_options":       RFollowUpFrequency.objects.all().order_by("id"),
#         "informed_consent_obtained_options":RInformedConsentObtained.objects.all().order_by("id"),
#         "palliative_care_referral_options": RPalliativeCareReferral.objects.all().order_by("id"),
#         "session_data": json.dumps(request.session.get("registration_session", {})),
#         "edit_mode": True,
#         "read_only": request.GET.get('edit') != 'true',
#         "referrer": referrer,
#         "prefill_data_json": json.dumps(prefill_data),
#         "problems_json": json.dumps(problems),
#         "documents_json": json.dumps(documents),
#     }

#     return render(request, "registration/edit_registration.html", context)

import json

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages


@login_required

@hide_ids_in_url({'patient_id': 'patient_id'}, model_classes={'patient_id': PatientCoreForm})

def edit_registration(request, patient_id, mode="view"):
    """
    Renders the all-in-one (no Next/Previous, no step wizard) registration
    template for an EXISTING patient record, in either read-only or edit mode.

    - `mode` comes from the URL path ('view' or 'edit') and controls whether
      the page renders read-only or editable on load.
    - Populates request.session["registration_session"] exactly as the
      reference detail view does, so save_section1..save_section5 and
      save_clinical_documents (unchanged, shared endpoints) continue to
      resolve the correct existing records via _resolve_section() instead of
      accidentally creating new ones.
    """
    is_doctor = request.user.role_code == "doctor"
    is_resident = request.user.role_code == "resident"

    if not (is_doctor or is_resident):
        if request.user.role_code == "admin" or request.user.is_superuser:
            messages.error(request, "Access Denied: Admins do not have access to registration.")
            return redirect("dashboard:admin_home")
        messages.error(request, "Access Denied: You do not have permission to access registration.")
        return redirect("core_from:user_home")

    referrer = request.GET.get("from", request.GET.get("referrer", "doctor"))
    patient = get_object_or_404(PatientCoreForm, id=patient_id)

    # Fetch registration records associated with this patient
    demographics = getattr(patient, "demographics", None)
    clinical = getattr(patient, "clinical", None)
    labs = getattr(patient, "labs", None)
    treatment = getattr(patient, "treatment", None)
    followup = getattr(patient, "followup", None)

    # Set up session so the shared save_sectionN / save_clinical_documents
    # endpoints resolve to THESE existing records rather than creating new ones.
    registration_session = {
        "core_form_id": patient.id,
    }
    if demographics:
        registration_session["demographics_id"] = demographics.pk
    if clinical:
        registration_session["clinical_id"] = clinical.pk
    if labs:
        registration_session["labs_id"] = labs.pk
    if treatment:
        registration_session["treatment_id"] = treatment.pk
    if followup:
        registration_session["followup_id"] = followup.pk

    request.session["registration_session"] = registration_session
    request.session.modified = True

    prefill_data = {}

    def fmt_date(d):
        return d.strftime("%Y-%m-%d") if d else ""

    def fmt_num(n):
        return float(n) if n is not None else ""

    def fmt_code(obj):
        return obj.code if obj else ""

    # --- Section 1: Demographics ---
    if demographics:
        prefill_data["r_institute"] = demographics.institute or ""
        prefill_data["r_mdt"] = demographics.mdt_case_no or ""
        prefill_data["r_reg_no"] = demographics.hospital_reg_no or ""
        prefill_data["r_fname"] = demographics.first_name or ""
        prefill_data["r_mname"] = demographics.middle_name or ""
        prefill_data["r_lname"] = demographics.last_name or ""
        prefill_data["r_dob"] = fmt_date(demographics.dob)
        prefill_data["r_age"] = demographics.age if demographics.age is not None else ""
        prefill_data["sex"] = fmt_code(demographics.sex)
        prefill_data["r_marital"] = fmt_code(demographics.marital_status)
        prefill_data["r_marital_others"] = demographics.marital_status_others or ""
        prefill_data["r_height"] = fmt_num(demographics.height_cm)
        prefill_data["r_weight"] = fmt_num(demographics.weight_kg)
        prefill_data["r_bsa"] = fmt_num(demographics.bsa)
        prefill_data["r_phone1"] = demographics.phone_1 or ""
        prefill_data["r_phone2"] = demographics.phone_2 or ""
        prefill_data["r_relation"] = demographics.relation_contact or ""
        prefill_data["r_address"] = demographics.address or ""
        prefill_data["r_occupation"] = demographics.occupation or ""
        prefill_data["r_smoking_py"] = demographics.smoking_pack_years or ""
        prefill_data["r_family_hx_ca"] = demographics.family_history_cancer or ""
        prefill_data["r_allergies"] = demographics.allergies or ""
        prefill_data["r_medications"] = demographics.medications or ""
        prefill_data["r_hbsag"] = fmt_code(demographics.hbsag)
        prefill_data["r_hcv"] = fmt_code(demographics.anti_hcv)
        prefill_data["r_hiv"] = fmt_code(demographics.hiv)
        prefill_data["comorbidities_others_specify"] = demographics.comorbidities_others_specify or ""

        # Aadhaar
        aadhaar_id = PatientIdentification.objects.filter(patient=patient, id_type__code="aadhaar").first()
        prefill_data["r_aadhaar"] = aadhaar_id.id_number if aadhaar_id else ""

        # Habits
        habit_mappings = [
            ("smoking", "smoking"),
            ("smokeless", "smokeless"),
            ("betel_nut_wit_tobacco", "betel_nut_with_tobacco"),
            ("betel_nut_without_tobacco", "betel_nut_without_tobacco"),
            ("alcohol_use", "alcohol_use"),
        ]
        for master_code, html_name in habit_mappings:
            ph = demographics.patient_habits.filter(habit__code=master_code).first()
            if ph:
                prefill_data[html_name] = fmt_code(ph.habit_option)
                prefill_data[f"{html_name}_duration_months"] = ph.duration_months if ph.duration_months is not None else ""

        # Comorbidities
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
        for master_code, html_name in comorbidity_mappings:
            pc = demographics.patient_co_morbidities.filter(co_morbidity__code=master_code).first()
            if pc:
                prefill_data[html_name] = fmt_code(pc.co_morbidity_option)
                prefill_data[f"{html_name}_duration_months"] = pc.duration_months if pc.duration_months is not None else ""

    # --- Section 2: Clinical ---
    if clinical:
        prefill_data["r_cs_combined"] = clinical.clinical_summary or ""
        prefill_data["r_diagnosis"] = clinical.primary_diagnosis or ""
        prefill_data["r_organ"] = clinical.primary_organ or ""
        prefill_data["r_dt_diagnosis"] = fmt_date(clinical.date_of_diagnosis)
        prefill_data["r_laterality"] = fmt_code(clinical.laterality)
        prefill_data["r_laterality_paired"] = fmt_code(clinical.if_laterality_is_paired_site)
        prefill_data["r_clin_stage"] = fmt_code(clinical.clinical_stage)
        prefill_data["r_path_stage"] = clinical.pathological_stage or ""
        prefill_data["r_t_cat"] = clinical.t_category or ""
        prefill_data["r_n_cat"] = clinical.n_category or ""
        prefill_data["r_m_cat"] = clinical.m_category or ""
        prefill_data["ecog"] = fmt_code(clinical.ecog_ps)
        prefill_data["r_mets"] = clinical.metastatic_sites or ""
        prefill_data["r_imdc"] = fmt_code(clinical.imdc_risk)
        prefill_data["r_mdt_date"] = fmt_date(clinical.mdt_date)
        prefill_data["r_mdt_recommendation"] = clinical.mdt_recommendation or ""
        prefill_data["r_mdt_notes"] = clinical.mdt_notes or ""
        prefill_data["intent_main"] = fmt_code(clinical.treatment_intent_main)
        prefill_data["intent_sub"] = fmt_code(clinical.treatment_intent_if_curative)
        prefill_data["trial"] = fmt_code(clinical.clinical_trial_eligibility)
        prefill_data["r_trial_name"] = clinical.trial_name or ""

    # --- Section 3: Labs & Pathology ---
    if labs:
        prefill_data["r_hb"] = fmt_num(labs.hb)
        prefill_data["r_tlc"] = fmt_num(labs.tlc)
        prefill_data["r_anc"] = fmt_num(labs.anc)
        prefill_data["r_nlr"] = fmt_num(labs.nlr)
        prefill_data["r_platelet"] = fmt_num(labs.platelet)
        prefill_data["r_plr"] = fmt_num(labs.plr)
        prefill_data["r_mcv"] = fmt_num(labs.mcv)
        prefill_data["r_inr"] = fmt_num(labs.pt_inr)
        prefill_data["r_albumin"] = fmt_num(labs.albumin)
        prefill_data["r_globulin"] = fmt_num(labs.globulin)
        prefill_data["r_ldh"] = fmt_num(labs.ldh)
        prefill_data["r_crp"] = fmt_num(labs.crp)
        prefill_data["r_creatinine"] = fmt_num(labs.creatinine)
        prefill_data["r_egfr_lab"] = fmt_num(labs.egfr)
        prefill_data["r_alt"] = fmt_num(labs.alt)
        prefill_data["r_ast"] = fmt_num(labs.ast)
        prefill_data["r_bilirubin"] = fmt_num(labs.bilirubin_total)
        prefill_data["r_alp"] = fmt_num(labs.alp)
        prefill_data["r_uric"] = fmt_num(labs.uric_acid)
        prefill_data["r_calcium"] = fmt_num(labs.calcium)
        prefill_data["r_sodium"] = fmt_num(labs.sodium)
        prefill_data["r_potassium"] = fmt_num(labs.potassium)
        prefill_data["r_tsh_base"] = fmt_num(labs.tsh)
        prefill_data["r_hba1c"] = fmt_num(labs.hba1c)
        prefill_data["r_cea"] = fmt_num(labs.cea)
        prefill_data["r_ca199"] = fmt_num(labs.ca_19_9)
        prefill_data["r_ca125"] = fmt_num(labs.ca_125)
        prefill_data["r_afp"] = fmt_num(labs.afp)
        prefill_data["r_psa"] = fmt_num(labs.psa)
        prefill_data["r_ca153"] = fmt_num(labs.ca_15_3)
        prefill_data["r_bhcg"] = fmt_num(labs.beta_hcg)
        prefill_data["r_calcitonin"] = fmt_num(labs.calcitonin)
        prefill_data["r_histology"] = labs.histology or ""
        prefill_data["r_grade"] = fmt_code(labs.grade)
        prefill_data["r_biopsy_site"] = labs.biopsy_site or ""
        prefill_data["r_biopsy_date"] = fmt_date(labs.biopsy_date)
        prefill_data["r_tumour_size"] = labs.tumour_size or ""
        prefill_data["r_lvi"] = fmt_code(labs.lvi)
        prefill_data["r_pni"] = fmt_code(labs.pni)
        prefill_data["r_margins"] = fmt_code(labs.surgical_margins)
        prefill_data["r_ki67"] = labs.ki67 or ""
        prefill_data["r_ihc_profile"] = labs.ihc_profile or ""
        prefill_data["r_msi"] = fmt_code(labs.msi_status)
        prefill_data["r_pdl1"] = labs.pdl1 or ""
        prefill_data["r_tmb"] = labs.tmb or ""
        prefill_data["r_her2"] = fmt_code(labs.her2_status)
        prefill_data["r_egfr"] = fmt_code(labs.egfr_mutation)
        prefill_data["r_alk"] = fmt_code(labs.alk_fusion)
        prefill_data["r_ros1"] = fmt_code(labs.ros1_fusion)
        prefill_data["r_kras_status"] = fmt_code(labs.kras_mutation)
        prefill_data["r_braf"] = fmt_code(labs.braf_mutation)
        prefill_data["r_mol_profile"] = labs.molecular_profile or ""
        prefill_data["r_primary_imaging"] = fmt_code(labs.primary_imaging)
        prefill_data["r_imaging_date"] = fmt_date(labs.imaging_date)
        prefill_data["r_imaging_summary"] = labs.imaging_summary or ""

    # --- Section 4: Treatment ---
    if treatment:
        prefill_data["surgery"] = fmt_code(treatment.surgery)
        prefill_data["r_surg_procedure"] = treatment.surgical_procedure or ""
        prefill_data["r_dt_surgery"] = fmt_date(treatment.date_surgery)
        prefill_data["r_surg_intent"] = fmt_code(treatment.surgical_intent)
        prefill_data["r_lnd"] = fmt_code(treatment.lymph_node_dissection)
        prefill_data["r_nodes"] = treatment.nodes_removed_positive or ""
        prefill_data["r_surgery_details"] = treatment.surgery_notes or ""
        prefill_data["r_surg_comp"] = treatment.surgical_complications or ""
        prefill_data["r_surg_stay"] = treatment.hospital_stay_days if treatment.hospital_stay_days is not None else ""
        prefill_data["rad"] = fmt_code(treatment.radiation_given)
        prefill_data["r_rad_technique"] = fmt_code(treatment.rad_technique)
        prefill_data["r_rad_site"] = treatment.rad_site or ""
        prefill_data["r_rad_dose"] = fmt_num(treatment.rad_dose_gy)
        prefill_data["r_rad_fractions"] = treatment.rad_fractions if treatment.rad_fractions is not None else ""
        prefill_data["r_rad_dpf"] = fmt_num(treatment.rad_dose_per_fraction)
        prefill_data["r_dt_rt_start"] = fmt_date(treatment.date_rt_start)
        prefill_data["r_dt_rt_end"] = fmt_date(treatment.date_rt_end)
        prefill_data["r_rad_concurrent"] = treatment.rad_concurrent_therapy or ""
        prefill_data["r_radiation"] = treatment.radiation_notes or ""
        prefill_data["r_line_rx"] = fmt_code(treatment.line_of_therapy)
        prefill_data["r_non_ici_agent"] = treatment.primary_regimen or ""
        prefill_data["r_planned_cycles"] = treatment.planned_cycles or ""
        prefill_data["r_dt_chemo_start"] = fmt_date(treatment.date_chemo_start)
        prefill_data["r_non_ici_dose"] = treatment.chemo_dose_schedule or ""
        prefill_data["r_ici_used"] = fmt_code(treatment.ici_agent)
        prefill_data["r_dose"] = treatment.ici_dose or ""
        prefill_data["r_freq"] = fmt_code(treatment.ici_frequency)
        prefill_data["r_ici_combo"] = treatment.ici_combination or ""
        prefill_data["r_dt_ici_start"] = fmt_date(treatment.date_ici_start)
        prefill_data["r_targeted_agent"] = treatment.targeted_agent or ""
        prefill_data["r_targeted_dose"] = treatment.targeted_dose_schedule or ""
        prefill_data["r_targeted_biomarker"] = treatment.targeted_biomarker or ""
        prefill_data["r_non_ici_details"] = treatment.full_regimen_details or ""
        prefill_data["r_chemo_prior"] = treatment.prior_treatment_history or ""

    # --- Section 5: FollowUp ---
    if followup:
        prefill_data["r_dt_first_fu"] = fmt_date(followup.date_first_followup)
        prefill_data["r_fu_frequency"] = fmt_code(followup.followup_frequency)
        prefill_data["r_reassessment"] = followup.reassessment_plan or ""
        prefill_data["r_summary"] = followup.registration_summary or ""
        prefill_data["consent"] = fmt_code(followup.informed_consent)
        prefill_data["pallref"] = fmt_code(followup.palliative_referral)
        prefill_data["r_counselling"] = followup.counselling_notes or ""

    problems = []
    if demographics:
        for p in demographics.problems.all():
            problems.append({
                "name": p.name,
                "status": p.status,
                "date": fmt_date(p.date),
                "note": p.note,
            })

    documents = []
    if clinical:
        for doc_type in ["pathology", "molecular", "imaging", "other"]:
            latest_doc = clinical.documents.filter(doc_type=doc_type, is_active=True).order_by("-uploaded_at", "-id").first()
            if latest_doc:
                documents.append({
                    "id": latest_doc.id,
                    "doc_type": latest_doc.doc_type,
                    "url": latest_doc.file.url if latest_doc.file else "",
                    "filename": latest_doc.original_filename or (latest_doc.file.name.split("/")[-1] if latest_doc.file else "Document"),
                })

    context = {
        "demographics": demographics,
        "core_form_id": patient.id,
        "core_form": patient,
        "gender_options":                   Gender.objects.all().order_by("id"),
        "maritalstatus_options":            MaritalStatus.objects.all().order_by("id"),
        "hbsag_options":                    RHBsAg.objects.all().order_by("id"),
        "antihcv_options":                  RAntiHCV.objects.all().order_by("id"),
        "hiv_options":                      RHIV.objects.all().order_by("id"),
        "status_options":                   RStatus.objects.all().order_by("id"),
        "laterality_options":               Laterality.objects.all().order_by("id"),
        "laterality_paired_options":        LateralityPairedSite.objects.all().order_by("id"),
        "clinical_stage_options":           RClinicalStage.objects.all().order_by("id"),
        "imdc_risk_score_options":          RIMDCRiskScore.objects.all().order_by("id"),
        "treatment_main_options":           RTreatmentMain.objects.all().order_by("id"),
        "treatment_sub_options":            RTreatmentSub.objects.all().order_by("id"),
        "clinical_trail_options":           RClinicalTrail.objects.all().order_by("id"),
        "ecog_status_options":              ECOGStatus.objects.all().order_by("id"),
        "differential_grade_options":       RDifferentiationGrade.objects.all().order_by("id"),
        "lymphovascular_invasion_options":  RLymphovascularInvasion.objects.all().order_by("id"),
        "perineural_invasion_options":      RPerineuralInvasion.objects.all().order_by("id"),
        "surgical_margins_options":         RSurgicalMargins.objects.all().order_by("id"),
        "msi_status_options":               RMSIStatus.objects.all().order_by("id"),
        "her2_status_options":              RHER2Status.objects.all().order_by("id"),
        "egfr_mutation_options":            REGFRMutation.objects.all().order_by("id"),
        "alk_fusion_options":               RALKFusion.objects.all().order_by("id"),
        "ros1_fusion_options":              RROS1Fusion.objects.all().order_by("id"),
        "kras_mutation_options":            RKRASMutation.objects.all().order_by("id"),
        "braf_mutation_options":            RBRAFMutation.objects.all().order_by("id"),
        "primary_imaging_modality_options": RPrimaryImagingModality.objects.all().order_by("id"),
        "surgery_performed_options":        RSurgeryPerformed.objects.all().order_by("id"),
        "surgical_intent_options":          RSurgicalIntent.objects.all().order_by("id"),
        "lymph_node_dissection_options":    RLymphNodeDissection.objects.all().order_by("id"),
        "radiation_given_options":          RRadiationGiven.objects.all().order_by("id"),
        "radiation_technique_options":      RRadiationTechnique.objects.all().order_by("id"),
        "line_of_therapy_options":          RLineofTherapy.objects.all().order_by("id"),
        "ici_agent_options":                RICIAgent.objects.all().order_by("id"),
        "ici_frequency_options":            RICIFrequency.objects.all().order_by("id"),
        "followup_frequency_options":       RFollowUpFrequency.objects.all().order_by("id"),
        "informed_consent_obtained_options":RInformedConsentObtained.objects.all().order_by("id"),
        "palliative_care_referral_options": RPalliativeCareReferral.objects.all().order_by("id"),
        "session_data": json.dumps(request.session.get("registration_session", {})),

        # ── Edit/view-mode flags consumed by the all-in-one template ────────
        "edit_mode": True,
        "read_only": mode != "edit",
        "mode": mode,
        "referrer": referrer,

        "prefill_data_json": json.dumps(prefill_data),
        "problems_json": json.dumps(problems),
        "documents_json": json.dumps(documents),
    }

    # Points at the new all-in-one (no wizard steps) template, NOT the old
    # step-wizard "registration/registration.html" used by registration_view.
    return render(request, "registration/edit_registration.html", context)


# ─── REMOVE CLINICAL DOCUMENT ─────────────────────────────────────────────────

@login_required
@require_http_methods(["POST"])
def remove_clinical_document(request, doc_id):
    """
    Soft-delete a ClinicalDocument by marking it is_active=False.
    The file stays in the database for history / audit, but is no longer
    shown in the edit or view templates.
    """
    from .models import ClinicalDocument
    try:
        doc = ClinicalDocument.objects.get(pk=doc_id)
    except ClinicalDocument.DoesNotExist:
        return JsonResponse({"success": False, "error": "Document not found."}, status=404)

    # Only the patient's treating team or admin may remove
    is_admin = request.user.role_code == "admin" or request.user.is_superuser
    is_doctor = request.user.role_code == "doctor"
    is_resident = request.user.role_code == "resident"
    if not (is_admin or is_doctor or is_resident):
        return JsonResponse({"success": False, "error": "Access denied."}, status=403)

    doc.is_active = False
    doc.save(update_fields=["is_active"])
    return JsonResponse({"success": True, "doc_id": doc_id}) 