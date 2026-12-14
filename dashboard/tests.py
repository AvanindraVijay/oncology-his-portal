from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
import json

from core_from.models import PatientCoreForm
from registration.models import PatientHabit, PatientCoMorbidity
from master.models import (
    Habits, HabitOptions, CoMorbidities, CoMorbiditieOptions,
    Gender, MaritalStatus, ApprovalStatus
)
from accounts.models import Role

class PatientDashboardTestCase(TestCase):
    def setUp(self):
        User = get_user_model()
        
        # Ensure Roles exist
        self.doctor_role, _ = Role.objects.get_or_create(code='doctor', defaults={'label': 'Doctor'})
        self.admin_role, _ = Role.objects.get_or_create(code='admin', defaults={'label': 'Admin'})
        
        # Create user
        self.user = User.objects.create_user(
            email='doctor@test.com',
            username='doctor_test',
            password='password123',
            role=self.doctor_role,
            is_approved=True
        )
        self.client.login(email='doctor@test.com', password='password123')

        # Create Master Data
        self.gender_m, _ = Gender.objects.get_or_create(code='male', defaults={'label': 'Male'})
        self.marital_s, _ = MaritalStatus.objects.get_or_create(code='married', defaults={'label': 'Married'})
        self.app_status, _ = ApprovalStatus.objects.get_or_create(code='pending', defaults={'label': 'Pending'})

        # Habits Masters
        self.habit_smoking, _ = Habits.objects.get_or_create(code='smoking', defaults={'label': 'Smoking'})
        self.habit_opt_yes, _ = HabitOptions.objects.get_or_create(code='yes', defaults={'label': 'Yes'})

        # Comorbidities Masters
        self.comorb_diabetes, _ = CoMorbidities.objects.get_or_create(code='diabetes', defaults={'label': 'Diabetes'})
        self.comorb_opt_yes, _ = CoMorbiditieOptions.objects.get_or_create(code='yes', defaults={'label': 'Yes'})

    def test_core_form_submission_creates_habits_and_comorbidities(self):
        # core_form_view uses "fname", "lname", "Gender"
        payload = {
            "ri_name": "Test AIIMS",
            "hospital_reg": "REG-12345",
            "fname": "Jane",
            "lname": "Doe",
            "age": 30,
            "dob": "1995-05-05",
            "Gender": "male",
            "marital_status": "married",
            
            # Habits inputs
            "smoking": "yes",
            "smoking_duration_months": "36",
            
            # Comorbidities inputs
            "diabetes": "yes",
            "diabetes_duration_months": "12",
        }
        
        response = self.client.post(
            reverse('core_from:core_form'),
            data=payload,
            follow=True
        )
        self.assertEqual(response.status_code, 200)
        
        # Verify the form was saved
        patient = PatientCoreForm.objects.filter(demographics__patient_fullname="Jane Doe").first()
        self.assertIsNotNone(patient)
        
        # Verify related habits and comorbidities
        habit = PatientHabit.objects.filter(demographics=patient.demographics, habit=self.habit_smoking).first()
        self.assertIsNotNone(habit)
        self.assertEqual(habit.habit_option, self.habit_opt_yes)
        self.assertEqual(habit.duration_months, 36)
        
        comorb = PatientCoMorbidity.objects.filter(demographics=patient.demographics, co_morbidity=self.comorb_diabetes).first()
        self.assertIsNotNone(comorb)
        self.assertEqual(comorb.co_morbidity_option, self.comorb_opt_yes)
        self.assertEqual(comorb.duration_months, 12)

    def test_core_form_edit_preserves_existing_habits_on_resave(self):
        # Create a patient and link a PatientHabit
        patient = PatientCoreForm.objects.create(
            full_name="Jane Doe",
            created_by=self.user,
            submitted_by=self.user,
            approval_status=self.app_status
        )
        demo = patient.demographics
        
        habit = PatientHabit.objects.create(
            demographics=demo,
            habit=self.habit_smoking,
            habit_option=self.habit_opt_yes,
            duration_months=12,
        )
        
        # core_form_edit uses "first_name", "last_name", "sex"
        payload = {
            "ri_name": "Test AIIMS",
            "hospital_reg": "REG-12345",
            "first_name": "Jane",
            "last_name": "Doe Edit",
            "age": 30,
            "dob": "1995-05-05",
            "sex": "male",
            "marital_status": "married",
            
            # Habits inputs: smoking is still yes
            "smoking": "yes",
            "smoking_duration_months": "24",
        }
        
        response = self.client.post(
            reverse('core_from:patient_detail', kwargs={'patient_id': patient.id}) + "?edit=true",
            data=payload,
            follow=True
        )
        self.assertEqual(response.status_code, 200)
        
        # Check that the record was updated
        patient.refresh_from_db()
        self.assertEqual(patient.full_name, "Jane Doe Edit")
        
        new_habit = PatientHabit.objects.filter(demographics=patient.demographics, habit=self.habit_smoking).first()
        self.assertIsNotNone(new_habit)
        self.assertEqual(new_habit.duration_months, 24)

    def test_core_form_submission_creates_treatments(self):
        from master.models import TreatmentIntention, TreatmentRole, CDTDetails, TreatmentModality
        from core_from.models import TreatmentGivenPriorRI, TreatmentGivenAtRI

        # Ensure treatment masters exist
        intention, _ = TreatmentIntention.objects.get_or_create(code='curative', defaults={'label': 'Curative'})
        role, _ = TreatmentRole.objects.get_or_create(code='neoadjuvant', defaults={'label': 'Neoadjuvant'})
        cdt, _ = CDTDetails.objects.get_or_create(code='surgery_only', defaults={'label': 'Surgery Only'})
        TreatmentModality.objects.get_or_create(code='surgery', defaults={'label': 'Surgery'})
        TreatmentModality.objects.get_or_create(code='radio', defaults={'label': 'Radiotherapy'})

        payload = {
            "ri_name": "Test AIIMS",
            "hospital_reg": "REG-12345",
            "fname": "Alice",
            "lname": "Smith",
            "age": 45,
            "dob": "1980-05-05",
            "Gender": "male",
            "marital_status": "married",
            
            # Prior Treatment inputs
            "treatment_given_prior_to_registration_at_ri": "yes",
            "prior_surgery_selected": "on",
            "surgery_prior_intention": "curative",
            "surgery_prior_role": "neoadjuvant",
            "surgery_prior_cdt_details": "surgery_only",
            "prior_surgery_date": "01/05/2026",
            "prior_surgery_start": "02/05/2026",
            "prior_surgery_end": "03/05/2026",

            "prior_radio_selected": "on",
            "radiotherapy_prior_intention": "curative",
            "radiotherapy_prior_role": "neoadjuvant",
            "prior_radio_date": "05/05/2026",

            # RI Treatment inputs
            "ri_surgery_selected": "on",
            "surgery_ri_intention": "curative",
            "surgery_ri_role": "neoadjuvant",
            "surgery_ri_cdt_details": "surgery_only",
            "ri_surgery_date": "10/05/2026",
        }

        response = self.client.post(
            reverse('core_from:core_form'),
            data=payload,
            follow=True
        )
        if response.status_code != 200:
            print("SUBMISSION FAILED:", response.status_code)
            if hasattr(response, 'context') and response.context and 'messages' in response.context:
                print("MESSAGES:", [str(m) for m in response.context['messages']])
            else:
                print("CONTENT:", response.content[:1000])
        self.assertEqual(response.status_code, 200)

        # Verify the form was saved
        patient = PatientCoreForm.objects.filter(demographics__patient_fullname="Alice Smith").first()
        self.assertIsNotNone(patient)

        # Verify related prior treatments
        prior_surg = TreatmentGivenPriorRI.objects.filter(patient=patient, treatment_modality__code="surgery").first()
        self.assertIsNotNone(prior_surg)
        self.assertEqual(prior_surg.intention, intention)
        self.assertEqual(prior_surg.role, role)
        self.assertEqual(prior_surg.cdt_details, cdt)
        self.assertEqual(prior_surg.treatment_date.strftime("%d/%m/%Y"), "01/05/2026")
        self.assertEqual(prior_surg.start_date.strftime("%d/%m/%Y"), "02/05/2026")
        self.assertEqual(prior_surg.end_date.strftime("%d/%m/%Y"), "03/05/2026")

        prior_radio = TreatmentGivenPriorRI.objects.filter(patient=patient, treatment_modality__code="radio").first()
        self.assertIsNotNone(prior_radio)
        self.assertEqual(prior_radio.treatment_date.strftime("%d/%m/%Y"), "05/05/2026")

        # Verify backward compatibility properties on PatientCoreForm
        self.assertEqual(patient.prior_surgery_date.strftime("%d/%m/%Y"), "01/05/2026")
        self.assertEqual(patient.prior_surgery_start.strftime("%d/%m/%Y"), "02/05/2026")
        self.assertEqual(patient.prior_surgery_end.strftime("%d/%m/%Y"), "03/05/2026")

        # Verify RI treatment
        ri_surg = TreatmentGivenAtRI.objects.filter(patient=patient, treatment_modality__code="surgery").first()
        self.assertIsNotNone(ri_surg)
        self.assertEqual(ri_surg.treatment_date.strftime("%d/%m/%Y"), "10/05/2026")
        self.assertEqual(patient.ri_surgery_date.strftime("%d/%m/%Y"), "10/05/2026")

    def test_core_form_edit_updates_treatments(self):
        from master.models import TreatmentIntention, TreatmentRole, TreatmentModality
        from core_from.models import TreatmentGivenPriorRI

        intention, _ = TreatmentIntention.objects.get_or_create(code='curative', defaults={'label': 'Curative'})
        role, _ = TreatmentRole.objects.get_or_create(code='neoadjuvant', defaults={'label': 'Neoadjuvant'})
        surg_modality, _ = TreatmentModality.objects.get_or_create(code='surgery', defaults={'label': 'Surgery'})

        patient = PatientCoreForm.objects.create(
            full_name="Bob Jones",
            created_by=self.user,
            submitted_by=self.user,
            approval_status=self.app_status
        )

        # Pre-populate some treatment
        TreatmentGivenPriorRI.objects.create(
            patient=patient,
            treatment_modality=surg_modality,
            intention=intention,
            role=role,
            treatment_date="2026-05-01"
        )

        payload = {
            "ri_name": "Test AIIMS",
            "hospital_reg": "REG-12345",
            "first_name": "Bob",
            "last_name": "Jones Edit",
            "age": 45,
            "dob": "1980-05-05",
            "sex": "male",
            "marital_status": "married",

            # Editing prior treatment: now change dates
            "treatment_given_prior_to_registration_at_ri": "yes",
            "prior_surgery_date": "15/05/2026",
        }

        response = self.client.post(
            reverse('core_from:patient_detail', kwargs={'patient_id': patient.id}) + "?edit=true",
            data=payload,
            follow=True
        )
        self.assertEqual(response.status_code, 200)

        # Refresh
        patient.refresh_from_db()
        self.assertEqual(patient.full_name, "Bob Jones Edit")

        # Verify the record was updated with the new date
        surg = TreatmentGivenPriorRI.objects.filter(patient=patient, treatment_modality__code="surgery").first()
        self.assertIsNotNone(surg)
        self.assertEqual(surg.treatment_date.strftime("%d/%m/%Y"), "15/05/2026")

    def test_global_patient_autocomplete_search_api(self):
        # Create a test patient using the database
        patient = PatientCoreForm.objects.create(
            full_name="Alice Wonderland",
            hbcr_no="NCDIR-9999",
            created_by=self.user,
            submitted_by=self.user,
            approval_status=self.app_status
        )
        
        # Test case 1: Query with short query (<2 chars)
        response = self.client.get(reverse('dashboard:global_patient_search_api') + "?q=A")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(json.loads(response.content), [])
        
        # Test case 2: Query matching patient by name
        response = self.client.get(reverse('dashboard:global_patient_search_api') + "?q=Alice")
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['id'], patient.id)
        self.assertEqual(data[0]['name'], "Alice Wonderland")
        self.assertEqual(data[0]['uhid'], "NCDIR-9999")
        
        # Test case 3: Query matching patient by Patient Registry Number (UHID)
        response = self.client.get(reverse('dashboard:global_patient_search_api') + "?q=9999")
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['id'], patient.id)
        
        # Test case 4: Query with no matches
        response = self.client.get(reverse('dashboard:global_patient_search_api') + "?q=Nonexistent")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(json.loads(response.content), [])
