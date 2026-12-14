from django.shortcuts import get_object_or_404, redirect, render
from ICMR_HIS_NEW.decorators import hide_ids_in_url
from django.urls import reverse
from django.contrib import messages
from django.http import JsonResponse

from .forms import ChemoChartMasterForm
from .models import ChemoChartDrug, ChemoChartMaster
from dashboard.models import PatientCoreForm
from FollowUp.models import FollowupVisitForm
from master.models import ChemoLoadProtocol


def chemo_chart_index(request):
    active_patient_id = request.session.get('active_patient_id')
    if active_patient_id:
        return redirect('chemo_chart:create')
    patient = PatientCoreForm.objects.order_by('-created_at').first()
    if patient:
        request.session['active_patient_id'] = patient.id
        return redirect('chemo_chart:create')
    messages.error(request, 'No patient found. Please create a patient before opening the chemotherapy chart.')
    return redirect('dashboard:doctor_dashboard')


@hide_ids_in_url({'patient_id': 'patient_id'}, model_classes={'patient_id': PatientCoreForm})
def chemotherapy_form_view(request, patient_id):
    patient = get_object_or_404(PatientCoreForm, id=patient_id)

    patient_bsa = ""
    if patient.height_cm and patient.weight_kg:
        import math
        patient_bsa = round(math.sqrt((float(patient.height_cm) * float(patient.weight_kg)) / 3600), 2)

    if request.method == 'POST':
        form = ChemoChartMasterForm(request.POST)
        if form.is_valid():
            chemo = form.save(commit=False)
            chemo.patient = patient
            chemo.save()

            names = request.POST.getlist('chemo_name[]')
            dose_m2_list = request.POST.getlist('chemo_dose_m2[]')
            calculated_list = request.POST.getlist('chemo_calculated_dose[]')
            diluent_list = request.POST.getlist('chemo_diluent[]')
            admin_list = request.POST.getlist('chemo_admin[]')
            freq_list = request.POST.getlist('chemo_freq[]')

            for index, name in enumerate(names):
                if name.strip():
                    ChemoChartDrug.objects.create(
                        chemo_chart=chemo,
                        row_index=index,
                        name=name.strip(),
                        dose_m2=dose_m2_list[index] if index < len(dose_m2_list) else '',
                        calculated_dose=calculated_list[index] if index < len(calculated_list) else '',
                        diluent=diluent_list[index] if index < len(diluent_list) else '',
                        admin=admin_list[index] if index < len(admin_list) else '',
                        freq=freq_list[index] if index < len(freq_list) else '',
                    )

            messages.success(request, 'Chemotherapy chart saved successfully.')
            return redirect('chemo_chart:create')
        else:
            messages.error(request, 'Please fix the errors in the form and try again.')
    else:
        # Prepopulate data from registration, latest followup, and latest daycare
        from day_care.models import DayCareAdmission

        patient_weight = patient.weight_kg if patient.weight_kg else ""
        
        latest_chemo = ChemoChartMaster.objects.filter(patient=patient).order_by('-created_at').first()
        
        cycle_no = ""
        last_cycle_date = ""
        
        if latest_chemo:
            if latest_chemo.cycle_number is not None:
                cycle_no = str(latest_chemo.cycle_number + 1)
            else:
                cycle_no = "1"
                
            if latest_chemo.administration_date:
                last_cycle_date = latest_chemo.administration_date.strftime("%d/%m/%Y")
            elif latest_chemo.created_at:
                last_cycle_date = latest_chemo.created_at.strftime("%d/%m/%Y")
        else:
            latest_followup = FollowupVisitForm.objects.filter(patient=patient).order_by('-date_of_followup', '-id').first()
            if latest_followup:
                if latest_followup.visit_no is not None:
                    cycle_no = str(latest_followup.visit_no)
                else:
                    cycle_no = "1"
                if latest_followup.chemo_date:
                    last_cycle_date = latest_followup.chemo_date.strftime("%d/%m/%Y")
            else:
                cycle_no = "1"

        latest_daycare = DayCareAdmission.objects.filter(patient=patient).order_by('-admission_date').first()
        ward_unit = latest_daycare.bed if latest_daycare and latest_daycare.bed else ""

        form = ChemoChartMasterForm(initial={
            'weight': patient_weight,
            'bsa': patient_bsa,
            'cycle_number': cycle_no,
            'last_cycle_date': last_cycle_date,
            'ward': ward_unit
        })

    protocols = list(ChemoLoadProtocol.objects.all())
    tumour_labels = sorted({protocol.tumour_label for protocol in protocols})
    for protocol in protocols:
        protocol.tumour_ids = [protocol.tumour_label]

    return render(request, 'chemotherapy_form.html', {
        'patient': patient,
        'patient_bsa': patient_bsa,
        'form': form,
        'tumour_types': tumour_labels,
        'protocols': protocols,
        'selected_tumour': form['protocol_tumour'].value() if form.is_bound else '',
        'selected_protocol': form['protocol_name'].value() if form.is_bound else '',
        'chemo_data': form.data if form.is_bound else form.initial,
    })


def protocol_detail_json(request, protocol_id):
    try:
        p = ChemoLoadProtocol.objects.get(pk=protocol_id)
    except ChemoLoadProtocol.DoesNotExist:
        return JsonResponse({}, status=404)
    return JsonResponse(
        {
            "label": p.label,
            "frequency": p.frequency,
            "pre_hydration": p.pre_hydration,
            "post_hydration": p.post_hydration,
            "antiemetic_protocol": p.antiemetic_protocol,
            "gcsf": p.gcsf,
            "monitoring": p.monitoring,
            "additional_nursing": p.additional_nursing,
            "drugs": p.drug_schedule or [],
        }
    )
