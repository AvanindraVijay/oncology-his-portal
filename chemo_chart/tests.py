from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from dashboard.models import PatientCoreForm
from FollowUp.models import FollowupVisitForm
from master.models import ChemoLoadProtocol
from .models import ChemoChartDrug, ChemoChartMaster


class ChemoChartModelTest(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
        )
        self.patient = PatientCoreForm.objects.create(
            submitted_by=self.user,
            first_name='Test',
            last_name='Patient',
        )
        self.protocol, _ = ChemoLoadProtocol.objects.update_or_create(
            code='paclitaxel_pertuzumab',
            defaults={
                'label': 'Paclitaxel + Pertuzumab',
                'tumour_label': 'Breast',
                'frequency': 'Q3W',
                'pre_hydration': '500mL NS over 1 hr before treatment',
                'post_hydration': '500mL NS over 1 hr after treatment',
                'antiemetic_protocol': 'Ondansetron 8mg IV + Dexamethasone 8mg IV',
                'gcsf': 'Consider G-CSF if ANC <1.0',
                'monitoring': 'Monitor CBC before each cycle',
                'additional_nursing': 'Observe for infusion reactions',
                'drug_schedule': [
                    {'drug': 'Paclitaxel', 'dose': '80mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'},
                    {'drug': 'Pertuzumab', 'dose': '840mg loading', 'diluent': '250mL NS', 'route': 'IV', 'duration': '60 min'},
                ],
            },
        )

    def test_master_str_representation(self):
        chart = ChemoChartMaster.objects.create(
            patient=self.patient,
            protocol_tumour=self.protocol.tumour_label,
            protocol_name=self.protocol,
            administration_date='2025-01-01',
        )
        self.assertEqual(str(chart), 'Test Patient — Paclitaxel + Pertuzumab')

    def test_drug_row_creation(self):
        chart = ChemoChartMaster.objects.create(
            patient=self.patient,
            protocol_tumour=self.protocol.tumour_label,
            protocol_name=self.protocol,
        )
        drug = ChemoChartDrug.objects.create(
            chemo_chart=chart,
            row_index=0,
            name='Drug A',
            dose_m2='100mg/m2',
            calculated_dose='150mg',
            diluent='NS 250mL',
            admin='IV',
            freq='30 mins',
        )

        self.assertEqual(str(drug), 'Drug A (100mg/m2)')
        self.assertEqual(chart.drug_rows.count(), 1)

    def test_protocol_detail_json(self):
        response = self.client.get(reverse('chemo_chart:protocol_detail_json', kwargs={'protocol_id': self.protocol.id}))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['label'], 'Paclitaxel + Pertuzumab')
        self.assertEqual(data['pre_hydration'], '500mL NS over 1 hr before treatment')
        self.assertIn('drugs', data)
        self.assertEqual(data['drugs'][0]['drug'], 'Paclitaxel')

    def test_latest_followup_prefills_cycle_number_and_last_cycle_date(self):
        self.client.force_login(self.user)
        FollowupVisitForm.objects.create(
            patient=self.patient,
            visit_no=4,
            date_of_followup=date(2026, 6, 10),
            chemo_date=date(2026, 6, 9),
        )

        response = self.client.get(reverse('chemo_chart:create', kwargs={'patient_id': self.patient.id}))

        self.assertContains(response, 'value="4"')
        self.assertContains(response, 'value="09/06/2026"')

    def test_create_chemo_chart_via_post(self):
        response = self.client.post(
            reverse('chemo_chart:create', kwargs={'patient_id': self.patient.id}),
            {
                'protocol_tumour': self.protocol.tumour_label,
                'protocol_name': self.protocol.id,
                'weight': '65',
                'bsa': '1.70',
                'cycle_number': '1',
                'administration_date': '2025-01-01',
                'pre_hydration': '500mL NS',
                'post_hydration': '500mL NS',
                'antiemetic_protocol': 'Ondansetron',
                'gcsf': 'G-CSF',
                'monitoring': 'Monitor vitals',
                'additional_nursing': 'Observe patient',
                'chemo_name[]': ['Drug A'],
                'chemo_dose_m2[]': ['100mg/m2'],
                'chemo_calculated_dose[]': ['150mg'],
                'chemo_diluent[]': ['NS 250mL'],
                'chemo_admin[]': ['IV'],
                'chemo_freq[]': ['30 mins'],
            },
            follow=False,
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(ChemoChartMaster.objects.filter(patient=self.patient, protocol_name=self.protocol).exists())
        chart = ChemoChartMaster.objects.get(patient=self.patient, protocol_name=self.protocol)
        self.assertEqual(chart.protocol_tumour, self.protocol.tumour_label)
        self.assertEqual(chart.drug_rows.count(), 1)
