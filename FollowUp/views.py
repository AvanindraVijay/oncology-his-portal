from datetime import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.forms.models import model_to_dict
from django.shortcuts import get_object_or_404, redirect, render
from ICMR_HIS_NEW.decorators import hide_ids_in_url

from core_from.models import PatientCoreForm
from FollowUp.models import (
    FollowupVisitForm,
    PatientFollowUpDocument,
)
from master.models import (
    ApprovalStatus,
    DiseaseStatus,
    FollowupBestOverallResponse,
    FollowupChemoToxicity,
    FollowupDiseaseEventType,
    FollowupIraeToxicity,
    FollowupNextPlan,
    FollowupResponseAssessment,
    FollowupResponseCriteria,
    FollowupScanType,
    FollowupVisitType,
    MethodOfFollowup,
    Treatment,
    VitalStatus,
)


def _clean_value(value):
    return value if value and value.strip() else None


def _clean_date(date_str):
    if not date_str:
        return None
    for date_format in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(date_str, date_format).date()
        except ValueError:
            continue
    return None


def _clean_int(int_str):
    try:
        return int(int_str) if int_str and int_str.strip() else None
    except (TypeError, ValueError):
        return None


def _lookup(model, pk_val):
    if not pk_val:
        return None
    try:
        return model.objects.get(pk=pk_val)
    except (model.DoesNotExist, ValueError):
        return None


def _active_options(model):
    return model.objects.filter(is_active=True).order_by("sort_order", "label")


def _latest_followup(patient):
    return FollowupVisitForm.objects.filter(patient=patient).order_by("-created_at", "-pk").first()


def _update_followup_from_post(followup, request):
    fk_models = {
        "visit_type": FollowupVisitType,
        "response_criteria_used": FollowupResponseCriteria,
        "response_assessment": FollowupResponseAssessment,
        "best_overall_response": FollowupBestOverallResponse,
        "disease_event_type": FollowupDiseaseEventType,
        "plan_for_next_cycle": FollowupNextPlan,
    }
    date_fields = {
        "date_of_followup", "chemo_date", "date_of_event", "date_of_death",
        "date_of_scans", "next_visit_date", "last_followup_date",
        "date_of_completion_of_this_form",
    }
    integer_fields = {"cumulative_cycles"}
    multiple_fields = {"chemo_tox", "irae_tox", "fu_scan"}
    excluded_fields = {
        "id", "submitted_by", "patient", "visit_no", "is_complete",
        "approval_status", "created_at", "updated_at",
    }

    for field in FollowupVisitForm._meta.concrete_fields:
        field_name = field.name
        if field_name in excluded_fields:
            continue
        if field_name in fk_models:
            value = _lookup(fk_models[field_name], request.POST.get(field_name))
        elif field_name in date_fields:
            value = _clean_date(request.POST.get(field_name))
        elif field_name in integer_fields:
            value = _clean_int(request.POST.get(field_name))
        elif field_name in multiple_fields:
            selected_ids = request.POST.getlist(field_name)
            value = "{" + ",".join(selected_ids) + "}" if selected_ids else None
        else:
            value = _clean_value(request.POST.get(field_name))
        setattr(followup, field_name, value)

    followup.is_complete = True
    followup.save()


def _save_uploaded_documents(request, followup, patient):
    document_groups = {
        PatientFollowUpDocument.SCAN_REPORT: request.FILES.getlist("scan_reports"),
        PatientFollowUpDocument.OTHER_DOCUMENT: request.FILES.getlist("other_visit_documents"),
    }
    for category, files in document_groups.items():
        for uploaded_file in files:
            PatientFollowUpDocument.objects.create(
                visit=followup,
                patient=patient,
                category=category,
                file=uploaded_file,
                original_name=uploaded_file.name,
            )


def _followup_initial_data(followup):
    data = model_to_dict(followup)
    for field_name, value in list(data.items()):
        if hasattr(value, "strftime"):
            data[field_name] = value.strftime("%d/%m/%Y")
        elif value is not None and not isinstance(value, (str, int, float, bool, list)):
            data[field_name] = str(value)

    for field_name in ("chemo_tox", "irae_tox", "fu_scan"):
        raw_value = getattr(followup, field_name) or ""
        data[field_name] = [value for value in raw_value.strip("{}").split(",") if value]
    return data


def index(request):
    return redirect("dashboard:doctor_dashboard")


@login_required
@hide_ids_in_url({'user_id': 'patient_id'}, model_classes={'user_id': PatientCoreForm}, optional=['user_id'])
def followup_form_view(request, user_id=None):
    is_admin = request.user.role_code == "admin" or request.user.is_superuser
    is_doctor = request.user.role_code == "doctor"
    is_resident = request.user.role_code == "resident"

    if not (is_admin or is_doctor or is_resident):
        messages.error(request, "Access denied.")
        return redirect("dashboard:admin_home")

    if is_admin:
        messages.info(request, "Viewing Follow-up Form Template (Admin Read-Only Mode)")
        return render(
            request,
            "followup_form.html",
            _followup_context(None, [], read_only=True, is_admin_view=True),
        )

    if user_id is None:
        core_form = PatientCoreForm.objects.all().order_by("-created_at").first()
        if not core_form:
            messages.warning(request, "No patient records found. Please register a patient first.")
            return redirect("dashboard:registration")
    else:
        core_form = get_object_or_404(PatientCoreForm, id=user_id)

    if request.method == "POST":
        followups = FollowupVisitForm.objects.filter(patient=core_form)
        next_visit_no = followups.count() + 1

        try:
            chemo_tox_ids = request.POST.getlist("chemo_tox")
            chemo_tox_str = "{" + ",".join(chemo_tox_ids) + "}" if chemo_tox_ids else None
            irae_tox_ids = request.POST.getlist("irae_tox")
            irae_tox_str = "{" + ",".join(irae_tox_ids) + "}" if irae_tox_ids else None
            fu_scan_ids = request.POST.getlist("fu_scan")
            fu_scan_str = "{" + ",".join(fu_scan_ids) + "}" if fu_scan_ids else None

            followup = FollowupVisitForm(
                submitted_by=request.user,
                patient=core_form,
                visit_no=_clean_int(request.POST.get("visit_no")) or next_visit_no,
                date_of_followup=_clean_date(request.POST.get("date_of_followup")),
                visit_type=_lookup(FollowupVisitType, request.POST.get("visit_type")),
                cycle_treatment_day=_clean_value(request.POST.get("cycle_treatment_day")),
                ECOG_visit=_clean_value(request.POST.get("ECOG_visit")),
                weight=_clean_value(request.POST.get("weight")),
                clinician=_clean_value(request.POST.get("clinician")),
                symptoms=_clean_value(request.POST.get("symptoms")),
                functional_status=_clean_value(request.POST.get("functional_status")),
                exam_findings=_clean_value(request.POST.get("exam_findings")),
                hb=_clean_value(request.POST.get("hb")),
                tlc=_clean_value(request.POST.get("tlc")),
                nlr=_clean_value(request.POST.get("nlr")),
                platelet=_clean_value(request.POST.get("platelet")),
                albumin=_clean_value(request.POST.get("albumin")),
                ldh_lab=_clean_value(request.POST.get("ldh_lab")),
                creatinine=_clean_value(request.POST.get("creatinine")),
                alt=_clean_value(request.POST.get("alt")),
                ast=_clean_value(request.POST.get("ast")),
                bilirubin=_clean_value(request.POST.get("bilirubin")),
                crp=_clean_value(request.POST.get("crp")),
                tsh=_clean_value(request.POST.get("tsh")),
                ici_given=_clean_value(request.POST.get("ici_given")),
                reason_if_held=_clean_value(request.POST.get("reason_if_held")),
                cumulative_cycles=_clean_int(request.POST.get("cumulative_cycles")),
                dose_modification=_clean_value(request.POST.get("dose_modification")),
                dose_modification_details=_clean_value(request.POST.get("dose_modification_details")),
                treatment_given=_clean_value(request.POST.get("treatment_given")),
                other_treatment_name=_clean_value(request.POST.get("other_treatment_name")),
                chemo_date=_clean_date(request.POST.get("chemo_date")),
                non_ici_doses_modifications=_clean_value(request.POST.get("non_ici_doses_modifications")),
                non_ici_treatment_notes=_clean_value(request.POST.get("non_ici_treatment_notes")),
                response_criteria_used=_lookup(FollowupResponseCriteria, request.POST.get("response_criteria_used")),
                response_assessment=_lookup(FollowupResponseAssessment, request.POST.get("response_assessment")),
                best_overall_response=_lookup(FollowupBestOverallResponse, request.POST.get("best_overall_response")),
                response_notes=_clean_value(request.POST.get("response_notes")),
                disease_event_type=_lookup(FollowupDiseaseEventType, request.POST.get("disease_event_type")),
                date_of_event=_clean_date(request.POST.get("date_of_event")),
                date_of_death=_clean_date(request.POST.get("date_of_death")),
                chemo_tox=chemo_tox_str,
                chemo_grade=_clean_value(request.POST.get("chemo_grade")),
                chemo_tolerance=_clean_value(request.POST.get("chemo_tolerance")),
                chemo_toxicity_details=_clean_value(request.POST.get("chemo_toxicity_details")),
                irae_tox=irae_tox_str,
                irae_grade=_clean_value(request.POST.get("irae_grade")),
                ici_held_for_irae=_clean_value(request.POST.get("ici_held_for_irae")),
                irae_details=_clean_value(request.POST.get("irae_details")),
                hospitalisation=_clean_value(request.POST.get("hospitalisation")),
                hospitalisation_details=_clean_value(request.POST.get("hospitalisation_details")),
                supportive_care=_clean_value(request.POST.get("supportive_care")),
                concomitant_medications_changed=_clean_value(request.POST.get("concomitant_medications_changed")),
                fu_scan=fu_scan_str,
                date_of_scans=_clean_date(request.POST.get("date_of_scans")),
                scan_findings=_clean_value(request.POST.get("scan_findings")),
                cea=_clean_value(request.POST.get("cea")),
                ca_19_9=_clean_value(request.POST.get("ca_19_9")),
                ca_125=_clean_value(request.POST.get("ca_125")),
                afp=_clean_value(request.POST.get("afp")),
                psa=_clean_value(request.POST.get("psa")),
                marker_ldh=_clean_value(request.POST.get("marker_ldh")),
                other_marker=_clean_value(request.POST.get("other_marker")),
                plan_for_next_cycle=_lookup(FollowupNextPlan, request.POST.get("plan_for_next_cycle")),
                new_regimen=_clean_value(request.POST.get("new_regimen")),
                detailed_treatment_plan=_clean_value(request.POST.get("detailed_treatment_plan")),
                next_visit_date=_clean_date(request.POST.get("next_visit_date")),
                last_followup_date=_clean_date(request.POST.get("last_followup_date")),
                clinical_summary=_clean_value(request.POST.get("clinical_summary")),
                name_of_person_completing_the_form=_clean_value(request.POST.get("name_of_person_completing_the_form")),
                date_of_completion_of_this_form=_clean_date(request.POST.get("date_of_completion_of_this_form")),
                is_complete=True,
            )
            followup.save()

            _save_uploaded_documents(request, followup, core_form)
            messages.success(
                request,
                f'Follow-up #{followup.visit_no or ""} for "{core_form.full_name}" submitted successfully!',
            )
            return redirect("FollowUp:followup_form")
        except Exception as exc:
            import traceback
            traceback.print_exc()
            messages.error(request, f"Error saving follow-up form: {exc}")

    followups = FollowupVisitForm.objects.filter(patient=core_form).order_by("-created_at")
    next_visit_no = followups.count() + 1
    last_visit = followups.first()
    last_visit_date = last_visit.date_of_followup.strftime('%d/%m/%Y') if last_visit and last_visit.date_of_followup else ''
    last_cycle_day = last_visit.cycle_treatment_day if last_visit and last_visit.cycle_treatment_day else ''
    
    return render(
        request,
        "followup_form.html",
        _followup_context(core_form, followups, next_visit_no=next_visit_no, last_visit_date=last_visit_date, last_cycle_day=last_cycle_day),
    )


@login_required
@hide_ids_in_url({'core_id': 'patient_id', 'followup_id': 'followup_id'}, model_classes={'core_id': PatientCoreForm, 'followup_id': FollowupVisitForm})
def edit_followup_form(request, core_id, followup_id):
    is_doctor = request.user.role_code == "doctor"
    is_resident = request.user.role_code == "resident"
    if not (is_doctor or is_resident):
        messages.error(request, "Access denied.")
        return redirect("accounts:login")

    patient = get_object_or_404(PatientCoreForm, id=core_id)
    followup = get_object_or_404(FollowupVisitForm, id=followup_id, patient=patient)
    latest_followup = _latest_followup(patient)

    if not latest_followup or latest_followup.pk != followup.pk:
        messages.error(request, "Only the latest follow-up form can be edited.")
        return redirect("FollowUp:view_followup")

    if request.method == "POST":
        try:
            _update_followup_from_post(followup, request)
            _save_uploaded_documents(request, followup, patient)
            messages.success(request, "Latest follow-up form updated successfully.")
            return redirect("FollowUp:view_followup")
        except Exception as exc:
            messages.error(request, f"Error updating follow-up form: {exc}")

    followups = FollowupVisitForm.objects.filter(patient=patient).order_by("-created_at")
    return render(
        request,
        "followup_form.html",
        _followup_context(
            patient,
            followups,
            next_visit_no=followup.visit_no,
            last_visit_date=followup.date_of_followup.strftime("%d/%m/%Y") if followup.date_of_followup else "",
            last_cycle_day=followup.cycle_treatment_day or "",
            edit_mode=True,
            editing_followup=followup,
            followup_initial=_followup_initial_data(followup),
        ),
    )


@login_required
@hide_ids_in_url({'core_id': 'patient_id', 'followup_id': 'followup_id'}, model_classes={'core_id': PatientCoreForm, 'followup_id': FollowupVisitForm})
def view_followup_form(request, core_id, followup_id):
    is_admin = request.user.role_code == "admin" or request.user.is_superuser
    is_doctor = request.user.role_code == "doctor"
    is_resident = request.user.role_code == "resident"

    if not (is_admin or is_doctor or is_resident):
        messages.error(request, "Access denied.")
        return redirect("accounts:login")

    patient = get_object_or_404(PatientCoreForm, id=core_id)
    followup = get_object_or_404(FollowupVisitForm, id=followup_id, patient=patient)
    latest_followup = _latest_followup(patient)

    chemo_tox_labels = []
    irae_tox_labels = []
    fu_scan_labels = []

    if followup.chemo_tox:
        ids = [x for x in followup.chemo_tox.strip("{}").split(",") if x.isdigit()]
        chemo_tox_labels = list(FollowupChemoToxicity.objects.filter(id__in=ids).values_list('label', flat=True))
    if followup.irae_tox:
        ids = [x for x in followup.irae_tox.strip("{}").split(",") if x.isdigit()]
        irae_tox_labels = list(FollowupIraeToxicity.objects.filter(id__in=ids).values_list('label', flat=True))
    if followup.fu_scan:
        ids = [x for x in followup.fu_scan.strip("{}").split(",") if x.isdigit()]
        fu_scan_labels = list(FollowupScanType.objects.filter(id__in=ids).values_list('label', flat=True))

    return render(
        request,
        "view_followup_form.html",
        {
            "followup": followup,
            "patient": patient,
            "chemo_tox_labels": chemo_tox_labels,
            "irae_tox_labels": irae_tox_labels,
            "fu_scan_labels": fu_scan_labels,
            "scan_documents": followup.documents.filter(category=PatientFollowUpDocument.SCAN_REPORT),
            "other_documents": followup.documents.filter(category=PatientFollowUpDocument.OTHER_DOCUMENT),
            "can_edit": (is_doctor or is_resident) and latest_followup and latest_followup.pk == followup.pk,
        },
    )


def _followup_context(core_form, followups, next_visit_no=None, **extra):
    context = {
        "core_form": core_form,
        "followups": followups,
        "next_visit_no": next_visit_no,
        "visit_types": _active_options(FollowupVisitType),
        "response_criteria": _active_options(FollowupResponseCriteria),
        "response_assessments": _active_options(FollowupResponseAssessment),
        "best_overall_responses": _active_options(FollowupBestOverallResponse),
        "disease_event_types": _active_options(FollowupDiseaseEventType),
        "scan_types": _active_options(FollowupScanType),
        "irae_toxicities": _active_options(FollowupIraeToxicity),
        "chemo_toxicities": _active_options(FollowupChemoToxicity),
        "next_plan_options": _active_options(FollowupNextPlan),
    }
    context.update(extra)
    return context
