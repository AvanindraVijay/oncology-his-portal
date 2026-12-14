from rbac.context_processors import _role_code_for_user
import traceback

from django.db.models import Q
from .models import Schedule
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from ICMR_HIS_NEW.decorators import hide_ids_in_url
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.utils import timezone
from datetime import date
from datetime import datetime
from django.db.models import Count, Q
from django.db.models import Value, CharField  # For tagging form types
from core_from.models import (
    PatientCoreForm,
    PatientIdentification,
    PatientDiagnosisMethod,
    PatientMicroscopicMethod,
    PatientXRayMethod,
    PatientDiagnosticOtherMethod,
)

from day_care.models import DayCareAdmission
from FollowUp.models import FollowupVisitForm
from dashboard.models import DepartmentSummary
from .models import Schedule
from datetime import datetime, timedelta
import calendar

from django.http import JsonResponse
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.decorators import login_required
from datetime import datetime, timedelta
import json
from django.views.decorators.http import require_http_methods
import re
from accounts.models import CustomUser
from dashboard.utils.hbcr import generate_hbcr_no

# ─── MASTER TABLE IMPORTS ────────────────────────────────────────────────────
# All lookup/reference models that back the dropdown fields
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
    TargetedTherapyType,
    TreatmentIntention,
    TreatmentRole,
    CDTDetails,
    ECOGStatus,
    MethodOfFollowup,
    VitalStatus,
    DiseaseStatus,
    Treatment,
    TreatmentType,
    PlaceOfDeath,
    SourceOfInformation,
    CauseOfDeathInfo,
    ApprovalStatus,
    ScheduleUrgency,
    ICDOTopography,
    ICDOMorphology,
    RHBsAg,
    RAntiHCV,
    RHIV,
    RClinicalStage,
    RIMDCRiskScore,
    RDifferentiationGrade,
    RPrimaryImagingModality,
    RSurgeryPerformed,
    RRadiationTechnique,
    RLineofTherapy,
    RICIAgent,
    RFollowUpFrequency,
    RInformedConsentObtained,
    RPalliativeCareReferral,
    RTreatmentMain,
    RTreatmentSub,
    RClinicalTrail,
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
    RSurgicalIntent,
    RLymphNodeDissection,
    RRadiationGiven,
    RICIFrequency,
)

from FollowUp.models import (
    FollowupVisitForm,
    PatientFollowUpDocument,
)

User = get_user_model()

def landing_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard:user_home')
    return render(request, 'dashboard/landing.html')

@login_required
def receptionist_dashboard_view(request):
    if _role_code_for_user(request.user) != "receptionist":
        return redirect("accounts:login")

    today = date.today()
    search_query = request.GET.get('search', '')
    if search_query:
        patients = patients.filter(
            Q(demographics__patient_fullname__icontains=search_query) |
            Q(hbcr_no__icontains=search_query)
        )
    # --- 1. HANDLE POST REQUEST (Create Schedule) ---
    if request.method == "POST":
        title = request.POST.get('title')
        schedule_date = request.POST.get('date')
        time = request.POST.get('start_time')
        urgency = request.POST.get('urgency', 'medium')
        duration = request.POST.get('duration', 1)
        patient_id = request.POST.get('patient_id', '')

        try:
            Schedule.objects.create(
                doctor=request.user,
                title=title,
                date=schedule_date,
                start_time=time,
                urgency=urgency,
                duration_hours=duration,
                patient_id=patient_id
            )

            messages.success(request, "Schedule created successfully!")
        except Exception as e:
            messages.error(request, f"Error creating schedule: {e}")

        return redirect('dashboard:receptionist_dashboard')

    # --- 2. SAFE PARAMETER PARSING (Prevention of 'NaN' errors) ---
    def get_safe_int(param_name, default_val):
        """Helper to convert GET params to int, ignoring 'NaN' or invalid strings."""
        val = request.GET.get(param_name)
        if val and val != 'NaN' and val != 'undefined':
            try:
                return int(val)
            except ValueError:
                return default_val
        return default_val

    # Get selected date safely
    date_str = request.GET.get('date')
    if date_str and date_str not in ['NaN-NaN-NaN', 'undefined']:
        try:
            selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            selected_date = today
    else:
        selected_date = today

    # Get month and year safely
    cal_month = get_safe_int('month', selected_date.month)
    cal_year = get_safe_int('year', selected_date.year)

    # Ensure month is within valid range 1-12
    if not (1 <= cal_month <= 12):
        cal_month = today.month

    # --- 3. CALENDAR GENERATION ---
    try:
        month_days = calendar.monthcalendar(cal_year, cal_month)
        cal_month_name = calendar.month_name[cal_month]
    except Exception:
        cal_year, cal_month = today.year, today.month
        month_days = calendar.monthcalendar(cal_year, cal_month)
        cal_month_name = calendar.month_name[cal_month]

    if cal_month == 1:
        prev_month, prev_month_year = 12, cal_year - 1
    else:
        prev_month, prev_month_year = cal_month - 1, cal_year

    if cal_month == 12:
        next_month, next_month_year = 1, cal_year + 1
    else:
        next_month, next_month_year = cal_month + 1, cal_year

    # --- 4. DATA FETCHING ---
    # Schedules for the specific selected day
    schedules_today = Schedule.objects.filter(
        doctor=request.user,
        date=selected_date
    ).order_by('start_time')

    # Monthly range for calendar dots
    month_start = date(cal_year, cal_month, 1)
    if cal_month == 12:
        month_end = date(cal_year + 1, 1, 1) - timedelta(days=1)
    else:
        month_end = date(cal_year, cal_month + 1, 1) - timedelta(days=1)

    schedules_month = Schedule.objects.filter(
        doctor=request.user,
        date__gte=month_start,
        date__lte=month_end
    )

    all_patients = PatientCoreForm.objects.all().order_by('-created_at')

    from rbac.models import TemporaryRoleDelegation
    from django.utils import timezone
    active_delegators = TemporaryRoleDelegation.objects.filter(
        delegated_to=request.user,
        is_active=True,
        start_time__lte=timezone.now(),
        end_time__gt=timezone.now()
    ).values_list('delegated_by_id', flat=True)
    doctor_ids = [request.user.id] + list(active_delegators)

    appointed_patients = PatientCoreForm.objects.select_related('appointed_doctor').filter(
        appointed_doctor_id__in=doctor_ids
    ).order_by('-created_at')

    # Apply search filter HERE, after queryset is defined
    if search_query:
        all_patients = all_patients.filter(
            Q(demographics__patient_fullname__icontains=search_query) |
            Q(hbcr_no__icontains=search_query)
        )

    total_patients = all_patients.count()
    total_appointed_patients = appointed_patients.count()
    pending_reviews = all_patients.filter(approval_status__code="pending").count()
    approved_patients = all_patients.filter(approval_status__code="approved").count()
    critical_patients = all_patients.filter(ceod_before_cancer_treatment__code="distant_metastasis").count()

    site_data = (
        PatientCoreForm.objects.values("primary_tumor_site")
        .annotate(count=Count("primary_tumor_site"))
        .order_by("-count")
    )

    labels = [i["primary_tumor_site"] for i in site_data]
    series = [i['count'] for i in site_data]

    context = {
        "is_receptionist": True,
        "appointed_patients":appointed_patients,
        
        #Chart
        'site_labels': json.dumps(labels),
        'site_series': json.dumps(series),
        
        # Calendar Navigation
        'search_query': search_query,
        'month_days': month_days,
        'cal_month': cal_month,
        'cal_year': cal_year,
        'cal_month_name': cal_month_name,
        'prev_month': prev_month,
        'prev_month_year': prev_month_year,
        'next_month': next_month,
        'next_month_year': next_month_year,
        
        # Selection Data
        'today': today,
        'selected_date': selected_date,
        
        # Schedule Data
        'schedules_today': schedules_today,
        'schedules_month': schedules_month,
        'schedules': Schedule.objects.filter(doctor=request.user).order_by('start_time'),
        
        # Statistics
        "appointed_patients":appointed_patients[:5],
        "total_appointed_patients":total_appointed_patients,
        'all_patients': all_patients[:5],
        'total_patients': total_patients,
        'pending_reviews': pending_reviews,
        'approved_patients': approved_patients,
        'critical_patients': critical_patients,
        'opd_count': schedules_today.count(),
        
    }

    return render(
        request,
        "dashboard/doctor_dashboard.html", context
    )

@login_required
def resident_home(request):
    if _role_code_for_user(request.user) != "resident":
        return redirect("accounts:login")

    today = date.today()
    search_query = request.GET.get('search', '')
    if search_query:
        patients = patients.filter(
            Q(demographics__patient_fullname__icontains=search_query) |
            Q(hbcr_no__icontains=search_query)
        )
    # --- 1. HANDLE POST REQUEST (Create Schedule) ---
    if request.method == "POST":
        title = request.POST.get('title')
        schedule_date = request.POST.get('date')
        time = request.POST.get('start_time')
        urgency = request.POST.get('urgency', 'medium')
        duration = request.POST.get('duration', 1)
        patient_id = request.POST.get('patient_id', '')

        try:
            Schedule.objects.create(
                doctor=request.user,
                title=title,
                date=schedule_date,
                start_time=time,
                urgency=urgency,
                duration_hours=duration,
                patient_id=patient_id
            )

            messages.success(request, "Schedule created successfully!")
        except Exception as e:
            messages.error(request, f"Error creating schedule: {e}")

        return redirect('dashboard:resident_home')

    # --- 2. SAFE PARAMETER PARSING (Prevention of 'NaN' errors) ---
    def get_safe_int(param_name, default_val):
        """Helper to convert GET params to int, ignoring 'NaN' or invalid strings."""
        val = request.GET.get(param_name)
        if val and val != 'NaN' and val != 'undefined':
            try:
                return int(val)
            except ValueError:
                return default_val
        return default_val

    # Get selected date safely
    date_str = request.GET.get('date')
    if date_str and date_str not in ['NaN-NaN-NaN', 'undefined']:
        try:
            selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            selected_date = today
    else:
        selected_date = today

    # Get month and year safely
    cal_month = get_safe_int('month', selected_date.month)
    cal_year = get_safe_int('year', selected_date.year)

    # Ensure month is within valid range 1-12
    if not (1 <= cal_month <= 12):
        cal_month = today.month

    # --- 3. CALENDAR GENERATION ---
    try:
        month_days = calendar.monthcalendar(cal_year, cal_month)
        cal_month_name = calendar.month_name[cal_month]
    except Exception:
        cal_year, cal_month = today.year, today.month
        month_days = calendar.monthcalendar(cal_year, cal_month)
        cal_month_name = calendar.month_name[cal_month]

    if cal_month == 1:
        prev_month, prev_month_year = 12, cal_year - 1
    else:
        prev_month, prev_month_year = cal_month - 1, cal_year

    if cal_month == 12:
        next_month, next_month_year = 1, cal_year + 1
    else:
        next_month, next_month_year = cal_month + 1, cal_year

    # --- 4. DATA FETCHING ---
    # Schedules for the specific selected day
    schedules_today = Schedule.objects.filter(
        doctor=request.user,
        date=selected_date
    ).order_by('start_time')

    # Monthly range for calendar dots
    month_start = date(cal_year, cal_month, 1)
    if cal_month == 12:
        month_end = date(cal_year + 1, 1, 1) - timedelta(days=1)
    else:
        month_end = date(cal_year, cal_month + 1, 1) - timedelta(days=1)

    schedules_month = Schedule.objects.filter(
        doctor=request.user,
        date__gte=month_start,
        date__lte=month_end
    )

    all_patients = PatientCoreForm.objects.all().order_by('-created_at')

    from rbac.models import TemporaryRoleDelegation
    from django.utils import timezone
    active_delegators = TemporaryRoleDelegation.objects.filter(
        delegated_to=request.user,
        is_active=True,
        start_time__lte=timezone.now(),
        end_time__gt=timezone.now()
    ).values_list('delegated_by_id', flat=True)
    doctor_ids = [request.user.id] + list(active_delegators)

    appointed_patients = PatientCoreForm.objects.select_related('appointed_doctor').filter(
        appointed_doctor_id__in=doctor_ids
    ).order_by('-created_at')

    # Apply search filter HERE, after queryset is defined
    if search_query:
        all_patients = all_patients.filter(
            Q(demographics__patient_fullname__icontains=search_query) |
            Q(hbcr_no__icontains=search_query)
        )

    total_patients = all_patients.count()
    total_appointed_patients = appointed_patients.count()
    pending_reviews = all_patients.filter(approval_status__code="pending").count()
    approved_patients = all_patients.filter(approval_status__code="approved").count()
    critical_patients = all_patients.filter(ceod_before_cancer_treatment__code="distant_metastasis").count()

    site_data = (
        PatientCoreForm.objects.values("primary_tumor_site")
        .annotate(count=Count("primary_tumor_site"))
        .order_by("-count")
    )

    labels = [i["primary_tumor_site"] for i in site_data]
    series = [i['count'] for i in site_data]

    context = {
        "is_receptionist": hasattr(request.user, "rbac_role_mapping") and request.user.rbac_role_mapping.role.role == "receptionist",
        "appointed_patients":appointed_patients,
        
        #Chart
        'site_labels': json.dumps(labels),
        'site_series': json.dumps(series),
        
        # Calendar Navigation
        'search_query': search_query,
        'month_days': month_days,
        'cal_month': cal_month,
        'cal_year': cal_year,
        'cal_month_name': cal_month_name,
        'prev_month': prev_month,
        'prev_month_year': prev_month_year,
        'next_month': next_month,
        'next_month_year': next_month_year,
        
        # Selection Data
        'today': today,
        'selected_date': selected_date,
        
        # Schedule Data
        'schedules_today': schedules_today,
        'schedules_month': schedules_month,
        'schedules': Schedule.objects.filter(doctor=request.user).order_by('start_time'),
        
        # Statistics
        "appointed_patients":appointed_patients[:5],
        "total_appointed_patients":total_appointed_patients,
        'all_patients': all_patients[:5],
        'total_patients': total_patients,
        'pending_reviews': pending_reviews,
        'approved_patients': approved_patients,
        'critical_patients': critical_patients,
        'opd_count': schedules_today.count(),
        
    }

    return render(
        request,
        "dashboard/doctor_dashboard.html", context
    )

@login_required
def admin_home_view(request):
    """Main dashboard for Admins with system-wide stats"""
    if _role_code_for_user(request.user) != "admin" and not request.user.is_superuser:
        messages.error(request, "Access denied. Admin only.")
        return redirect("accounts:login")

    all_users = User.objects.all().order_by("-date_joined")

    total_users = all_users.count()
    admin_count = (
        all_users.filter(role__code="admin").count()
        + all_users.filter(is_superuser=True).count()
    )
    pending_count = (
        all_users.filter(is_approved=False)
        .exclude(role__code="admin")
        .exclude(is_superuser=True)
        .count()
    )
    approved_count = all_users.filter(is_approved=True).count()

    return render(
        request,
        "dashboard/admin_home.html",
        {
            "users": all_users,
            "total_users": total_users,
            "admin_count": admin_count,
            "pending_count": pending_count,
            "approved_count": approved_count,
        },
    )


@login_required(login_url='accounts:login')
def doctor_dashboard_view(request):
    """
    Doctor Dashboard - Shows overview, statistics, calendar, and schedules.
    Robust against 'NaN' strings and invalid date formats from frontend.
    """
    today = date.today()
    search_query = request.GET.get('search', '')
    if search_query:
        patients = patients.filter(
            Q(demographics__patient_fullname__icontains=search_query) |
            Q(hbcr_no__icontains=search_query)
        )
    # --- 1. HANDLE POST REQUEST (Create Schedule) ---
    if request.method == "POST":
        title = request.POST.get('title')
        schedule_date = request.POST.get('date')
        time = request.POST.get('start_time')
        urgency = request.POST.get('urgency', 'medium')
        duration = request.POST.get('duration', 1)
        patient_id = request.POST.get('patient_id', '')

        try:
            Schedule.objects.create(
                doctor=request.user,
                title=title,
                date=schedule_date,
                start_time=time,
                urgency=urgency,
                duration_hours=duration,
                patient_id=patient_id
            )

            messages.success(request, "Schedule created successfully!")
        except Exception as e:
            messages.error(request, f"Error creating schedule: {e}")

        return redirect('dashboard:doctor_dashboard')

    # --- 2. SAFE PARAMETER PARSING (Prevention of 'NaN' errors) ---
    def get_safe_int(param_name, default_val):
        """Helper to convert GET params to int, ignoring 'NaN' or invalid strings."""
        val = request.GET.get(param_name)
        if val and val != 'NaN' and val != 'undefined':
            try:
                return int(val)
            except ValueError:
                return default_val
        return default_val

    # Get selected date safely
    date_str = request.GET.get('date')
    if date_str and date_str not in ['NaN-NaN-NaN', 'undefined']:
        try:
            selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            selected_date = today
    else:
        selected_date = today

    # Get month and year safely
    cal_month = get_safe_int('month', selected_date.month)
    cal_year = get_safe_int('year', selected_date.year)

    # Ensure month is within valid range 1-12
    if not (1 <= cal_month <= 12):
        cal_month = today.month

    # --- 3. CALENDAR GENERATION ---
    try:
        month_days = calendar.monthcalendar(cal_year, cal_month)
        cal_month_name = calendar.month_name[cal_month]
    except Exception:
        cal_year, cal_month = today.year, today.month
        month_days = calendar.monthcalendar(cal_year, cal_month)
        cal_month_name = calendar.month_name[cal_month]

    if cal_month == 1:
        prev_month, prev_month_year = 12, cal_year - 1
    else:
        prev_month, prev_month_year = cal_month - 1, cal_year

    if cal_month == 12:
        next_month, next_month_year = 1, cal_year + 1
    else:
        next_month, next_month_year = cal_month + 1, cal_year

    # --- 4. DATA FETCHING ---
    # Schedules for the specific selected day
    schedules_today = Schedule.objects.filter(
        doctor=request.user,
        date=selected_date
    ).order_by('start_time')

    # Monthly range for calendar dots
    month_start = date(cal_year, cal_month, 1)
    if cal_month == 12:
        month_end = date(cal_year + 1, 1, 1) - timedelta(days=1)
    else:
        month_end = date(cal_year, cal_month + 1, 1) - timedelta(days=1)

    schedules_month = Schedule.objects.filter(
        doctor=request.user,
        date__gte=month_start,
        date__lte=month_end
    )

    all_patients = PatientCoreForm.objects.all().order_by('-created_at')

    from rbac.models import TemporaryRoleDelegation
    from django.utils import timezone
    active_delegators = TemporaryRoleDelegation.objects.filter(
        delegated_to=request.user,
        is_active=True,
        start_time__lte=timezone.now(),
        end_time__gt=timezone.now()
    ).values_list('delegated_by_id', flat=True)
    doctor_ids = [request.user.id] + list(active_delegators)

    appointed_patients = PatientCoreForm.objects.select_related('appointed_doctor').filter(
        appointed_doctor_id__in=doctor_ids
    ).order_by('-created_at')

    # Apply search filter HERE, after queryset is defined
    if search_query:
        all_patients = all_patients.filter(
            Q(demographics__patient_fullname__icontains=search_query) |
            Q(hbcr_no__icontains=search_query)
        )

    total_patients = all_patients.count()
    total_appointed_patients = appointed_patients.count()
    pending_reviews = all_patients.filter(approval_status__code="pending").count()
    approved_patients = all_patients.filter(approval_status__code="approved").count()
    critical_patients = all_patients.filter(ceod_before_cancer_treatment__code="distant_metastasis").count()

    site_data = (
        PatientCoreForm.objects.values("primary_tumor_site")
        .annotate(count=Count("primary_tumor_site"))
        .order_by("-count")
    )

    labels = [i["primary_tumor_site"] for i in site_data]
    series = [i['count'] for i in site_data]

    context = {
        "is_receptionist": hasattr(request.user, "rbac_role_mapping") and request.user.rbac_role_mapping.role.role == "receptionist",
        #Chart
        
        'site_labels': json.dumps(labels),
        'site_series': json.dumps(series),
        
        # Calendar Navigation
        'search_query': search_query,
        'month_days': month_days,
        'cal_month': cal_month,
        'cal_year': cal_year,
        'cal_month_name': cal_month_name,
        'prev_month': prev_month,
        'prev_month_year': prev_month_year,
        'next_month': next_month,
        'next_month_year': next_month_year,
        
        # Selection Data
        'today': today,
        'selected_date': selected_date,
        
        # Schedule Data
        'schedules_today': schedules_today,
        'schedules_month': schedules_month,
        'schedules': Schedule.objects.filter(doctor=request.user).order_by('start_time'),
        
        # Statistics
        "appointed_patients":appointed_patients[:5],
        "total_appointed_patients":total_appointed_patients,
        'all_patients': all_patients[:5],
        'total_patients': total_patients,
        'pending_reviews': pending_reviews,
        'approved_patients': approved_patients,
        'critical_patients': critical_patients,
        'opd_count': schedules_today.count(),
        
    }

    return render(request, "dashboard/doctor_dashboard.html", context)

@login_required
@hide_ids_in_url({'patient_id': 'patient_id'}, model_classes={'patient_id': PatientCoreForm})
def patient_dashboard_view(request, patient_id, section=None):
    if not (_role_code_for_user(request.user) in ["doctor", "admin", "resident"] or request.user.is_superuser):
        if _role_code_for_user(request.user) == "receptionist":
            return redirect("dashboard:receptionist_dashboard")
        messages.error(request, "Access denied.")
        return redirect("accounts:login")

    patient   = get_object_or_404(PatientCoreForm, id=patient_id)
    core_form = patient

    # Track recently visited patients in the session
    recent = request.session.get('recent_patients', [])
    recent = [p for p in recent if p.get('id') != patient.id]
    recent.insert(0, {
        'id': patient.id,
        'name': patient.full_name or "Unnamed Patient",
        'hbcr_no': patient.hbcr_no or "N/A"
    })
    request.session['recent_patients'] = recent[:5]


    # ── Save a new department remark ────────────────────────────────────────
    if request.method == "POST" and request.POST.get("action") == "save_dept_remark":
        remark_text = request.POST.get("remarks", "").strip()
        doctor_dept = getattr(request.user, "department", None)

        if not remark_text:
            messages.error(request, "Remark cannot be empty.")
        elif not doctor_dept or doctor_dept.name not in ["Medicine", "Radiology", "Surgery"]:
            messages.error(request, "Your department is not authorised to add remarks.")
        else:
            DepartmentSummary.objects.create(
                patient=patient,
                department=doctor_dept,
                created_by=request.user,
                remarks=remark_text,
            )
            messages.success(request, f"{doctor_dept.name} remark saved successfully.")
        return redirect("dashboard:patient_dashboard")

    # ── Build context ────────────────────────────────────────────────────────
    day_care_history  = DayCareAdmission.objects.filter(patient=patient).order_by('-admission_date')
    follow_up_history = FollowupVisitForm.objects.filter(patient=patient).order_by('-date_of_followup')
    latest_follow_up  = follow_up_history.first()
    
    # Extract the most recent valid next visit date from followups
    next_visit = follow_up_history.exclude(next_visit_date__isnull=True).order_by('-date_of_followup').first()

    all_summaries     = DepartmentSummary.objects.filter(patient=patient).select_related('created_by')

    from surgery.models import Surgery
    from radiation_therapy.models import RadiationTherapy
    from chemo_chart.models import ChemoChartMaster

    latest_surgery = Surgery.objects.filter(patient=patient).order_by('-submitted_at').first()
    latest_rt = RadiationTherapy.objects.filter(patient=patient).order_by('-submitted_at').first()

    timeline_events = []

    # 0. Initial Diagnosis
    diag_date = patient.date_of_first_diagnosis or patient.date_reg
    if diag_date:
        timeline_events.append({
            'type': 'diagnosis',
            'date': diag_date,
            'title': "Initial Diagnosis",
            'desc': {
                'primary_site': patient.primary_site_description or "N/A",
                'stage': patient.composite_stage or "N/A",
                'facility': patient.name_of_the_facility or "N/A",
                'details': f"Diagnosis made at {patient.name_of_the_facility or 'Unknown Facility'}.",
            }
        })

    # 1. Follow-ups
    for visit in follow_up_history:
        v_date = visit.date_of_followup
        if not v_date:
            continue
        
        disease_status = "N/A"
        if visit.disease_event_type:
            disease_status = visit.disease_event_type.label
        elif visit.response_assessment:
            disease_status = visit.response_assessment.label

        timeline_events.append({
            'type': 'followup',
            'date': v_date,
            'title': f"Follow-up Visit #{visit.visit_no or ''}",
            'desc': {
                'vital_status': "Dead" if visit.date_of_death else "Alive",
                'disease_status': disease_status,
                'treatment_given': visit.treatment_given or "N/A",
                'observation': visit.clinical_summary or visit.symptoms or visit.exam_findings or "N/A",
            }
        })

    # 2. Surgery
    surgeries = Surgery.objects.filter(patient=patient).order_by('-submitted_at')
    for surg in surgeries:
        s_date = surg.surgery_date or (surg.submitted_at.date() if surg.submitted_at else None)
        if not s_date:
            continue
        timeline_events.append({
            'type': 'surgery',
            'date': s_date,
            'title': surg.surgery_name or "Surgical Procedure",
            'desc': {
                'surgeon': surg.surgeon_name or "N/A",
                'asa_grade': surg.get_asa_grade_display() if surg.asa_grade else "N/A",
                'post_op_ward': surg.post_op_ward or "N/A",
                'details': f"Diagnosis: {surg.diagnosis or 'N/A'}. Anesthesia: {surg.anesthesia_type or 'N/A'}.",
            }
        })

    # 3. Radiation Therapy
    rts = RadiationTherapy.objects.filter(patient=patient).order_by('-submitted_at')
    for rt in rts:
        rt_date = rt.treatment_start_date or (rt.submitted_at.date() if rt.submitted_at else None)
        if not rt_date:
            continue
        timeline_events.append({
            'type': 'rt',
            'date': rt_date,
            'title': f"Radiation Therapy Course (RT#{rt.rt_number})",
            'desc': {
                'rt_number': rt.rt_number,
                'protocol': rt.get_protocol_display(),
                'technique': f"{rt.technique or 'N/A'} ({rt.energy or 'N/A'})",
                'details': f"Total Dose: {rt.total_dose or 'N/A'} Gy, fractions: {rt.fractions or 0}x{rt.fraction_size or 'N/A'} Gy. Immobilization: {rt.immobilization_used or 'N/A'}.",
            }
        })

    # 4. Chemotherapy Chart
    chemos = ChemoChartMaster.objects.filter(patient=patient).prefetch_related('drug_rows', 'protocol_name').order_by('-administration_date', '-created_at')
    for chemo in chemos:
        c_date = chemo.administration_date or (chemo.created_at.date() if chemo.created_at else None)
        if not c_date:
            continue
        drugs_list = [d.name for d in chemo.drug_rows.all() if d.name]
        drugs_str = ", ".join(drugs_list) if drugs_list else "None recorded"
        protocol_lbl = chemo.protocol_name.label if chemo.protocol_name else (chemo.protocol_tumour or "N/A")
        timeline_events.append({
            'type': 'chemo',
            'date': c_date,
            'title': f"Chemotherapy Cycle #{chemo.cycle_number or ''}",
            'desc': {
                'treating_physician': chemo.treating_physician or "N/A",
                'ward': chemo.ward or "N/A",
                'details': f"Protocol: {protocol_lbl}. Drugs: {drugs_str}.",
            }
        })

    # Sort all events by date descending
    timeline_events.sort(key=lambda x: x['date'], reverse=True)

    return render(request, 'dashboard/patient_dashboard.html', {
        'patient':                          patient,
        'section':                          section,
        'follow_up_history':                follow_up_history,
        'latest_follow_up':                 latest_follow_up,
        'next_visit':                       next_visit,
        'medicine_summaries':               all_summaries.filter(department__name="Medicine"),
        'radiology_summaries':              all_summaries.filter(department__name="Radiology"),
        'surgery_summaries':                all_summaries.filter(department__name="Surgery"),
        'all_summaries':                    all_summaries,
        'timeline_events':                  timeline_events,
        'user_dept':                        request.user.department.name.strip().title() if getattr(request.user, 'department', None) else '',
        'rt_data':                          latest_rt,
        'latest_surgery':                   latest_surgery,
        'gender_options':                   Gender.objects.all().order_by("id"),
        'maritalstatus_options':            MaritalStatus.objects.all().order_by("id"),
        'hbsag_options':                    RHBsAg.objects.all().order_by("id"),
        'antihcv_options':                  RAntiHCV.objects.all().order_by("id"),
        'hiv_options':                      RHIV.objects.all().order_by("id"),
        'laterality_options':               Laterality.objects.all().order_by("id"),
        'clinical_stage_options':           RClinicalStage.objects.all().order_by("id"),
        'imdc_risk_score_options':          RIMDCRiskScore.objects.all().order_by("id"),
        'ecog_status_options':              ECOGStatus.objects.all().order_by("id"),
        'differential_grade_options':       RDifferentiationGrade.objects.all().order_by("id"),
        'primary_imaging_modality_options': RPrimaryImagingModality.objects.all().order_by("id"),
        'surgery_performed_options':        RSurgeryPerformed.objects.all().order_by("id"),
        'radiation_technique_options':      RRadiationTechnique.objects.all().order_by("id"),
        'line_of_therapy_options':          RLineofTherapy.objects.all().order_by("id"),
        'ici_agent_options':                RICIAgent.objects.all().order_by("id"),
        'followup_frequency_options':       RFollowUpFrequency.objects.all().order_by("id"),
        'informed_consent_obtained_options':RInformedConsentObtained.objects.all().order_by("id"),
        'palliative_care_referral_options': RPalliativeCareReferral.objects.all().order_by("id"),
        'laterality_paired_options':        LateralityPairedSite.objects.all().order_by("id"),
        'treatment_main_options':           RTreatmentMain.objects.all().order_by("id"),
        'treatment_sub_options':            RTreatmentSub.objects.all().order_by("id"),
        'clinical_trail_options':           RClinicalTrail.objects.all().order_by("id"),
        'lymphovascular_invasion_options':  RLymphovascularInvasion.objects.all().order_by("id"),
        'perineural_invasion_options':      RPerineuralInvasion.objects.all().order_by("id"),
        'surgical_margins_options':         RSurgicalMargins.objects.all().order_by("id"),
        'msi_status_options':               RMSIStatus.objects.all().order_by("id"),
        'her2_status_options':              RHER2Status.objects.all().order_by("id"),
        'egfr_mutation_options':            REGFRMutation.objects.all().order_by("id"),
        'alk_fusion_options':               RALKFusion.objects.all().order_by("id"),
        'ros1_fusion_options':              RROS1Fusion.objects.all().order_by("id"),
        'kras_mutation_options':            RKRASMutation.objects.all().order_by("id"),
        'braf_mutation_options':            RBRAFMutation.objects.all().order_by("id"),
        'surgical_intent_options':          RSurgicalIntent.objects.all().order_by("id"),
        'lymph_node_dissection_options':    RLymphNodeDissection.objects.all().order_by("id"),
        'radiation_given_options':          RRadiationGiven.objects.all().order_by("id"),
        'ici_frequency_options':            RICIFrequency.objects.all().order_by("id"),
    })





# ############################################################
# # REGISTRY REVIEW PANEL
# # ############################################################

@login_required
def all_patients_view(request):
    if _role_code_for_user(request.user) not in ["doctor", "resident", "receptionist", "admin"] and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect("dashboard:doctor_dashboard")
        
    patients = PatientCoreForm.objects.filter().order_by("-created_at")

    search_query = request.GET.get("search", "")
    if search_query:
        patients = patients.filter(
            Q(demographics__patient_fullname__icontains=search_query) | Q(hbcr_no__icontains=search_query)
        )

    # ↓ Filter via FK code traversal
    pending_count = patients.filter(approval_status__code="pending").count()
    approved_count = patients.filter(approval_status__code="approved").count()

    from datetime import date

    month_count = patients.filter(
        date_reg__year=date.today().year, date_reg__month=date.today().month
    ).count()

    paginator = Paginator(patients, 20)
    page_number = request.GET.get('page', 1)
    try:
        patients_page = paginator.page(page_number)
    except (EmptyPage, PageNotAnInteger):
        patients_page = paginator.page(1)

    return render(
        request,
        "dashboard/all_patients.html",
        {
            "patients": patients_page,
            "search_query": search_query,
            "pending_count": pending_count,
            "approved_count": approved_count,
            "month_count": month_count,
        },
    )


# ############################################################
# # SUPERUSER-USER-MANAGEMENT
# ############################################################

@login_required
def get_unread_messages(request):
    from .models import Message
    from django.db.models import Count
    
    # Get total unread count
    total_unread = Message.objects.filter(receiver=request.user, is_read=False).count()
    
    # Get unread count per sender
    unread_per_sender = Message.objects.filter(
        receiver=request.user, is_read=False
    ).values('sender_id').annotate(count=Count('id'))
    
    # Map to dictionary {sender_id: count}
    unread_map = {item['sender_id']: item['count'] for item in unread_per_sender}
    
    return JsonResponse({
        'total_unread': total_unread,
        'unread_per_sender': unread_map
    })

@login_required
def search_users_for_chat(request):
    query = request.GET.get('q', '')
    if not query:
        from .models import Message
        # Get recent chats
        recent_messages = Message.objects.filter(
            Q(sender=request.user) | Q(receiver=request.user)
        ).order_by('-timestamp')
        
        user_ids = []
        for msg in recent_messages:
            uid = msg.sender_id if msg.receiver_id == request.user.id else msg.receiver_id
            if uid not in user_ids:
                user_ids.append(uid)
            if len(user_ids) >= 10:
                break
                
        users = []
        for uid in user_ids:
            try:
                users.append(CustomUser.objects.get(id=uid))
            except CustomUser.DoesNotExist:
                pass
    else:
        users = CustomUser.objects.filter(
            Q(username__icontains=query) | Q(email__icontains=query),
            is_active=True
        ).exclude(id=request.user.id)[:10]
    
    users_data = []
    for u in users:
        role_label = u.role.label if u.role else "Staff"
        users_data.append({
            'id': u.id,
            'name': u.username,
            'role': role_label,
            'avatar': u.avatar_url if hasattr(u, 'avatar_url') else None
        })
    return JsonResponse({'users': users_data})

@login_required
def get_chat_history(request, user_id):
    from .models import Message
    other_user = get_object_or_404(CustomUser, id=user_id)
    
    messages = Message.objects.filter(
        (Q(sender=request.user) & Q(receiver=other_user)) |
        (Q(sender=other_user) & Q(receiver=request.user))
    ).order_by('timestamp')
    
    # Mark messages from other user as read
    Message.objects.filter(sender=other_user, receiver=request.user, is_read=False).update(is_read=True)
    
    msg_data = []
    for msg in messages:
        msg_data.append({
            'id': msg.id,
            'sender_id': msg.sender.id,
            'content': msg.content,
            'timestamp': msg.timestamp.strftime("%I:%M %p"),
            'is_read': msg.is_read
        })
        
    return JsonResponse({'messages': msg_data})

@login_required
@require_http_methods(["POST"])
def send_message(request):
    from .models import Message
    try:
        data = json.loads(request.body)
        receiver_id = data.get('receiver_id')
        content = data.get('content', '').strip()
        
        if not receiver_id or not content:
            return JsonResponse({'error': 'Invalid data'}, status=400)
            
        receiver = get_object_or_404(CustomUser, id=receiver_id)
        msg = Message.objects.create(
            sender=request.user,
            receiver=receiver,
            content=content
        )
        
        return JsonResponse({
            'success': True,
            'message': {
                'id': msg.id,
                'sender_id': msg.sender.id,
                'content': msg.content,
                'timestamp': msg.timestamp.strftime("%I:%M %p")
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@user_passes_test(lambda u: u.is_superuser)
def toggle_status(request, user_id):
    target_user = get_object_or_404(User, id=user_id)

    if target_user == request.user:
        messages.error(request, "Safety Lock: You cannot deactivate your own account.")
    else:
        target_user.is_active = not target_user.is_active
        target_user.save()
        status = "activated" if target_user.is_active else "deactivated"
        messages.success(request, f"User {target_user.username} has been {status}.")

    return redirect(request.META.get("HTTP_REFERER", "dashboard:admin_home"))


@login_required
@user_passes_test(lambda u: u.is_superuser)
def edit_user(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    if request.method == "POST":
        target_user.first_name = request.POST.get("first_name", target_user.first_name)
        target_user.last_name = request.POST.get("last_name", target_user.last_name)
        target_user.username = f"{target_user.first_name} {target_user.last_name}"
        target_user.email = request.POST.get("email")
        target_user.is_superuser = "is_admin" in request.POST
        target_user.save()
        messages.success(request, f"Profile for {target_user.first_name} {target_user.last_name} updated.")
        return redirect("dashboard:admin_home")

    return render(request, "dashboard/user_edit.html", {"target_user": target_user})


@login_required
@user_passes_test(lambda u: u.is_superuser)
def delete_user(request, user_id):
    """Permanently remove a user"""
    target_user = get_object_or_404(User, id=user_id)
    if target_user == request.user:
        messages.error(request, "Safety Lock: You cannot delete your own account.")
    else:
        username = target_user.username
        target_user.delete()
        messages.success(request, f"User {username} successfully removed.")
    return redirect("dashboard:admin_home")


# ############################################################
# # USER-HOME-AND-SESSION-CONTROLS
# ############################################################


@login_required
def user_home_view(request):

    """Legacy redirect — routes each role to their correct home."""
    if request.user.is_superuser or _role_code_for_user(request.user) == "admin":
        return redirect("dashboard:admin_home")
    elif _role_code_for_user(request.user) == "doctor":
        return redirect("dashboard:doctor_dashboard")
    elif _role_code_for_user(request.user) == "resident":
        return redirect("dashboard:resident_home")
    elif _role_code_for_user(request.user) == "receptionist":
        return redirect("dashboard:receptionist_dashboard")
    else:
        # Fallback for unknown roles
        return redirect("accounts:login")
    
    is_doctor = _role_code_for_user(request.user) == "doctor"
    today = timezone.now().date()
    
    # Check if the request is an AJAX call (clicking calendar/arrows) 
    # or a hard browser refresh (F5)
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    # --- 1. HANDLE SAVING NEW SCHEDULE (POST) ---
    if request.method == "POST" and is_doctor:
        title = request.POST.get("title")
        p_id = request.POST.get("patient_id", "")
        date_val = request.POST.get("date")
        time_val = request.POST.get("start_time")
        urgency_code = request.POST.get("urgency", "low")
        duration = request.POST.get("duration", 1)

        if title and date_val and time_val:
            Schedule.objects.create(
                doctor=request.user,
                title=title,
                patient_id=p_id, 
                date=date_val,
                start_time=time_val,
                urgency=urgency,
                duration_hours=int(duration)
            )
            messages.success(request, "Schedule saved!")
            return redirect(f"{request.path}?date={date_val}")

    # --- 2. HANDLE NAVIGATION (GET) ---
    date_param = request.GET.get("date")
    month_param = request.GET.get("month")
    year_param = request.GET.get("year")

    if not is_ajax:
        selected_date = today
    else:
        if date_param:
            try:
                selected_date = datetime.strptime(date_param, '%Y-%m-%d').date()
            except:
                selected_date = today
        else:
            selected_date = today

    cal_month = int(month_param) if month_param else selected_date.month
    cal_year = int(year_param) if year_param else selected_date.year

    # --- 3. FETCH DOCTOR DATA ---
    schedules_today = []
    schedules_month = []
    opd_count = 0
    pending_reviews = 0
    total_users = User.objects.count()

    if is_doctor:
        # Get appointments for the specific chosen day
        schedules_today = Schedule.objects.filter(
            doctor=request.user, 
            date=selected_date
        ).order_by('start_time')
        
        # Calculate OPD count for the cards
        opd_count = schedules_today.count()

        schedules_month = Schedule.objects.filter(
            doctor=request.user, 
            date__month=cal_month, 
            date__year=cal_year
        )
        
        pending_reviews = PatientCoreForm.objects.filter(approval_status='pending').count()

    # --- 4. CALCULATE NAVIGATION ARROWS ---
    # Day Navigation
    prev_day_str = (selected_date - timedelta(days=1)).strftime('%Y-%m-%d')
    next_day_str = (selected_date + timedelta(days=1)).strftime('%Y-%m-%d')

    if cal_month == 1:
        prev_m, prev_m_y = 12, cal_year - 1
    else:
        prev_m, prev_m_y = cal_month - 1, cal_year

    if cal_month == 12:
        next_m, next_m_y = 1, cal_year + 1
    else:
        next_m, next_m_y = cal_month + 1, cal_year

    cal_gen = calendar.Calendar(firstweekday=0)
    month_days = cal_gen.monthdayscalendar(cal_year, cal_month)
    cal_month_name = calendar.month_name[cal_month]

    # --- 6. CONSTRUCT FINAL CONTEXT ---
    context = {
        'is_doctor': is_doctor,
        'today': today,
        'selected_date': selected_date,
        
        # Stats
        'opd_count': opd_count,
        'total_users': total_users,
        'pending_reviews': pending_reviews,
        
        # Data
        'schedules_today': schedules_today,
        'schedules_month': schedules_month,
        
        # Calendar Data
        'month_days': month_days,
        'cal_month': cal_month,
        'cal_year': cal_year,
        'cal_month_name': cal_month_name,
        
        # Day Arrows
        'prev_day_str': prev_day_str,
        'next_day_str': next_day_str,
        
        # Month Arrows
        'prev_month': prev_m,
        'prev_month_year': prev_m_y,
        'next_month': next_m,
        'next_month_year': next_m_y,
    }

    """
    Switchboard view: 
    - Admins see Stats & Activity Log.
    - Staff see the 32-item Registry Form.
    """
    is_admin = _role_code_for_user(request.user) == 'admin' or request.user.is_superuser
    context = {'is_admin': is_admin}

    if is_admin:
        # 1. Statistics for Dashboard Cards
        context['core_stats'] = PatientCoreForm.objects.aggregate(
            total=Count('id'),
            pending=Count('id', filter=Q(approval_status='pending')),
            approved=Count('id', filter=Q(approval_status='approved')),
            rejected=Count('id', filter=Q(approval_status='rejected'))
        )
        context['followup_stats'] = FollowupVisitClinical.objects.aggregate(
            total=Count('id'),
            pending=Count('id', filter=Q(scans_plan__approval_status__code='pending')),
            approved=Count('id', filter=Q(scans_plan__approval_status__code='approved')),
            rejected=Count('id', filter=Q(scans_plan__approval_status__code='rejected'))
        )
        context['staff_count'] = User.objects.filter(role='staff').count()
        context['total_users'] = User.objects.count()

        recent_core = (
            PatientCoreForm.objects.all()
            .select_related("submitted_by")
            .order_by("-updated_at")[:5]
            .annotate(form_type=Value("core", output_field=CharField()))
        )
        recent_followup = (
            FollowupVisitClinical.objects.all()
            .select_related("submitted_by")
            .order_by("-created_at")[:5]
            .annotate(form_type=Value("followup", output_field=CharField()))
        )

        all_submissions = sorted(
            list(recent_core) + list(recent_followup),
            key=lambda x: x.updated_at if hasattr(x, "updated_at") else x.created_at,
            reverse=True,
        )

        context["recent_submissions"] = all_submissions
        context["followup_history"] = []
    else:
        core_form = PatientCoreForm()
        followup_history = []

        context["core_form"] = core_form
        context["followup_history"] = followup_history
        context["core_submitted"] = request.session.get("core_submitted", False)
        context["recent_submissions"] = []

        # Pass schedule / calendar context for doctor view
        context.update(
            {
                "is_doctor": is_doctor,
                "today": today,
                "selected_date": selected_date,
                "opd_count": opd_count,
                "total_users": total_users,
                "pending_reviews": pending_reviews,
                "schedules_today": schedules_today,
                "schedules_month": schedules_month,
                "month_days": month_days,
                "cal_month": cal_month,
                "cal_year": cal_year,
                "cal_month_name": cal_month_name,
                "prev_day_str": prev_day_str,
                "next_day_str": next_day_str,
                "prev_month": prev_m,
                "prev_month_year": prev_m_y,
                "next_month": next_m,
                "next_month_year": next_m_y,
                # Lookup querysets for schedule urgency dropdown
                "urgency_options": ScheduleUrgency.objects.all(),
            }
        )

    return render(request, "dashboard/doctor_dashboard.html", context)


@login_required
def ui_kit_view(request):
    return render(request, "dashboard/ui-kit.html")


def landing_page(request):
    return render(request, "dashboard/landing.html")


@login_required
def get_schedules_api(request):
    date_str = request.GET.get("date")

    if not date_str:
        return JsonResponse({"error": "Date parameter required"}, status=400)

    try:
        selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return JsonResponse({'error': 'Invalid date format. Use YYYY-MM-DD'}, status=400)
    
    # Import your Schedule model (adjust the import based on your project structure)
    # from .models import Schedule
    
    # Fetch schedules for the selected date
    schedules_for_date = Schedule.objects.filter(
        doctor=request.user,
        date=selected_date
    ).order_by('start_time')
    
    # Fetch all schedules for the current month (for calendar dots)
    month_start = selected_date.replace(day=1)
    if selected_date.month == 12:
        month_end = selected_date.replace(year=selected_date.year + 1, month=1, day=1) - timedelta(days=1)
    else:
        month_end = selected_date.replace(month=selected_date.month + 1, day=1) - timedelta(days=1)
    
    schedules_month = Schedule.objects.filter(
        doctor=request.user,
        date__gte=month_start,
        date__lte=month_end
    )
    
    # Format schedules for the selected date
    schedules_list = []
    for schedule in schedules_for_date:
        schedules_list.append({
            'id': schedule.id,
            'title': schedule.title,
            'patient_id': schedule.patient_id if hasattr(schedule, 'patient_id') else '',
            'date': schedule.date.strftime('%Y-%m-%d'),
            'start_time': schedule.start_time.strftime('%H:%M'),
            'urgency': schedule.urgency if hasattr(schedule, 'urgency') else 'medium',
            'duration_hours': schedule.duration_hours if hasattr(schedule, 'duration_hours') else 1,
        })
    
    # Format month schedules for calendar dots
    month_schedules_list = []
    for schedule in schedules_month:
        month_schedules_list.append({
            'date': schedule.date.strftime('%Y-%m-%d'),
            'urgency': schedule.urgency if hasattr(schedule, 'urgency') else 'medium',
        })
    
    return JsonResponse({
        'schedules': schedules_list,
        'month_schedules': month_schedules_list,
        'selected_date': date_str
    })

@login_required
@require_http_methods(["POST"])
def create_schedule(request):
    """
    Create a new schedule - handles both AJAX and regular requests
    """
    try:
        title = request.POST.get('title')
        patient_id = request.POST.get('patient_id', '')
        date_str = request.POST.get('date')
        start_time_str = request.POST.get('start_time')
        duration = int(request.POST.get('duration', 1))
        urgency = request.POST.get('urgency', 'medium')
        
        if not all([title, date_str, start_time_str]):
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'Missing required fields'
                }, status=400)
            else:
                messages.error(request, 'Missing required fields')
                return redirect('dashboard:user_home')
        
        from datetime import datetime
        date = datetime.strptime(date_str, '%Y-%m-%d').date()
        start_time = datetime.strptime(start_time_str, '%H:%M').time()
        
        schedule = Schedule.objects.create(
            doctor=request.user,
            title=title,
            patient_id=patient_id,
            date=date,
            start_time=start_time,
            duration_hours=duration,
            urgency=urgency
        )
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'schedule_id': schedule.id,
                'message': 'Schedule created successfully'
            })
        else:
            messages.success(request, 'Schedule created successfully!')
            return redirect('dashboard:user_home')
            
    except Exception as e:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)
        else:
            messages.error(request, f'Error creating schedule: {str(e)}')
            return redirect('dashboard:user_home')

@login_required
def get_calendar_api(request):
    """
    API endpoint to get calendar data for a specific month
    Returns JSON with calendar layout and schedules
    """
    import calendar
    from datetime import date, datetime, timedelta
    from django.http import JsonResponse
    
    try:
        # Get parameters
        month = int(request.GET.get('month'))
        year = int(request.GET.get('year'))
        selected_date_str = request.GET.get('date', '')
        
        # Parse selected date
        if selected_date_str:
            selected_date = datetime.strptime(selected_date_str, '%Y-%m-%d').date()
        else:
            selected_date = date.today()
        
        # Get today's date
        today = date.today()
        
        # Get month name
        month_name = calendar.month_name[month]
        
        # Generate calendar for the month
        cal = calendar.monthcalendar(year, month)
        
        # Get schedules for this month
        month_start = date(year, month, 1)
        if month == 12:
            month_end = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            month_end = date(year, month + 1, 1) - timedelta(days=1)
        
        schedules_month = Schedule.objects.filter(
            doctor=request.user,
            date__gte=month_start,
            date__lte=month_end
        )
        
        # Format schedules
        schedules_list = [
            {
                'date': s.date.strftime('%Y-%m-%d'),
                'urgency': getattr(s, 'urgency', 'medium'),
            }
            for s in schedules_month
        ]
        
        # Calculate previous and next month
        if month == 1:
            prev_month = 12
            prev_year = year - 1
        else:
            prev_month = month - 1
            prev_year = year
        
        if month == 12:
            next_month = 1
            next_year = year + 1
        else:
            next_month = month + 1
            next_year = year
        
        return JsonResponse({
            'month': month,
            'year': year,
            'month_name': month_name,
            'weeks': cal,
            'schedules': schedules_list,
            'selected_day': selected_date.day,
            'selected_month': selected_date.month,
            'selected_year': selected_date.year,
            'today_day': today.day,
            'today_month': today.month,
            'today_year': today.year,
            'prev_month': prev_month,
            'prev_year': prev_year,
            'next_month': next_month,
            'next_year': next_year,
        })
        
    except Exception as e:
        return JsonResponse({
            'error': str(e)
        }, status=500)

@login_required
@require_http_methods(["POST"])
def edit_schedule(request):
    """
    Edit an existing schedule - handles both AJAX and regular requests
    """
    # Import your Schedule model
    # from .models import Schedule
    
    try:
        schedule_id = request.POST.get('schedule_id')
        
        if not schedule_id:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'Schedule ID required'
                }, status=400)
            else:
                messages.error(request, 'Schedule ID required')
                return redirect('dashboard:user_home')
        
        try:
            schedule = Schedule.objects.get(id=schedule_id, doctor=request.user)
        except Schedule.DoesNotExist:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'Schedule not found'
                }, status=404)
            else:
                messages.error(request, 'Schedule not found')
                return redirect('dashboard:user_home')
        
        # Update fields
        schedule.title = request.POST.get('title', schedule.title)
        schedule.patient_id = request.POST.get('patient_id', '')
        
        date_str = request.POST.get('date')
        if date_str:
            from datetime import datetime
            schedule.date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        start_time_str = request.POST.get('start_time')
        if start_time_str:
            from datetime import datetime
            schedule.start_time = datetime.strptime(start_time_str, '%H:%M').time()
        
        duration = request.POST.get('duration')
        if duration:
            schedule.duration_hours = int(duration)
        
        urgency = request.POST.get('urgency')
        if urgency:
            schedule.urgency = urgency
        
        schedule.save()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Schedule updated successfully'
            })
        else:
            messages.success(request, 'Schedule updated successfully!')
            return redirect('dashboard:user_home')
            
    except Exception as e:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)
        else:
            messages.error(request, f'Error updating schedule: {str(e)}')
            return redirect('dashboard:user_home')

@login_required
@require_http_methods(["POST", "GET"])  # Allow both for backward compatibility
def delete_schedule(request, schedule_id):
    """
    Delete a schedule - handles both AJAX and regular requests
    """
    # Import your Schedule model
    # from .models import Schedule
    
    try:
        # Get the schedule
        schedule = Schedule.objects.get(id=schedule_id, doctor=request.user)
        schedule.delete()
        
        # Check if it's an AJAX request
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            # Return JSON for AJAX requests
            return JsonResponse({
                'success': True,
                'message': 'Schedule deleted successfully'
            })
        else:
            # Redirect for regular requests (backward compatibility)
            messages.success(request, 'Schedule deleted successfully!')
            return redirect('dashboard:user_home')
            
    except Schedule.DoesNotExist:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'error': 'Schedule not found'
            }, status=404)
        else:
            messages.error(request, 'Schedule not found')
            return redirect('dashboard:user_home')
            
    except Exception as e:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)
        else:
            messages.error(request, f'Error deleting schedule: {str(e)}')
            return redirect('dashboard:user_home')
@hide_ids_in_url({'user_id': 'user_id'})
def profile(request, user_id):
    from rbac.models import TemporaryRoleDelegation, RoleMaster, UserRoleMapping
    from accounts.models import ProfileChangeRequest
    from django.contrib.auth.hashers import make_password
    
    user = get_object_or_404(CustomUser, id=user_id)
    if request.user.id != user.id and not request.user.is_superuser:
        messages.error(request, "Permission denied. You can only view/edit your own profile.")
        return redirect("dashboard:user_home")

    if request.method == "POST":
        updated = False
        if "profile_image" in request.FILES:
            import time
            if user.profile_image:
                try:
                    user.profile_image.delete(save=False)
                except Exception:
                    pass
            
            uploaded_file = request.FILES["profile_image"]
            ext = uploaded_file.name.split('.')[-1]
            uploaded_file.name = f"user_{user.id}_{int(time.time())}.{ext}"
            
            user.profile_image = uploaded_file
            user.save()
            messages.success(request, "Profile photo updated successfully!")
            updated = True
            
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        mobile_number = request.POST.get("mobile_number", "").strip()
        email = request.POST.get("email", "").strip()
        new_password = request.POST.get("new_password", "")
        confirm_password = request.POST.get("confirm_password", "")
        
        has_changes = False
        
        # Check if requested values are different from current or if a password change is requested
        if first_name and first_name != user.first_name: has_changes = True
        if last_name and last_name != user.last_name: has_changes = True
        if mobile_number and mobile_number != user.mobile_number: has_changes = True
        if email and email != user.email: has_changes = True
        if new_password: has_changes = True
        
        if has_changes:
            if new_password and new_password != confirm_password:
                messages.error(request, "Passwords do not match!")
                return redirect("dashboard:profile", user_id=user.id)
                
            pwd_hash = make_password(new_password) if new_password else None
            
            ProfileChangeRequest.objects.create(
                user=user,
                first_name=first_name if first_name != user.first_name else None,
                last_name=last_name if last_name != user.last_name else None,
                mobile_number=mobile_number if mobile_number != user.mobile_number else None,
                email=email if email != user.email else None,
                new_password_hash=pwd_hash
            )
            messages.success(request, "Profile change request submitted and is pending admin approval.")
            
        elif not updated:
            messages.info(request, "No changes detected.")
            
        return redirect("dashboard:profile", user_id=user.id)

    return render(request, 'dashboard/profile.html', {"edit_user": user})


@login_required
def all_appointed_patients(request):
    if _role_code_for_user(request.user) not in ["doctor", "resident"] and not request.user.is_superuser:
        messages.error(request, "Access denied.")
        return redirect("dashboard:doctor_dashboard")
        
    from rbac.models import TemporaryRoleDelegation
    from django.utils import timezone
    active_delegators = TemporaryRoleDelegation.objects.filter(
        delegated_to=request.user,
        is_active=True,
        start_time__lte=timezone.now(),
        end_time__gt=timezone.now()
    ).values_list('delegated_by_id', flat=True)
    doctor_ids = [request.user.id] + list(active_delegators)

    patients = PatientCoreForm.objects.select_related('appointed_doctor').filter(
        appointed_doctor_id__in=doctor_ids
    ).order_by('-created_at')
    
    search_query = request.GET.get("search", "")
    if search_query:
        patients = patients.filter(
            Q(demographics__patient_fullname__icontains=search_query) | Q(hbcr_no__icontains=search_query)
        )

    # ↓ Filter via FK code traversal
    pending_count = patients.filter(approval_status__code="pending").count()
    approved_count = patients.filter(approval_status__code="approved").count()

    from datetime import date

    month_count = patients.filter(
        date_reg__year=date.today().year, date_reg__month=date.today().month
    ).count()

    paginator = Paginator(patients, 20)
    page_number = request.GET.get('page', 1)
    try:
        patients_page = paginator.page(page_number)
    except (EmptyPage, PageNotAnInteger):
        patients_page = paginator.page(1)

    return render(
        request,
        "dashboard/all_appointed_patients.html",
        {
            "patients": patients_page,
            "search_query": search_query,
            "pending_count": pending_count,
            "approved_count": approved_count,
            "month_count": month_count,
        },
    )


# ═════════════════════════════════════════════════════════════════════════════
# GLOBAL PATIENT AUTOCOMPLETE SEARCH API
# ═════════════════════════════════════════════════════════════════════════════
@require_http_methods(["GET"])
@login_required
def global_patient_search_api(request):
    """
    Returns filtered patients matching full name or HBCR number.
    """
    query = request.GET.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse([], safe=False)
    
    patients = PatientCoreForm.objects.filter(
        Q(demographics__patient_fullname__icontains=query) | Q(hbcr_no__icontains=query)
    ).select_related('demographics', 'demographics__sex')[:8]
    
    results = []
    for p in patients:
        gender_label = "U"
        if p.demographics and p.demographics.sex:
            gender_label = p.demographics.sex.label[:1].upper()
            
        results.append({
            "id": p.id,
            "name": p.full_name or "Unnamed Patient",
            "uhid": p.hbcr_no or "N/A",
            "meta": f"{gender_label} / {p.age or '--'} Yrs"
        })
        
    return JsonResponse(results, safe=False)

@login_required
def settings_view(request):
    from accounts.models import UserSettings
    from rbac.models import TemporaryRoleDelegation, RoleMaster, UserRoleMapping
    user_settings, created = UserSettings.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'update_display':
            submitted_theme = request.POST.get('theme', 'light')
            user_settings.theme = submitted_theme if submitted_theme in ('light', 'dark') else 'light'
            user_settings.language = request.POST.get('language', 'en')
            user_settings.date_format = request.POST.get('date_format', 'DD/MM/YYYY')
            user_settings.time_format = request.POST.get('time_format', '12h')
            user_settings.save()
            messages.success(request, 'Display preferences updated successfully.')
            return redirect('dashboard:settings')

        elif action == 'update_admin_theme':
            if not (request.user.is_superuser or _role_code_for_user(request.user) == 'admin'):
                messages.error(request, 'Only administrators can update system-wide theme settings.')
                return redirect('dashboard:settings')
            selected_theme = request.POST.get('theme', 'light')
            if selected_theme not in ('light', 'dark'):
                selected_theme = 'light'
            UserSettings.objects.all().update(theme=selected_theme)
            for u in CustomUser.objects.all():
                UserSettings.objects.get_or_create(user=u, defaults={'theme': selected_theme})
            messages.success(request, f'System theme updated to {selected_theme.title()} Mode.')
            return redirect('dashboard:settings')
            
        elif action == "delegate_role":
            delegate_to_id = request.POST.get("delegate_to")
            role_id = request.POST.get("role_id")
            end_time_str = request.POST.get("end_time")
            
            try:
                delegate_to_user = CustomUser.objects.get(id=delegate_to_id)
                role = RoleMaster.objects.get(id=role_id)
                end_time = datetime.fromisoformat(end_time_str)
                if timezone.is_naive(end_time):
                    end_time = timezone.make_aware(end_time)
                
                can_delegate = request.user.is_superuser or _role_code_for_user(request.user) == "admin"
                if not can_delegate:
                    try:
                        user_mapping = UserRoleMapping.objects.get(user=request.user)
                        if user_mapping.role == role:
                            can_delegate = True
                    except UserRoleMapping.DoesNotExist:
                        pass
                
                if not can_delegate:
                    messages.error(request, "You don't have permission to delegate this role.")
                elif end_time <= timezone.now():
                    messages.error(request, "End time must be in the future.")
                else:
                    TemporaryRoleDelegation.objects.create(
                        delegated_by=request.user,
                        delegated_to=delegate_to_user,
                        role=role,
                        end_time=end_time
                    )
                    messages.success(request, f"Successfully delegated role {role.role} to {delegate_to_user.get_full_name()}.")
            except Exception as e:
                messages.error(request, f"Error delegating role: {str(e)}")
                
            return redirect('dashboard:settings')
            
        elif action == "revoke_role":
            delegation_id = request.POST.get("delegation_id")
            try:
                delegation = TemporaryRoleDelegation.objects.get(id=delegation_id)
                if request.user.is_superuser or request.user == delegation.delegated_by:
                    delegation.is_active = False
                    delegation.save()
                    messages.success(request, "Delegation revoked successfully.")
                else:
                    messages.error(request, "You don't have permission to revoke this delegation.")
            except TemporaryRoleDelegation.DoesNotExist:
                messages.error(request, "Delegation not found.")
                
            return redirect('dashboard:settings')
            
    # Context for GET request
    delegations_given = TemporaryRoleDelegation.objects.filter(delegated_by=request.user).order_by('-start_time')
    delegations_received = TemporaryRoleDelegation.objects.filter(delegated_to=request.user, is_active=True).order_by('-start_time')
    
    all_users = CustomUser.objects.exclude(id=request.user.id).order_by('first_name', 'last_name')
    
    if request.user.is_superuser or _role_code_for_user(request.user) == "admin":
        available_roles = RoleMaster.objects.filter(status=True)
    else:
        try:
            available_roles = RoleMaster.objects.filter(id=request.user.rbac_role_mapping.role.id)
        except UserRoleMapping.DoesNotExist:
            available_roles = RoleMaster.objects.none()
            
    context = {
        'user_settings': user_settings,
        'delegations_given': delegations_given,
        'delegations_received': delegations_received,
        'all_users': all_users,
        'available_roles': available_roles,
        'now': timezone.now()
    }
            
    return render(request, 'dashboard/settings.html', context)

@login_required
def request_log_view(request):
    from accounts.models import ProfileChangeRequest
    if not request.user.is_superuser and not (hasattr(request.user, 'rbac_role_mapping') and request.user.rbac_role_mapping.role.code == 'admin'):
        messages.error(request, "Permission denied.")
        return redirect("dashboard:user_home")

    status_filter = request.GET.get('status', 'all')
    type_filter = request.GET.get('type', 'all')
    requests = ProfileChangeRequest.objects.select_related('user', 'resolved_by').all().order_by('-created_at')
    if status_filter in {'pending', 'approved', 'rejected'}:
        requests = requests.filter(status=status_filter)
    if type_filter in {'profile', 'password', 'mobile', 'email'}:
        requests = requests.filter(request_type=type_filter)

    context = {
        'requests': requests,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'pending_count': ProfileChangeRequest.objects.filter(status='pending').count(),
        'approved_count': ProfileChangeRequest.objects.filter(status='approved').count(),
        'rejected_count': ProfileChangeRequest.objects.filter(status='rejected').count(),
        'total_count': ProfileChangeRequest.objects.count(),
    }
    return render(request, 'dashboard/request_log.html', context)

@login_required
def approve_profile_request(request, request_id):
    from accounts.models import ProfileChangeRequest
    if not request.user.is_superuser and not (hasattr(request.user, 'rbac_role_mapping') and request.user.rbac_role_mapping.role.code == 'admin'):
        return redirect("dashboard:user_home")
        
    req = get_object_or_404(ProfileChangeRequest, id=request_id)
    if req.status != 'pending':
        messages.error(request, "Request already processed.")
        return redirect("dashboard:request_log")
        
    # Apply changes
    user_to_update = req.user
    if req.first_name: user_to_update.first_name = req.first_name
    if req.last_name: user_to_update.last_name = req.last_name
    if req.mobile_number: user_to_update.mobile_number = req.mobile_number
    if req.email: user_to_update.email = req.email
    if req.new_password_hash:
        if req.new_password_hash == 'RESET_REQUESTED':
            user_to_update.password_reset_requested = False
            user_to_update.password_reset_approved = True
        else:
            user_to_update.password = req.new_password_hash
    
    # Update username format if name changed
    user_to_update.username = f"{user_to_update.first_name} {user_to_update.last_name}".strip()
    user_to_update.save()
    
    req.status = 'approved'
    from django.utils import timezone
    req.resolved_at = timezone.now()
    req.resolved_by = request.user
    req.save()
    
    messages.success(request, f"Profile change request for {user_to_update.username} approved.")
    return redirect("dashboard:request_log")

@login_required
def reject_profile_request(request, request_id):
    from accounts.models import ProfileChangeRequest
    if not request.user.is_superuser and not (hasattr(request.user, 'rbac_role_mapping') and request.user.rbac_role_mapping.role.code == 'admin'):
        return redirect("dashboard:user_home")
        
    req = get_object_or_404(ProfileChangeRequest, id=request_id)
    if req.status != 'pending':
        messages.error(request, "Request already processed.")
        return redirect("dashboard:request_log")
        
    if req.new_password_hash == 'RESET_REQUESTED':
        user_to_update = req.user
        user_to_update.password_reset_requested = False
        user_to_update.password_reset_approved = False
        user_to_update.save()
        
    req.status = 'rejected'
    from django.utils import timezone
    req.resolved_at = timezone.now()
    req.resolved_by = request.user
    req.save()
    
    messages.success(request, f"Profile change request rejected.")
    return redirect("dashboard:request_log")
