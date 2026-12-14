from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from ICMR_HIS_NEW.decorators import hide_ids_in_url
from django.http import JsonResponse, HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q
from datetime import datetime, timedelta
from dashboard.models import PatientCoreForm
from .models import DayCareAdmission, DayCareChemo, Unit, Route
from chemo_chart.models import ChemoChartMaster, ChemoChartDrug
import json


@login_required
@require_http_methods(["GET", "POST"])
def global_daycare(request):
    """
    Main view for Day Care Drug Administration Register (Global).
    """
    all_patients = PatientCoreForm.objects.all().order_by('demographics__patient_fullname')
    
    selected_date_str = request.GET.get('date')
    if selected_date_str:
        try:
            selected_date = datetime.strptime(selected_date_str, '%Y-%m-%d').date()
        except ValueError:
            selected_date = datetime.now().date()
    else:
        selected_date = datetime.now().date()
        
    if request.method == 'POST':
        return _handle_daycare_post(request, redirect_to='day_care:drug_administration', patient_id=None)
        
    day_care_entries = DayCareAdmission.objects.filter(
        admission_date=selected_date
    ).select_related('patient').prefetch_related('chemo_drugs').order_by('-admission_date')
    
    day_care_entries = _enrich_daycare_entries(day_care_entries)
    
    units = Unit.objects.filter(is_active=True).order_by('name')
    routes = Route.objects.filter(is_active=True).order_by('name')
    
    context = {
        'all_patients': all_patients,
        'day_care_entries': day_care_entries,
        'selected_date': selected_date,
        'units': units,
        'routes': routes,
        'patient': None,
        'all_drug_details': [],
        'cycle_note': "",
        'protocol_name_display': "",
        'chemo_date': "",
    }
    
    return render(request, 'day_care/global_day_care.html', context)


@login_required
@require_http_methods(["GET", "POST"])
@hide_ids_in_url({'patient_id': 'patient_id'}, model_classes={'patient_id': PatientCoreForm}, optional=['patient_id'])
def patient_daycare(request, patient_id=None):
    """
    View for Day Care Drug Administration Register (Patient Specific).
    """
    if not patient_id:
        return redirect('day_care:drug_administration')
        
    patient = get_object_or_404(PatientCoreForm, id=patient_id)
    
    if request.method == 'POST':
        return _handle_daycare_post(request, redirect_to='day_care:patient_daycare', patient_id=patient_id)
        
    day_care_entries = DayCareAdmission.objects.filter(
        patient=patient
    ).select_related('patient').prefetch_related('chemo_drugs').order_by('-admission_date')
    
    day_care_entries = _enrich_daycare_entries(day_care_entries)
    
    units = Unit.objects.filter(is_active=True).order_by('name')
    routes = Route.objects.filter(is_active=True).order_by('name')
    
    all_drug_details = []
    cycle_note = ""
    protocol_name_display = ""
    chemo_date = ""
    
    latest_chemo = ChemoChartMaster.objects.filter(patient=patient).order_by('-created_at').first()
    if latest_chemo:
        all_drug_details = latest_chemo.drug_rows.all()
        if latest_chemo.protocol_name:
            try:
                protocol_name_display = latest_chemo.protocol_name.label
            except AttributeError:
                protocol_name_display = str(latest_chemo.protocol_name)
        else:
            protocol_name_display = latest_chemo.protocol_tumour or 'Standard Protocol'
        
        tumor_type = latest_chemo.protocol_tumour or (latest_chemo.protocol_name.tumour_label if latest_chemo.protocol_name else "")
        if tumor_type:
            protocol_name_display = f"{tumor_type} — {protocol_name_display}"
        
        if hasattr(latest_chemo, 'cycle_number') and latest_chemo.cycle_number is not None:
            start_date = latest_chemo.administration_date or latest_chemo.created_at.date()
            day_count = DayCareAdmission.objects.filter(
                patient=patient,
                admission_date__gte=start_date
            ).count()
            cycle_note = f"Cycle {latest_chemo.cycle_number} Day {day_count + 1}"
        
        if hasattr(latest_chemo, 'administration_date') and latest_chemo.administration_date:
            chemo_date = latest_chemo.administration_date.strftime('%Y-%m-%d')
        
    if not cycle_note:
        from FollowUp.models import FollowupVisitForm
        latest_followup = FollowupVisitForm.objects.filter(patient=patient).order_by('-date_of_followup').first()
        if latest_followup and latest_followup.visit_no:
            cycle_note = f"Cycle {latest_followup.visit_no}"
            
    context = {
        'patient': patient,
        'day_care_entries': day_care_entries,
        'units': units,
        'routes': routes,
        'all_drug_details': all_drug_details,
        'cycle_note': cycle_note,
        'protocol_name_display': protocol_name_display,
        'chemo_date': chemo_date,
        'selected_date': datetime.now().date(),
    }
    
    return render(request, 'day_care/patient_day_care.html', context)


def _enrich_daycare_entries(day_care_entries):
    for entry in day_care_entries:
        latest_chemo = ChemoChartMaster.objects.filter(
            Q(patient_id=entry.patient_id) &
            (Q(administration_date__lte=entry.admission_date) | 
             Q(administration_date__isnull=True, created_at__date__lte=entry.admission_date))
        ).order_by('-administration_date', '-created_at').first()
        
        if not latest_chemo:
            latest_chemo = ChemoChartMaster.objects.filter(patient_id=entry.patient_id).order_by('-created_at').first()

        entry.tumor_display = 'Standard'
        if latest_chemo:
            entry.tumor_display = latest_chemo.protocol_tumour or (latest_chemo.protocol_name.tumour_label if latest_chemo.protocol_name else 'Standard')
            if latest_chemo.protocol_name:
                try:
                    entry.protocol_display = latest_chemo.protocol_name.label
                except AttributeError:
                    entry.protocol_display = str(latest_chemo.protocol_name)
            else:
                entry.protocol_display = latest_chemo.protocol_tumour or 'Standard Protocol'
        else:
            entry.protocol_display = 'Standard Protocol'
            
    patient_ids = set(e.patient_id for e in day_care_entries)
    latest_entry_map = {}
    for pid in patient_ids:
        latest = DayCareAdmission.objects.filter(patient_id=pid).order_by('-admission_date', '-id').first()
        if latest:
            latest_entry_map[pid] = latest.id
            
    for entry in day_care_entries:
        entry.is_latest_for_patient = (entry.id == latest_entry_map.get(entry.patient_id))
        
    return day_care_entries

def _handle_daycare_post(request, redirect_to, patient_id=None):
    from django.urls import reverse
    target_patient_id = request.POST.get('target_patient_id')
    admission_date_str = request.POST.get('admission_date')
    
    if not target_patient_id or not admission_date_str:
        return JsonResponse({'status': 'error', 'message': 'Missing patient or date'}, status=400)
    
    try:
        target_patient = PatientCoreForm.objects.get(id=target_patient_id)
    except PatientCoreForm.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Patient not found'}, status=404)
    
    try:
        if '/' in admission_date_str:
            parts = admission_date_str.split('/')
            admission_date = datetime(int(parts[2]), int(parts[1]), int(parts[0])).date()
        else:
            admission_date = datetime.strptime(admission_date_str, '%Y-%m-%d').date()
    except (ValueError, IndexError):
        return JsonResponse({'status': 'error', 'message': 'Invalid date format'}, status=400)
    
    attending_doctor = request.POST.get('attending_doctor', '')
    bed = request.POST.get('bed', '')
    cycle_note = request.POST.get('cycle_note', '')
    remarks = request.POST.get('remarks', '')
    
    drug_names = request.POST.getlist('chemo_name[]')
    drug_doses = request.POST.getlist('chemo_dose[]')
    drug_units = request.POST.getlist('chemo_cal[]')
    drug_qtys = request.POST.getlist('chemo_dil[]')
    drug_admins = request.POST.getlist('chemo_route[]')
    drug_freqs = request.POST.getlist('chemo_duration[]')
    
    if not drug_names or not any(drug_names):
        return JsonResponse({'status': 'error', 'message': 'Please add at least one drug/item'}, status=400)
    
    try:
        edit_entry_id = request.POST.get('edit_entry_id')
        if edit_entry_id:
            admission = DayCareAdmission.objects.get(id=edit_entry_id)
            admission.patient = target_patient
            admission.admission_date = admission_date
            admission.attending_doctor = attending_doctor
            admission.bed = bed
            admission.cycle_note = cycle_note
            admission.remarks = remarks
            admission.save()
            admission.chemo_drugs.all().delete()
        else:
            if DayCareAdmission.objects.filter(patient=target_patient, admission_date=admission_date).exists():
                messages.error(request, f"This patient already has a drug administration logged for {admission_date.strftime('%d/%m/%Y')}. Please edit the existing entry instead.")
                if patient_id:
                    return redirect(redirect_to, patient_id=patient_id)
                else:
                    return redirect(redirect_to)
                    
            admission = DayCareAdmission.objects.create(
                patient=target_patient,
                admission_date=admission_date,
                attending_doctor=attending_doctor,
                bed=bed,
                cycle_note=cycle_note,
                remarks=remarks,
                created_by=request.user
            )
        
        for idx, drug_name in enumerate(drug_names):
            if not drug_name.strip():
                continue
            
            unit = None
            if idx < len(drug_units) and drug_units[idx].strip():
                try:
                    unit = Unit.objects.get(id=int(drug_units[idx]))
                except (Unit.DoesNotExist, ValueError):
                    try:
                        unit = Unit.objects.get(name__iexact=drug_units[idx])
                    except Unit.DoesNotExist:
                        unit, _ = Unit.objects.get_or_create(
                            name=drug_units[idx],
                            defaults={'code': drug_units[idx][:10].upper()}
                        )
            
            route = None
            if idx < len(drug_admins) and drug_admins[idx].strip():
                try:
                    route = Route.objects.get(id=int(drug_admins[idx]))
                except (Route.DoesNotExist, ValueError):
                    try:
                        route = Route.objects.get(name__iexact=drug_admins[idx])
                    except Route.DoesNotExist:
                        route, _ = Route.objects.get_or_create(
                            name=drug_admins[idx],
                            defaults={'code': drug_admins[idx][:10].upper()}
                        )

            DayCareChemo.objects.create(
                admission=admission,
                chemo_name=drug_name,
                chemo_dose=drug_doses[idx] if idx < len(drug_doses) else '',
                chemo_unit=unit,
                chemo_qty=drug_qtys[idx] if idx < len(drug_qtys) else '',
                chemo_admin=route,
                chemo_freq=drug_freqs[idx] if idx < len(drug_freqs) else '',
                sequence_order=idx + 1
            )
        
        if patient_id:
            return redirect(redirect_to, patient_id=patient_id)
        else:
            return redirect(reverse(redirect_to) + f'?date={admission_date.strftime("%Y-%m-%d")}')
    
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@login_required
@require_http_methods(["GET"])
def patient_autocomplete(request):
    """AJAX endpoint for patient search autocomplete"""
    query = request.GET.get('q', '').strip()
    
    if not query or len(query) < 1:
        return JsonResponse({'results': []})
    
    # Search patients by name, registration number, aadhaar, mdtc, or diagnosis
    patients = PatientCoreForm.objects.prefetch_related('identifications__id_type').filter(
        Q(demographics__first_name__icontains=query) |
        Q(demographics__last_name__icontains=query) |
        Q(hbcr_no__icontains=query) |
        Q(demographics__mdt_case_no__icontains=query) |
        Q(identifications__id_number__icontains=query) |
        Q(primary_tumor_site__icontains=query)
    ).distinct()[:20]
    
    results = []
    for patient in patients:
        gender_code = patient.Gender.code if patient.Gender else 'M'
        age_str = patient.age or '--'
        diagnosis_str = getattr(patient, 'primary_tumor_site', 'Not specified') or ''
        
        results.append({
            'id': str(patient.id),
            'name': patient.full_name or 'Unnamed Patient',
            'reg': patient.hbcr_no or '',
            'aadhaar': patient.aadhaar_no or '',
            'mdtc': patient.mtdc_registration_number or '',
            'age': age_str,
            'gender': gender_code,
            'diagnosis': diagnosis_str,
            'uhid': patient.hbcr_no or "N/A",
            'meta': f"{gender_code[:1].upper()} / {age_str} Yrs | Diag: {diagnosis_str}"
        })
    
    return JsonResponse({'results': results})


@login_required
@require_http_methods(["GET"])
def api_patient_chemo(request, patient_id):
    """AJAX endpoint to get latest chemo chart drugs for auto-filling"""
    from FollowUp.models import FollowupVisitForm
    
    drugs = []
    protocol_name = ""
    cycle_note = ""
    chemo_date = ""
    
    latest_chemo = ChemoChartMaster.objects.filter(patient_id=patient_id).order_by('-created_at').first()
    if latest_chemo:
        for d in latest_chemo.drug_rows.all():
            drugs.append({
                'name': d.name,
                'dose_m2': d.dose_m2,
                'calculated_dose': d.calculated_dose,
                'diluent': d.diluent,
                'admin': d.admin,
                'freq': d.freq
            })
        
        if latest_chemo.protocol_name:
            try:
                protocol_name = latest_chemo.protocol_name.label
            except AttributeError:
                protocol_name = str(latest_chemo.protocol_name)
        else:
            protocol_name = latest_chemo.protocol_tumour or 'Standard Protocol'
            
        tumor_type = latest_chemo.protocol_tumour or (latest_chemo.protocol_name.tumour_label if latest_chemo.protocol_name else "")
        if tumor_type:
            protocol_name = f"{tumor_type} — {protocol_name}"
            
        if hasattr(latest_chemo, 'cycle_number') and latest_chemo.cycle_number is not None:
            start_date = latest_chemo.administration_date or latest_chemo.created_at.date()
            day_count = DayCareAdmission.objects.filter(
                patient_id=patient_id,
                admission_date__gte=start_date
            ).count()
            cycle_note = f"Cycle {latest_chemo.cycle_number} Day {day_count + 1}"
            
        if hasattr(latest_chemo, 'administration_date') and latest_chemo.administration_date:
            chemo_date = latest_chemo.administration_date.strftime('%Y-%m-%d')
            
    if not cycle_note:
        latest_followup = FollowupVisitForm.objects.filter(patient_id=patient_id).order_by('-date_of_followup').first()
        cycle_note = f"Cycle {latest_followup.visit_no}" if latest_followup and latest_followup.visit_no else ""
    
    return JsonResponse({
        'drugs': drugs,
        'cycle_note': cycle_note,
        'protocol_name': protocol_name,
        'chemo_date': chemo_date
    })


@login_required
@require_http_methods(["GET"])
def api_daycare_entries(request):
    """AJAX endpoint to get daycare entries for a specific date"""
    date_str = request.GET.get('date')
    if not date_str:
        return JsonResponse({'status': 'error', 'message': 'Date parameter is required'}, status=400)
    
    try:
        query_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return JsonResponse({'status': 'error', 'message': 'Invalid date format. Use YYYY-MM-DD'}, status=400)
    
    entries = DayCareAdmission.objects.filter(
        admission_date=query_date
    ).select_related('patient').prefetch_related('chemo_drugs').order_by('-admission_date')
    
    results = []
    for entry in entries:
        # Resolve protocol active on or before the admission date
        latest_chemo = ChemoChartMaster.objects.filter(
            Q(patient_id=entry.patient_id) &
            (Q(administration_date__lte=entry.admission_date) | 
             Q(administration_date__isnull=True, created_at__date__lte=entry.admission_date))
        ).order_by('-administration_date', '-created_at').first()
        
        if not latest_chemo:
            latest_chemo = ChemoChartMaster.objects.filter(patient_id=entry.patient_id).order_by('-created_at').first()

        protocol_display = 'Standard Protocol'
        tumor_display = 'Standard'
        if latest_chemo:
            tumor_display = latest_chemo.protocol_tumour or (latest_chemo.protocol_name.tumour_label if latest_chemo.protocol_name else 'Standard')
            if latest_chemo.protocol_name:
                try:
                    protocol_display = latest_chemo.protocol_name.label
                except AttributeError:
                    protocol_display = str(latest_chemo.protocol_name)
            else:
                protocol_display = latest_chemo.protocol_tumour or 'Standard Protocol'
                
        # Calculate is_latest_for_patient
        latest_entry = DayCareAdmission.objects.filter(patient_id=entry.patient_id).order_by('-admission_date', '-id').first()
        is_latest = (latest_entry and latest_entry.id == entry.id)
                
        drugs = []
        for drug in entry.chemo_drugs.all():
            drugs.append({
                'name': drug.chemo_name,
                'dose': drug.chemo_dose,
                'unit': drug.chemo_unit.name if drug.chemo_unit else '',
                'qty': drug.chemo_qty,
                'admin': drug.chemo_admin.name if drug.chemo_admin else '',
                'freq': drug.chemo_freq
            })
            
        results.append({
            'id': entry.id,
            'patient_id': str(entry.patient.id),
            'patient_name': entry.patient.full_name,
            'patient_reg': entry.patient.hbcr_no,
            'patient_age': entry.patient.age,
            'patient_gender': entry.patient.Gender.code if getattr(entry.patient, 'Gender', None) else 'M',
            'patient_diagnosis': getattr(entry.patient, 'primary_tumor_site', 'Cancer'),
            'protocol_display': protocol_display,
            'tumor_display': tumor_display,
            'admission_date': entry.admission_date.strftime('%Y-%m-%d'),
            'display_date': entry.admission_date.strftime('%d/%m/%Y'),
            'attending_doctor': entry.attending_doctor,
            'bed': entry.bed,
            'cycle_note': entry.cycle_note,
            'remarks': entry.remarks,
            'drugs': drugs,
            'is_latest': is_latest
        })
        
    return JsonResponse({'entries': results})

@login_required
@require_http_methods(["GET"])
def api_daycare_entry(request, entry_id):
    """AJAX endpoint to get details of a specific daycare entry for editing"""
    try:
        entry = DayCareAdmission.objects.prefetch_related('chemo_drugs').get(id=entry_id)
        
        drugs = []
        for drug in entry.chemo_drugs.all():
            drugs.append({
                'name': drug.chemo_name,
                'dose_m2': drug.chemo_dose,
                'calculated_dose': drug.chemo_qty,
                'diluent': drug.chemo_unit.name if drug.chemo_unit else '',
                'admin': drug.chemo_admin.name if drug.chemo_admin else '',
                'freq': drug.chemo_freq
            })
            
        chemo_date = ""
        latest_chemo = ChemoChartMaster.objects.filter(
            Q(patient_id=entry.patient_id) &
            (Q(administration_date__lte=entry.admission_date) | 
             Q(administration_date__isnull=True, created_at__date__lte=entry.admission_date))
        ).order_by('-administration_date', '-created_at').first()
        
        if not latest_chemo:
            latest_chemo = ChemoChartMaster.objects.filter(patient_id=entry.patient_id).order_by('-created_at').first()

        if latest_chemo and hasattr(latest_chemo, 'administration_date') and latest_chemo.administration_date:
            chemo_date = latest_chemo.administration_date.strftime('%Y-%m-%d')
            
        return JsonResponse({
            'status': 'success',
            'entry': {
                'id': entry.id,
                'patient_id': str(entry.patient.id),
                'patient_name': entry.patient.full_name,
                'patient_reg': entry.patient.hbcr_no,
                'patient_age': entry.patient.age,
                'patient_gender': entry.patient.Gender.code if getattr(entry.patient, 'Gender', None) else 'M',
                'patient_diagnosis': getattr(entry.patient, 'primary_tumor_site', 'Cancer'),
                'admission_date': entry.admission_date.strftime('%Y-%m-%d'),
                'attending_doctor': entry.attending_doctor,
                'bed': entry.bed,
                'cycle_note': entry.cycle_note,
                'remarks': entry.remarks,
                'drugs': drugs,
                'chemo_date': chemo_date
            }
        })
    except DayCareAdmission.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Entry not found'}, status=404)
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

@login_required
@require_http_methods(["POST"])
@hide_ids_in_url({'entry_id': 'entry_id'}, model_classes={'entry_id': DayCareAdmission})
def delete_daycare_entry(request, entry_id):
    """Delete a day care admission entry"""
    try:
        admission = get_object_or_404(DayCareAdmission, id=entry_id)
        
        # Check permissions - allow if user is creator or admin
        if admission.created_by != request.user and not request.user.is_staff:
            return HttpResponseForbidden("You don't have permission to delete this entry.")
        
        admission_date = admission.admission_date
        admission.delete()
        
        referer = request.META.get('HTTP_REFERER')
        if referer:
            return redirect(referer)
            
        from django.urls import reverse
        return redirect(reverse('day_care:drug_administration') + f'?date={admission_date.strftime("%Y-%m-%d")}')
    
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
