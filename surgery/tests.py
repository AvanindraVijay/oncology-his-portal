from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from core_from.models import PatientCoreForm
from accounts.models import Role
from surgery.models import Surgery

class SurgeryAppTestCase(TestCase):
    def setUp(self):
        User = get_user_model()
        
        # Setup Roles
        self.doctor_role, _ = Role.objects.get_or_create(code='doctor', defaults={'label': 'Doctor'})
        self.receptionist_role, _ = Role.objects.get_or_create(code='receptionist', defaults={'label': 'Receptionist'})
        
        # Setup Users
        self.doctor_user = User.objects.create_user(
            email='doctor@test.com',
            username='doctor_test',
            password='password123',
            role=self.doctor_role,
            is_approved=True
        )
        self.receptionist_user = User.objects.create_user(
            email='receptionist@test.com',
            username='receptionist_test',
            password='password123',
            role=self.receptionist_role,
            is_approved=True
        )

        # Create Patient
        self.patient = PatientCoreForm.objects.create(
            first_name="John",
            last_name="Doe",
            full_name="John Doe",
            hospital_reg="REG-100",
            submitted_by=self.doctor_user
        )

    def test_model_string_representation(self):
        # 1. Unsaved instance string check
        unsaved_surgery = Surgery(patient=self.patient)
        self.assertIn("unsaved", str(unsaved_surgery))
        self.assertIn("John Doe", str(unsaved_surgery))

        # 2. Saved instance string check
        saved_surgery = Surgery.objects.create(
            patient=self.patient,
            submitted_by=self.doctor_user,
            surgery_name="Appendectomy"
        )
        self.assertIsNotNone(saved_surgery.submitted_at)
        self.assertIn(str(saved_surgery.submitted_at.date()), str(saved_surgery))
        self.assertIn("John Doe", str(saved_surgery))

    def test_surgery_list_view_access(self):
        url = reverse('surgery:list', kwargs={'patient_id': self.patient.id})
        
        # Doctor user should have access
        self.client.login(email='doctor@test.com', password='password123')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'surgery/surgery_list.html')
        self.client.logout()

        # Receptionist user should be denied access
        self.client.login(email='receptionist@test.com', password='password123')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302) # Redirects to home page
        self.client.logout()

    def test_surgery_create_and_edit_view(self):
        self.client.login(email='doctor@test.com', password='password123')
        
        create_url = reverse('surgery:create', kwargs={'patient_id': self.patient.id})
        
        # 1. GET Create Form
        response = self.client.get(create_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'surgery/surgery_form.html')

        # 2. POST Create Form
        payload = {
            'comorbidity_htn': 'on',
            'comorbidity_dm2': 'on',
            'asa_grade': '2',
            'surgery_date': '18/06/2026',
            'surgery_name': 'Cholecystectomy',
            'surgeon_name': 'Dr. Smith'
        }
        response = self.client.post(create_url, data=payload)
        self.assertEqual(response.status_code, 302) # Redirects to surgery:list
        
        # Verify created record
        surgery_rec = Surgery.objects.filter(patient=self.patient).first()
        self.assertIsNotNone(surgery_rec)
        self.assertEqual(surgery_rec.surgery_name, 'Cholecystectomy')
        self.assertEqual(surgery_rec.surgeon_name, 'Dr. Smith')
        self.assertIn('htn', surgery_rec.comorbidities)
        self.assertIn('dm2', surgery_rec.comorbidities)
        self.assertNotIn('cad', surgery_rec.comorbidities)
        self.assertEqual(str(surgery_rec.surgery_date), '2026-06-18')

        # 3. GET Edit Form
        edit_url = reverse('surgery:edit', kwargs={'patient_id': self.patient.id, 'surgery_id': surgery_rec.id})
        response = self.client.get(edit_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'surgery/surgery_form.html')

        # 4. POST Edit Form
        payload['surgery_name'] = 'Laparoscopic Cholecystectomy'
        response = self.client.post(edit_url, data=payload)
        self.assertEqual(response.status_code, 302)
        
        # Verify updated record
        surgery_rec.refresh_from_db()
        self.assertEqual(surgery_rec.surgery_name, 'Laparoscopic Cholecystectomy')

        self.client.logout()

    def test_surgery_delete_view(self):
        # Create a surgery record
        surgery_rec = Surgery.objects.create(
            patient=self.patient,
            submitted_by=self.doctor_user,
            surgery_name="Mastectomy"
        )
        
        delete_url = reverse('surgery:delete', kwargs={'patient_id': self.patient.id, 'surgery_id': surgery_rec.id})
        
        # Login doctor
        self.client.login(email='doctor@test.com', password='password123')
        
        # GET delete confirm page
        response = self.client.get(delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'surgery/surgery_confirm_delete.html')

        # POST delete
        response = self.client.post(delete_url)
        self.assertEqual(response.status_code, 302)
        
        # Verify deletion
        self.assertFalse(Surgery.objects.filter(id=surgery_rec.id).exists())
        
        self.client.logout()
