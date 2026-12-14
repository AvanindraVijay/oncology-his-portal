# from django.shortcuts import render, redirect, get_object_or_404
# from django.http import JsonResponse, HttpResponseForbidden
# from django.contrib.auth.decorators import login_required
# from django.views.decorators.http import require_http_methods
# from django.views.decorators.csrf import csrf_exempt
# from django.db.models import Q
# from datetime import datetime, timedelta
# from dashboard.models import PatientCoreForm
# from .models import DayCareAdmission, DayCareChemo, Unit, Route

# import json


# @login_required
# def radiation_therapy_view(request, patient_id):
#     """
#     Saves and displays Radiation Therapy Form details in a mock/session manner as requested.
#     """
#     from datetime import datetime
    
#     # Permission check
#     is_admin = request.user.role_code == 'admin' or request.user.is_superuser
#     is_doctor = request.user.role_code == 'doctor'
#     is_resident = request.user.role_code == 'resident'
    
#     if not (is_admin or is_doctor or is_resident):
#         messages.error(request, 'Access denied.')
#         return redirect('dashboard:user_home')
        
#     patient = get_object_or_404(PatientCoreForm, id=patient_id)
#     session_key = f'rt_data_{patient_id}'
    
#     if request.method == "POST":
#         try:
#             # Gather basic details
#             rt_number = request.POST.get('rt_number', '').strip()
#             protocol = request.POST.get('protocol', '').strip()
#             concurrent_chemo = request.POST.get('concurrent_chemo', '').strip()
#             energy = request.POST.get('energy', '').strip()
#             technique = request.POST.get('technique', '').strip()
#             treatment_start_date = request.POST.get('treatment_start_date', '').strip()
#             treatment_end_date = request.POST.get('treatment_end_date', '').strip()
#             total_dose = request.POST.get('total_dose', '').strip()
#             fractions = request.POST.get('fractions', '').strip()
#             fraction_size = request.POST.get('fraction_size', '').strip()
#             immobilization_used = request.POST.get('immobilization_used', '').strip()
            
#             # Prescription Details
#             ptv_dose = request.POST.get('prescription_ptv', '').strip()
#             ctv_dose = request.POST.get('prescription_ctv', '').strip()
#             gtv_dose = request.POST.get('prescription_gtv', '').strip()
            
#             oar_names = request.POST.getlist('oar_name[]')
#             oar_doses = request.POST.getlist('oar_dose[]')
#             oars_list = []
#             for name, dose in zip(oar_names, oar_doses):
#                 if name.strip() or dose.strip():
#                     oars_list.append({
#                         'name': name.strip(),
#                         'dose': dose.strip()
#                     })
                    
#             prescription_details = {
#                 'ptv': ptv_dose,
#                 'ctv': ctv_dose,
#                 'gtv': gtv_dose,
#                 'oars': oars_list
#             }
            
#             # Week Toxicities 1 to 8
#             toxicities = {}
#             for w in range(1, 9):
#                 toxicities[f'week_{w}'] = request.POST.get(f'toxicity_week_{w}', '').strip()
                
#             # Brachytherapy
#             brachytherapy_type = request.POST.get('brachytherapy_type', '').strip()
            
#             brachy_dates = request.POST.getlist('brachy_date[]')
#             brachy_fractions = request.POST.getlist('brachy_fraction[]')
#             brachy_doses = request.POST.getlist('brachy_dose[]')
#             brachy_prescriptions = request.POST.getlist('brachy_prescription[]')
            
#             brachy_list = []
#             for date_val, frac_val, dose_val, pres_val in zip(brachy_dates, brachy_fractions, brachy_doses, brachy_prescriptions):
#                 if any([date_val.strip(), frac_val.strip(), dose_val.strip(), pres_val.strip()]):
#                     brachy_list.append({
#                         'date': date_val.strip(),
#                         'fraction_number': frac_val.strip(),
#                         'dose': dose_val.strip(),
#                         'prescription_details': pres_val.strip()
#                     })
            
#             # Follow Up
#             follow_up_date = request.POST.get('follow_up_date', '').strip()
#             follow_up_notes = request.POST.get('follow_up_notes', '').strip()
            
#             # Compile into session data
#             rt_data = {
#                 'rt_number': rt_number,
#                 'protocol': protocol,
#                 'concurrent_chemo': concurrent_chemo,
#                 'energy': energy,
#                 'technique': technique,
#                 'treatment_start_date': treatment_start_date,
#                 'treatment_end_date': treatment_end_date,
#                 'total_dose': total_dose,
#                 'fractions': fractions,
#                 'fraction_size': fraction_size,
#                 'immobilization_used': immobilization_used,
#                 'prescription_details': prescription_details,
#                 'toxicities': toxicities,
#                 'brachytherapy_type': brachytherapy_type,
#                 'brachytherapy_fractions': brachy_list,
#                 'follow_up_date': follow_up_date,
#                 'follow_up_notes': follow_up_notes,
#                 'submitted_by': request.user.username,
#                 'submitted_at': datetime.now().strftime('%d/%m/%Y %H:%M'),
#             }
            
#             # Save to session
#             request.session[session_key] = rt_data
#             request.session.modified = True
            
#             messages.success(request, "Radiation Therapy Form submitted successfully!")
#             return redirect('dashboard:patient_dashboard', patient_id=patient.id)
            
#         except Exception as e:
#             messages.error(request, f"Error submitting Radiation Therapy Form: {str(e)}")
#             return redirect('dashboard:patient_dashboard', patient_id=patient.id)
            
#     # GET request - load existing data if present
#     rt_data = request.session.get(session_key, None)
    
#     return render(request, 'dashboard/radiation_therapy_form.html', {
#         'patient': patient,
#         'rt_data': rt_data,
#     })


from datetime import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from ICMR_HIS_NEW.decorators import hide_ids_in_url

from core_from.models import PatientCoreForm  # adjust import path if needed
from .models import (
    RadiationTherapy,
    RTBrachytherapyFraction,
    RTOrganAtRisk,
    RTWeeklyToxicity,
)


# ─── helpers ─────────────────────────────────────────────────────────────────

def _parse_date(date_str: str):
    """
    Accepts DD/MM/YYYY (from Flatpickr) and returns a Python date object.
    Returns None on failure so callers can decide what to do.
    """
    if not date_str:
        return None
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(date_str.strip(), fmt).date()
        except ValueError:
            continue
    return None


def _role_allowed(user) -> bool:
    role = getattr(user, 'role_code', None)
    return role in ('admin', 'doctor', 'resident') or getattr(user, 'is_superuser', False)


# ─── create / edit ───────────────────────────────────────────────────────────

@login_required
@hide_ids_in_url({'patient_id': 'patient_id', 'rt_id': 'rt_id'}, model_classes={'patient_id': PatientCoreForm, 'rt_id': RadiationTherapy}, optional=['rt_id'], clear_on={'create': ['rt_id']})
def radiation_therapy_form(request, patient_id, rt_id=None):
    """
    Single view that handles both CREATE (rt_id=None) and EDIT (rt_id given).

    GET  → render blank form (create) or pre-filled form (edit).
    POST → validate, save, redirect to patient dashboard.
    """
    if not _role_allowed(request.user):
        messages.error(request, "Access denied.")
        return redirect('core_from:user_home')

    patient = get_object_or_404(PatientCoreForm, id=patient_id)

    # ── fetch existing record if editing ──────────────────────────────────────
    rt_instance = None
    if rt_id:
        rt_instance = get_object_or_404(
            RadiationTherapy, id=rt_id, patient=patient
        )

    # ── POST ──────────────────────────────────────────────────────────────────
    if request.method == "POST":
        try:
            # ── 1. Core therapy parameters ────────────────────────────────────
            rt_number   = request.POST.get('rt_number', '').strip()
            protocol    = request.POST.get('protocol', '').strip()
            energy      = request.POST.get('energy', '').strip()
            technique   = request.POST.get('technique', '').strip()

            # Concurrent chemo: radio = Yes/No; if Yes, grab the text input
            chemo_radio      = request.POST.get('concurrent_chemo_radio', 'No')
            concurrent_chemo = ''
            if chemo_radio == 'Yes':
                concurrent_chemo = request.POST.get('concurrent_chemo', '').strip()

            # ── 2. Schedule & dosage ──────────────────────────────────────────
            treatment_start_date = _parse_date(request.POST.get('treatment_start_date', ''))
            treatment_end_date   = _parse_date(request.POST.get('treatment_end_date', ''))
            total_dose           = request.POST.get('total_dose', '').strip()
            fractions_raw        = request.POST.get('fractions', '').strip()
            fraction_size        = request.POST.get('fraction_size', '').strip()
            immobilization_used  = request.POST.get('immobilization_used', '').strip()

            # Basic server-side guard on dates
            if treatment_start_date and treatment_end_date:
                if treatment_end_date < treatment_start_date:
                    messages.error(request, "Treatment end date cannot be before start date.")
                    return redirect(request.path)

            # ── 3. Prescription details — fixed target volumes ────────────────
            prescription_gtv = request.POST.get('prescription_gtv', '').strip()
            prescription_ctv = request.POST.get('prescription_ctv', '').strip()
            prescription_ptv = request.POST.get('prescription_ptv', '').strip()

            # ── 5. Brachytherapy type ─────────────────────────────────────────
            brachytherapy_type = request.POST.get('brachytherapy_type', '').strip()

            # ── 6. Follow up ──────────────────────────────────────────────────
            follow_up_date  = _parse_date(request.POST.get('follow_up_date', ''))
            follow_up_notes = request.POST.get('follow_up_notes', '').strip()

            # ── Save / update master record ───────────────────────────────────
            if rt_instance is None:
                rt_instance = RadiationTherapy(patient=patient)

            rt_instance.rt_number           = rt_number
            rt_instance.protocol            = protocol
            rt_instance.concurrent_chemo    = concurrent_chemo
            rt_instance.energy              = energy
            rt_instance.technique           = technique
            rt_instance.treatment_start_date = treatment_start_date
            rt_instance.treatment_end_date   = treatment_end_date
            rt_instance.total_dose          = total_dose
            rt_instance.fractions           = int(fractions_raw) if fractions_raw.isdigit() else 0
            rt_instance.fraction_size       = fraction_size
            rt_instance.immobilization_used = immobilization_used
            rt_instance.prescription_gtv    = prescription_gtv
            rt_instance.prescription_ctv    = prescription_ctv
            rt_instance.prescription_ptv    = prescription_ptv
            rt_instance.brachytherapy_type  = brachytherapy_type
            rt_instance.follow_up_date      = follow_up_date
            rt_instance.follow_up_notes     = follow_up_notes
            rt_instance.submitted_by        = request.user
            rt_instance.save()

            # ── OARs : replace all then re-insert ────────────────────────────
            rt_instance.oar_entries.all().delete()
            oar_names = request.POST.getlist('oar_name')
            oar_doses = request.POST.getlist('oar_dose')
            oar_bulk  = []
            for name, dose in zip(oar_names, oar_doses):
                name, dose = name.strip(), dose.strip()
                if name or dose:
                    oar_bulk.append(
                        RTOrganAtRisk(
                            radiation_therapy=rt_instance,
                            oar_name=name,
                            oar_dose=dose,
                        )
                    )
            RTOrganAtRisk.objects.bulk_create(oar_bulk)

            # ── Weekly toxicities : replace all then re-insert ────────────────
            rt_instance.weekly_toxicities.all().delete()
            tox_bulk = []
            for w in range(1, 9):
                notes = request.POST.get(f'toxicity_week_{w}', '').strip()
                tox_bulk.append(
                    RTWeeklyToxicity(
                        radiation_therapy=rt_instance,
                        week_number=w,
                        toxicity_notes=notes,
                    )
                )
            RTWeeklyToxicity.objects.bulk_create(tox_bulk)

            # ── Brachytherapy fractions : replace all then re-insert ──────────
            rt_instance.brachytherapy_fractions.all().delete()
            if brachytherapy_type:
                brachy_dates         = request.POST.getlist('brachy_date')
                brachy_fractions_raw = request.POST.getlist('brachy_fraction')
                brachy_doses         = request.POST.getlist('brachy_dose')
                brachy_prescriptions = request.POST.getlist('brachy_prescription')

                brachy_bulk = []
                for date_val, frac_val, dose_val, pres_val in zip(
                    brachy_dates, brachy_fractions_raw, brachy_doses, brachy_prescriptions
                ):
                    date_val  = date_val.strip()
                    frac_val  = frac_val.strip()
                    dose_val  = dose_val.strip()
                    pres_val  = pres_val.strip()

                    if any([date_val, frac_val, dose_val, pres_val]):
                        parsed_date = _parse_date(date_val)
                        brachy_bulk.append(
                            RTBrachytherapyFraction(
                                radiation_therapy=rt_instance,
                                fraction_date=parsed_date,
                                fraction_number=int(frac_val) if frac_val.isdigit() else 0,
                                fraction_dose=dose_val,
                                prescription_details=pres_val,
                            )
                        )
                RTBrachytherapyFraction.objects.bulk_create(brachy_bulk)

            messages.success(request, "Radiation Therapy record saved successfully!")
            return redirect('radiation_therapy:list')

        except Exception as exc:
            messages.error(request, f"Error saving Radiation Therapy record: {exc}")
            return redirect(request.path)

    # ── GET : build context from existing record (if editing) ─────────────────
    rt_data = None
    if rt_instance:
        # Rebuild a dict that mirrors the template's {{ rt_data.* }} variables
        # so the existing template works without any changes.
        toxicities_dict = {
            f'week_{t.week_number}': t.toxicity_notes
            for t in rt_instance.weekly_toxicities.all()
        }

        oars_list = [
            {'name': oar.oar_name, 'dose': oar.oar_dose}
            for oar in rt_instance.oar_entries.all()
        ]

        brachy_list = [
            {
                'date': bf.fraction_date.strftime('%d/%m/%Y') if bf.fraction_date else '',
                'fraction_number': bf.fraction_number,
                'dose': bf.fraction_dose,
                'prescription_details': bf.prescription_details,
            }
            for bf in rt_instance.brachytherapy_fractions.all()
        ]

        rt_data = {
            'rt_number':            rt_instance.rt_number,
            'protocol':             rt_instance.protocol,
            'concurrent_chemo':     rt_instance.concurrent_chemo,
            'energy':               rt_instance.energy,
            'technique':            rt_instance.technique,
            'treatment_start_date': rt_instance.treatment_start_date.strftime('%d/%m/%Y') if rt_instance.treatment_start_date else '',
            'treatment_end_date':   rt_instance.treatment_end_date.strftime('%d/%m/%Y')   if rt_instance.treatment_end_date   else '',
            'total_dose':           rt_instance.total_dose,
            'fractions':            rt_instance.fractions,
            'fraction_size':        rt_instance.fraction_size,
            'immobilization_used':  rt_instance.immobilization_used,
            'prescription_details': {
                'gtv':  rt_instance.prescription_gtv,
                'ctv':  rt_instance.prescription_ctv,
                'ptv':  rt_instance.prescription_ptv,
                'oars': oars_list,
            },
            'toxicities':             toxicities_dict,
            'brachytherapy_type':     rt_instance.brachytherapy_type,
            'brachytherapy_fractions': brachy_list,
            'follow_up_date':         rt_instance.follow_up_date.strftime('%d/%m/%Y') if rt_instance.follow_up_date else '',
            'follow_up_notes':        rt_instance.follow_up_notes,
        }

    return render(request, 'radiation_therapy/radiation_therapy_form.html', {
        'patient': patient,
        'rt_data': rt_data,
        'rt_instance': rt_instance,  # useful in template to check create vs edit mode
    })


# ─── list view ───────────────────────────────────────────────────────────────

@login_required
@hide_ids_in_url({'patient_id': 'patient_id'}, model_classes={'patient_id': PatientCoreForm})
def radiation_therapy_list(request, patient_id):
    """
    Lists all RT records for a patient so the user can create new or edit existing ones.
    """
    if not _role_allowed(request.user):
        messages.error(request, "Access denied.")
        return redirect('core_from:user_home')

    patient    = get_object_or_404(PatientCoreForm, id=patient_id)
    rt_records = RadiationTherapy.objects.filter(patient=patient).order_by('-submitted_at')

    return render(request, 'radiation_therapy/radiation_therapy_list.html', {
        'patient':    patient,
        'rt_records': rt_records,
    })


@login_required
@hide_ids_in_url({'patient_id': 'patient_id', 'rt_id': 'rt_id'}, model_classes={'patient_id': PatientCoreForm, 'rt_id': RadiationTherapy})
def radiation_therapy_detail(request, patient_id, rt_id):
    """

        Redirects the old read-only detail flow to the single editable form.
    """
    if not _role_allowed(request.user):
        messages.error(request, "Access denied.")
        return redirect('dashboard:user_home')

    patient = get_object_or_404(PatientCoreForm, id=patient_id)
    rt_instance = get_object_or_404(RadiationTherapy, id=rt_id, patient=patient)

    request.session['active_patient_id'] = patient.id
    request.session['active_rt_id'] = rt_instance.id
    return redirect('radiation_therapy:edit')


# ─── delete view ─────────────────────────────────────────────────────────────

@login_required
@hide_ids_in_url({'patient_id': 'patient_id', 'rt_id': 'rt_id'}, model_classes={'patient_id': PatientCoreForm, 'rt_id': RadiationTherapy})
def radiation_therapy_delete(request, patient_id, rt_id):
    """
    Deletes an RT record after a POST confirmation.
    Only admins and doctors are permitted to delete.
    """
    role = getattr(request.user, 'role_code', None)
    is_admin_or_doctor = (
        role in ('admin', 'doctor') or getattr(request.user, 'is_superuser', False)
    )
    if not is_admin_or_doctor:
        messages.error(request, "You do not have permission to delete RT records.")
        return redirect('radiation_therapy:list')

    rt_instance = get_object_or_404(RadiationTherapy, id=rt_id, patient__id=patient_id)

    if request.method == "POST":
        rt_instance.delete()
        messages.success(request, "Radiation Therapy record deleted.")
        return redirect('radiation_therapy:list')

    # GET → show a simple confirmation page
    return render(request, 'radiation_therapy/radiation_therapy_confirm_delete.html', {
        'rt_instance': rt_instance,
        'patient_id':  patient_id,
    })