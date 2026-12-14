from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from datetime import date

from accounts.models import Role
from core_from.models import PatientCoreForm
from .models import (
    RadiationTherapy,
    RTOrganAtRisk,
    RTWeeklyToxicity,
    RTBrachytherapyFraction,
)


class RadiationTherapyTest(TestCase):
    def setUp(self):
        User = get_user_model()
        # Create a user with doctor role allowed by _role_allowed
        self.doctor_role, _ = Role.objects.get_or_create(code='doctor', defaults={'label': 'Doctor'})
        self.user = User.objects.create_user(
            email='drtest@example.com',
            username='drtest',
            password='testpass123',
            role=self.doctor_role,
            is_approved=True
        )

        # Create a patient record
        self.patient = PatientCoreForm.objects.create(
            submitted_by=self.user,
            first_name='John',
            last_name='Doe',
            age=45,
            hbcr_no='HBCR-12345',
        )

    def test_model_str_representations(self):
        # Create a Radiation Therapy master record
        rt = RadiationTherapy.objects.create(
            patient=self.patient,
            rt_number='RT-9988',
            protocol='definitive',
            energy='6 MV',
            technique='IMRT',
            treatment_start_date=date(2026, 1, 1),
            treatment_end_date=date(2026, 2, 1),
            total_dose='60 Gy',
            fractions=30,
            fraction_size='2.0 Gy',
            immobilization_used='Thermoplastic Mask',
            follow_up_date=date(2026, 3, 1),
            follow_up_notes='Clinical response evaluated.',
            submitted_by=self.user,
        )
        self.assertEqual(str(rt), 'RT#RT-9988 — HBCR-12345 - John Doe (no status) (Definitive)')

        # Create an OAR record
        oar = RTOrganAtRisk.objects.create(
            radiation_therapy=rt,
            oar_name='Spinal Cord',
            oar_dose='< 45 Gy',
        )
        self.assertEqual(str(oar), 'Spinal Cord: < 45 Gy')

        # Create a Weekly Toxicity record
        tox = RTWeeklyToxicity.objects.create(
            radiation_therapy=rt,
            week_number=1,
            toxicity_notes='Grade 1 erythema.',
        )
        self.assertEqual(str(tox), 'Week 1 toxicity — RT#RT-9988')

        # Create a Brachytherapy Fraction record
        frac = RTBrachytherapyFraction.objects.create(
            radiation_therapy=rt,
            fraction_date=date(2026, 2, 5),
            fraction_number=1,
            fraction_dose='6.0 Gy',
            prescription_details='Point A: 6.0 Gy',
        )
        self.assertEqual(str(frac), 'Fraction 1 (2026-02-05) — 6.0 Gy')

    def test_get_views_requiring_login(self):
        # Try to view list page without login
        response = self.client.get(reverse('radiation_therapy:list', kwargs={'patient_id': self.patient.id}))
        self.assertEqual(response.status_code, 302)  # Redirects to login

    def test_get_views_with_login(self):
        self.client.login(email='drtest@example.com', password='testpass123')

        # GET list
        response = self.client.get(reverse('radiation_therapy:list', kwargs={'patient_id': self.patient.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'radiation_therapy/radiation_therapy_list.html')

        # GET create form
        response = self.client.get(reverse('radiation_therapy:create', kwargs={'patient_id': self.patient.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'radiation_therapy/radiation_therapy_form.html')

    def test_post_create_radiation_therapy(self):
        self.client.login(email='drtest@example.com', password='testpass123')

        response = self.client.post(
            reverse('radiation_therapy:create', kwargs={'patient_id': self.patient.id}),
            {
                'rt_number': 'RT-5566',
                'protocol': 'palliative',
                'concurrent_chemo_radio': 'Yes',
                'concurrent_chemo': 'Paclitaxel weekly',
                'energy': 'Cobalt-60',
                'technique': '3DCRT',
                'treatment_start_date': '01/01/2026',
                'treatment_end_date': '20/01/2026',
                'total_dose': '30 Gy',
                'fractions': '10',
                'fraction_size': '3.0 Gy',
                'immobilization_used': 'Breast Board',
                'prescription_gtv': '30 Gy',
                'prescription_ctv': '30 Gy',
                'prescription_ptv': '28 Gy',
                'oar_name': ['Heart', 'Lungs'],
                'oar_dose': ['< 25 Gy', '< 20 Gy'],
                'toxicity_week_1': 'No toxicity',
                'toxicity_week_2': 'Mild fatigue',
                'brachytherapy_type': 'vault',
                'brachy_date': ['22/01/2026'],
                'brachy_fraction': ['1'],
                'brachy_dose': ['6.0 Gy'],
                'brachy_prescription': ['Vault surface'],
                'follow_up_date': '15/02/2026',
                'follow_up_notes': 'Doing well.',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(RadiationTherapy.objects.filter(patient=self.patient, rt_number='RT-5566').exists())
        rt = RadiationTherapy.objects.get(patient=self.patient, rt_number='RT-5566')
        self.assertEqual(rt.protocol, 'palliative')
        self.assertEqual(rt.concurrent_chemo, 'Paclitaxel weekly')
        self.assertEqual(rt.treatment_start_date, date(2026, 1, 1))
        self.assertEqual(rt.treatment_end_date, date(2026, 1, 20))

        # Check inlines are saved
        self.assertEqual(rt.oar_entries.count(), 2)
        self.assertEqual(rt.weekly_toxicities.count(), 8)
        self.assertEqual(rt.weekly_toxicities.get(week_number=2).toxicity_notes, 'Mild fatigue')
        self.assertEqual(rt.brachytherapy_fractions.count(), 1)

    def test_post_edit_radiation_therapy(self):
        # Create an existing record to edit
        rt = RadiationTherapy.objects.create(
            patient=self.patient,
            rt_number='RT-8888',
            protocol='definitive',
            energy='6 MV',
            technique='IMRT',
            treatment_start_date=date(2026, 1, 1),
            treatment_end_date=date(2026, 2, 1),
            total_dose='60 Gy',
            fractions=30,
            fraction_size='2.0 Gy',
            immobilization_used='Thermoplastic Mask',
            follow_up_date=date(2026, 3, 1),
            follow_up_notes='Old notes',
            submitted_by=self.user,
        )

        self.client.login(email='drtest@example.com', password='testpass123')

        response = self.client.post(
            reverse('radiation_therapy:edit', kwargs={'patient_id': self.patient.id, 'rt_id': rt.id}),
            {
                'rt_number': 'RT-8888-REV',
                'protocol': 'definitive',
                'concurrent_chemo_radio': 'No',
                'energy': '15 MV',
                'technique': 'VMAT',
                'treatment_start_date': '01/01/2026',
                'treatment_end_date': '01/02/2026',
                'total_dose': '60 Gy',
                'fractions': '30',
                'fraction_size': '2.0 Gy',
                'immobilization_used': 'Thermoplastic Mask',
                'follow_up_date': '05/03/2026',
                'follow_up_notes': 'Updated notes',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        rt.refresh_from_db()
        self.assertEqual(rt.rt_number, 'RT-8888-REV')
        self.assertEqual(rt.technique, 'VMAT')
        self.assertEqual(rt.follow_up_notes, 'Updated notes')

    def test_delete_radiation_therapy(self):
        rt = RadiationTherapy.objects.create(
            patient=self.patient,
            rt_number='RT-TO-DELETE',
            protocol='definitive',
            energy='6 MV',
            technique='IMRT',
            treatment_start_date=date(2026, 1, 1),
            treatment_end_date=date(2026, 2, 1),
            total_dose='60 Gy',
            fractions=30,
            fraction_size='2.0 Gy',
            immobilization_used='Thermoplastic Mask',
            follow_up_date=date(2026, 3, 1),
            follow_up_notes='To be deleted.',
            submitted_by=self.user,
        )

        self.client.login(email='drtest@example.com', password='testpass123')

        # GET delete confirm page
        response = self.client.get(reverse('radiation_therapy:delete', kwargs={'patient_id': self.patient.id, 'rt_id': rt.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'radiation_therapy/radiation_therapy_confirm_delete.html')

        # POST delete
        response = self.client.post(
            reverse('radiation_therapy:delete', kwargs={'patient_id': self.patient.id, 'rt_id': rt.id}),
            follow=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(RadiationTherapy.objects.filter(id=rt.id).exists())
