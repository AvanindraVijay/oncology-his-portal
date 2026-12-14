from datetime import datetime
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from ICMR_HIS_NEW.decorators import hide_ids_in_url
from core_from.models import PatientCoreForm
from .models import Surgery

def _parse_date(date_str: str):
    """
    Accepts DD/MM/YYYY (from Flatpickr) and returns a Python date object.
    Returns None on failure.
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

@login_required
@hide_ids_in_url({'patient_id': 'patient_id', 'surgery_id': 'surgery_id'}, model_classes={'patient_id': PatientCoreForm, 'surgery_id': Surgery}, optional=['surgery_id'], clear_on={'create': ['surgery_id']})
def surgery_form(request, patient_id, surgery_id=None):
    """
    Handles both creating a new surgery record and editing an existing one.
    """
    if not _role_allowed(request.user):
        messages.error(request, "Access denied.")
        return redirect('core_from:user_home')

    patient = get_object_or_404(PatientCoreForm, id=patient_id)
    surgery_instance = None

    if surgery_id:
        surgery_instance = get_object_or_404(Surgery, id=surgery_id, patient=patient)

    if request.method == "POST":
        try:
            # ── 1. PAC details ───────────────────────────────────────────────
            # Collect comorbidities into a list (using safe key names)
            comorbidities = []
            if request.POST.get('comorbidity_htn') == 'on':
                comorbidities.append('htn')
            if request.POST.get('comorbidity_cad') == 'on':
                comorbidities.append('cad')
            if request.POST.get('comorbidity_dm2') == 'on':
                comorbidities.append('dm2')
            if request.POST.get('comorbidity_hypothyroidism') == 'on':
                comorbidities.append('hypothyroidism')
            if request.POST.get('comorbidity_copd') == 'on':
                comorbidities.append('copd')
            if request.POST.get('comorbidity_ckd') == 'on':
                comorbidities.append('ckd')
            if request.POST.get('comorbidity_br_asthma') == 'on':
                comorbidities.append('br_asthma')
            
            comorbidity_others = request.POST.get('comorbidity_others', '').strip()

            # Collect clearances into a list (using safe key names)
            clearances = []
            if request.POST.get('clearance_cardiology') == 'on':
                clearances.append('cardiology')
            if request.POST.get('clearance_pulmonology') == 'on':
                clearances.append('pulmonology')
            if request.POST.get('clearance_endocrine') == 'on':
                clearances.append('endocrine')
            if request.POST.get('clearance_nephrology') == 'on':
                clearances.append('nephrology')
            
            clearance_others = request.POST.get('clearance_others', '').strip()

            asa_grade = request.POST.get('asa_grade', '').strip()
            omit_drugs_morning = request.POST.get('omit_drugs_morning', '').strip()
            give_drugs_night = request.POST.get('give_drugs_night', '').strip()

            # ── 2. Intra-operative details ──────────────────────────────────
            surgery_date = _parse_date(request.POST.get('surgery_date', ''))
            diagnosis = request.POST.get('diagnosis', '').strip()
            surgery_name = request.POST.get('surgery_name', '').strip()
            anesthesia_type = request.POST.get('anesthesia_type', '').strip()
            
            anesthetist_name = request.POST.get('anesthetist_name', '').strip()
            surgeon_name = request.POST.get('surgeon_name', '').strip()
            assist_surgeon_1 = request.POST.get('assist_surgeon_1', '').strip()
            assist_surgeon_2 = request.POST.get('assist_surgeon_2', '').strip()
            assist_surgeon_3 = request.POST.get('assist_surgeon_3', '').strip()
            matron_name = request.POST.get('matron_name', '').strip()
            
            antibiotics = request.POST.get('antibiotics', '').strip()
            intraop_findings = request.POST.get('intraop_findings', '').strip()
            incisions = request.POST.get('incisions', '').strip()
            steps_of_surgery = request.POST.get('steps_of_surgery', '').strip()
            
            blood_loss = request.POST.get('blood_loss', '').strip()
            blood_transfused = request.POST.get('blood_transfused', '').strip()
            urine_output = request.POST.get('urine_output', '').strip()
            duration_of_surgery = request.POST.get('duration_of_surgery', '').strip()
            post_op_ward = request.POST.get('post_op_ward', '').strip()
            post_op_instructions = request.POST.get('post_op_instructions', '').strip()
            change_plan_reasons = request.POST.get('change_plan_reasons', '').strip()
            implant_prosthesis = request.POST.get('implant_prosthesis', '').strip()
            intraop_adverse_event = request.POST.get('intraop_adverse_event', '').strip()

            # ── 3. Post-operative / Pathological / Imaging details ───────────
            frozen_section = request.POST.get('frozen_section', '').strip()
            specimen_sent = request.POST.get('specimen_sent', '').strip()
            intraop_imaging = request.POST.get('intraop_imaging', '').strip()
            final_histopathology = request.POST.get('final_histopathology', '').strip()
            
            # Collect post-op complications into a list (using safe key names)
            post_op_complications = []
            if request.POST.get('post_op_complication_ssi') == 'on':
                post_op_complications.append('ssi')
            if request.POST.get('post_op_complication_drain_removal') == 'on':
                post_op_complications.append('drain_removal')
            if request.POST.get('post_op_complication_re_exploration') == 'on':
                post_op_complications.append('re_exploration')
            
            post_op_complications_other = request.POST.get('post_op_complications_other', '').strip()

            # Save / update database instance
            if surgery_instance is None:
                surgery_instance = Surgery(patient=patient)

            surgery_instance.comorbidities = comorbidities
            surgery_instance.comorbidity_others = comorbidity_others

            surgery_instance.clearances = clearances
            surgery_instance.clearance_others = clearance_others

            surgery_instance.asa_grade = asa_grade
            surgery_instance.omit_drugs_morning = omit_drugs_morning
            surgery_instance.give_drugs_night = give_drugs_night

            surgery_instance.surgery_date = surgery_date
            surgery_instance.diagnosis = diagnosis
            surgery_instance.surgery_name = surgery_name
            surgery_instance.anesthesia_type = anesthesia_type
            
            surgery_instance.anesthetist_name = anesthetist_name
            surgery_instance.surgeon_name = surgeon_name
            surgery_instance.assist_surgeon_1 = assist_surgeon_1
            surgery_instance.assist_surgeon_2 = assist_surgeon_2
            surgery_instance.assist_surgeon_3 = assist_surgeon_3
            surgery_instance.matron_name = matron_name
            
            surgery_instance.antibiotics = antibiotics
            surgery_instance.intraop_findings = intraop_findings
            surgery_instance.incisions = incisions
            surgery_instance.steps_of_surgery = steps_of_surgery
            
            surgery_instance.blood_loss = blood_loss
            surgery_instance.blood_transfused = blood_transfused
            surgery_instance.urine_output = urine_output
            surgery_instance.duration_of_surgery = duration_of_surgery
            surgery_instance.post_op_ward = post_op_ward
            surgery_instance.post_op_instructions = post_op_instructions
            surgery_instance.change_plan_reasons = change_plan_reasons
            surgery_instance.implant_prosthesis = implant_prosthesis
            surgery_instance.intraop_adverse_event = intraop_adverse_event

            surgery_instance.frozen_section = frozen_section
            surgery_instance.specimen_sent = specimen_sent
            surgery_instance.intraop_imaging = intraop_imaging
            surgery_instance.final_histopathology = final_histopathology
            
            surgery_instance.post_op_complications = post_op_complications
            surgery_instance.post_op_complications_other = post_op_complications_other
            
            surgery_instance.submitted_by = request.user
            surgery_instance.save()

            messages.success(request, "Surgery record saved successfully!")
            return redirect('surgery:list')

        except Exception as exc:
            messages.error(request, f"Error saving surgery record: {exc}")
            return redirect(request.path)

    # Rebuild a dict for GET requests to easily display existing data
    surgery_data = None
    if surgery_instance:
        surgery_data = {
            # For comorbidities - convert list to dict for template checking
            'comorbidities': {item: True for item in surgery_instance.comorbidities},
            'comorbidity_others': surgery_instance.comorbidity_others,

            # For clearances - convert list to dict for template checking
            'clearances': {item: True for item in surgery_instance.clearances},
            'clearance_others': surgery_instance.clearance_others,

            'asa_grade': surgery_instance.asa_grade,
            'omit_drugs_morning': surgery_instance.omit_drugs_morning,
            'give_drugs_night': surgery_instance.give_drugs_night,

            'surgery_date': surgery_instance.surgery_date.strftime('%d/%m/%Y') if surgery_instance.surgery_date else '',
            'diagnosis': surgery_instance.diagnosis,
            'surgery_name': surgery_instance.surgery_name,
            'anesthesia_type': surgery_instance.anesthesia_type,
            
            'anesthetist_name': surgery_instance.anesthetist_name,
            'surgeon_name': surgery_instance.surgeon_name,
            'assist_surgeon_1': surgery_instance.assist_surgeon_1,
            'assist_surgeon_2': surgery_instance.assist_surgeon_2,
            'assist_surgeon_3': surgery_instance.assist_surgeon_3,
            'matron_name': surgery_instance.matron_name,
            
            'antibiotics': surgery_instance.antibiotics,
            'intraop_findings': surgery_instance.intraop_findings,
            'incisions': surgery_instance.incisions,
            'steps_of_surgery': surgery_instance.steps_of_surgery,
            
            'blood_loss': surgery_instance.blood_loss,
            'blood_transfused': surgery_instance.blood_transfused,
            'urine_output': surgery_instance.urine_output,
            'duration_of_surgery': surgery_instance.duration_of_surgery,
            'post_op_ward': surgery_instance.post_op_ward,
            'post_op_instructions': surgery_instance.post_op_instructions,
            'change_plan_reasons': surgery_instance.change_plan_reasons,
            'implant_prosthesis': surgery_instance.implant_prosthesis,
            'intraop_adverse_event': surgery_instance.intraop_adverse_event,

            'frozen_section': surgery_instance.frozen_section,
            'specimen_sent': surgery_instance.specimen_sent,
            'intraop_imaging': surgery_instance.intraop_imaging,
            'final_histopathology': surgery_instance.final_histopathology,
            
            # For post-op complications - convert list to dict for template checking
            'post_op_complications': {item: True for item in surgery_instance.post_op_complications},
            'post_op_complications_other': surgery_instance.post_op_complications_other,
        }

    return render(request, 'surgery/surgery_form.html', {
        'patient': patient,
        'surgery_data': surgery_data,
        'surgery_instance': surgery_instance,
    })

@login_required
@hide_ids_in_url({'patient_id': 'patient_id'}, model_classes={'patient_id': PatientCoreForm})
def surgery_list(request, patient_id):
    """
    Lists all surgery records for a patient.
    """
    if not _role_allowed(request.user):
        messages.error(request, "Access denied.")
        return redirect('core_from:user_home')

    patient = get_object_or_404(PatientCoreForm, id=patient_id)
    surgery_records = Surgery.objects.filter(patient=patient).order_by('-submitted_at')

    return render(request, 'surgery/surgery_list.html', {
        'patient': patient,
        'surgery_records': surgery_records,
    })

@login_required
@hide_ids_in_url({'patient_id': 'patient_id', 'surgery_id': 'surgery_id'}, model_classes={'patient_id': PatientCoreForm, 'surgery_id': Surgery})
def surgery_delete(request, patient_id, surgery_id):
    """
    Deletes a surgery record.
    """
    role = getattr(request.user, 'role_code', None)
    is_admin_or_doctor = (
        role in ('admin', 'doctor') or getattr(request.user, 'is_superuser', False)
    )
    if not is_admin_or_doctor:
        messages.error(request, "You do not have permission to delete surgery records.")
        return redirect('surgery:list')

    surgery_instance = get_object_or_404(Surgery, id=surgery_id, patient__id=patient_id)

    if request.method == "POST":
        surgery_instance.delete()
        messages.success(request, "Surgery record deleted successfully.")
        return redirect('surgery:list')

    return render(request, 'surgery/surgery_confirm_delete.html', {
        'surgery_instance': surgery_instance,
        'patient_id': patient_id,
    })