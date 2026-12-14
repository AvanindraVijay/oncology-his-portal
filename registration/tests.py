from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
import json

from core_from.models import PatientCoreForm, PatientIdentification
from registration.models import PatientHabit, PatientCoMorbidity
from master.models import (
    Habits, HabitOptions, CoMorbidities, CoMorbiditieOptions,
    Gender, MaritalStatus, RHBsAg, RAntiHCV, RHIV
)
from accounts.models import Role

class PatientRegistrationTestCase(TestCase):
    def setUp(self):
        User = get_user_model()
        
        # Ensure Roles exist
        self.doctor_role, _ = Role.objects.get_or_create(code='doctor', defaults={'label': 'Doctor'})
        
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
        self.hbsag_neg, _ = RHBsAg.objects.get_or_create(code='negative', defaults={'label': 'Negative'})
        self.hcv_neg, _ = RAntiHCV.objects.get_or_create(code='negative', defaults={'label': 'Negative'})
        self.hiv_neg, _ = RHIV.objects.get_or_create(code='negative', defaults={'label': 'Negative'})

        # Habits Masters
        self.habit_smoking, _ = Habits.objects.get_or_create(code='smoking', defaults={'label': 'Smoking'})
        self.habit_alcohol, _ = Habits.objects.get_or_create(code='alcohol_use', defaults={'label': 'Alcohol Use'})
        
        self.habit_opt_yes, _ = HabitOptions.objects.get_or_create(code='yes', defaults={'label': 'Yes'})
        self.habit_opt_never, _ = HabitOptions.objects.get_or_create(code='never', defaults={'label': 'Never'})

        # Comorbidities Masters
        self.comorb_diabetes, _ = CoMorbidities.objects.get_or_create(code='diabetes', defaults={'label': 'Diabetes'})
        self.comorb_hypertension, _ = CoMorbidities.objects.get_or_create(code='hypertension', defaults={'label': 'Hypertension'})
        self.comorb_other, _ = CoMorbidities.objects.get_or_create(code='other', defaults={'label': 'Other'})
        
        self.comorb_opt_yes, _ = CoMorbiditieOptions.objects.get_or_create(code='yes', defaults={'label': 'Yes'})
        self.comorb_opt_no, _ = CoMorbiditieOptions.objects.get_or_create(code='no', defaults={'label': 'No'})

    def test_save_section1_demographics_and_one_to_many_relations(self):
        payload = {
            "r_institute": "Test AIIMS",
            "r_mdt": "MDT-999",
            "r_reg_no": "REG-12345",
            "r_fname": "John",
            "r_mname": "",
            "r_lname": "Doe",
            "r_aadhaar": "123456789012",
            "r_dob": "1990-01-01",
            "r_age": "36",
            "sex": "male",
            "r_marital": "married",
            "r_height": "175",
            "r_weight": "70",
            "r_bsa": "1.85",
            "r_phone1": "9876543210",
            "r_phone2": "8765432109",
            "r_relation": "Wife",
            "r_address": "123 Test Street",
            "r_occupation": "Engineer",
            "smoking": "yes",
            "smoking_duration_months": "24",
            "alcohol_use": "never",
            "diabetes": "yes",
            "diabetes_duration_months": "12",
            "hypertension": "no",
            "comorbidities_others": "yes",
            "comorbidities_others_specify": "Some Rare Disease",
            "comorbidities_others_duration_months": "6",
            "r_smoking_py": "2 pack-years",
            "r_family_hx_ca": "None",
            "r_allergies": "None",
            "r_medications": "Metformin 500mg",
            "r_hbsag": "negative",
            "r_hcv": "negative",
            "r_hiv": "negative",
            "r_problems": "[]"
        }

        response = self.client.post(
            reverse('registration:save_section1'),
            data=json.dumps(payload),
            content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        data_res = response.json()
        self.assertTrue(data_res['success'])
        
        # Verify DemographicRegistrationForm was saved
        from registration.models import DemographicRegistrationForm
        demographics = DemographicRegistrationForm.objects.get(id=data_res['demographics_id'])
        self.assertEqual(demographics.first_name, "John")
        self.assertEqual(demographics.last_name, "Doe")
        self.assertEqual(demographics.patient_fullname, "John Doe")
        self.assertEqual(demographics.institute, "Test AIIMS")
        
        # Check that core_form was created
        core_form = demographics.core_form
        self.assertIsNotNone(core_form)
        self.assertEqual(core_form.full_name, "John Doe")
        
        # Verify PatientIdentification (Aadhaar)
        self.assertTrue(
            PatientIdentification.objects.filter(
                patient=core_form,
                id_type__code="aadhaar",
                id_number="123456789012"
            ).exists()
        )
        
        # Verify PatientHabit records
        smoking_habit = PatientHabit.objects.filter(demographics=demographics, habit=self.habit_smoking).first()
        self.assertIsNotNone(smoking_habit)
        self.assertEqual(smoking_habit.habit_option, self.habit_opt_yes)
        self.assertEqual(smoking_habit.duration_months, 24)
        
        alcohol_habit = PatientHabit.objects.filter(demographics=demographics, habit=self.habit_alcohol).first()
        self.assertIsNotNone(alcohol_habit)
        self.assertEqual(alcohol_habit.habit_option, self.habit_opt_never)
        self.assertIsNone(alcohol_habit.duration_months)
        
        # Verify PatientCoMorbidity records
        diabetes_comorb = PatientCoMorbidity.objects.filter(demographics=demographics, co_morbidity=self.comorb_diabetes).first()
        self.assertIsNotNone(diabetes_comorb)
        self.assertEqual(diabetes_comorb.co_morbidity_option, self.comorb_opt_yes)
        self.assertEqual(diabetes_comorb.duration_months, 12)
        
        hypertension_comorb = PatientCoMorbidity.objects.filter(demographics=demographics, co_morbidity=self.comorb_hypertension).first()
        self.assertIsNotNone(hypertension_comorb)
        self.assertEqual(hypertension_comorb.co_morbidity_option, self.comorb_opt_no)
        self.assertIsNone(hypertension_comorb.duration_months)
        
        other_comorb = PatientCoMorbidity.objects.filter(demographics=demographics, co_morbidity=self.comorb_other).first()
        self.assertIsNotNone(other_comorb)
        self.assertEqual(other_comorb.co_morbidity_option, self.comorb_opt_yes)
        self.assertEqual(demographics.comorbidities_others_specify, "Some Rare Disease")
        self.assertEqual(other_comorb.duration_months, 6)

    def test_lazy_creation_of_core_form(self):
        # 1. Access the registration view
        initial_count = PatientCoreForm.objects.count()
        response = self.client.get(reverse('registration:registration'))
        self.assertEqual(response.status_code, 200)
        
        # Verify that NO PatientCoreForm was created on page load
        self.assertEqual(PatientCoreForm.objects.count(), initial_count)
        
        # 2. Save Section 1 and verify it gets created lazily
        payload = {
            "r_institute": "Lazy Test AIIMS",
            "r_fname": "Lazy",
            "r_mname": "",
            "r_lname": "Patient",
            "sex": "male",
            "r_problems": "[]"
        }
        response = self.client.post(
            reverse('registration:save_section1'),
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['success'])
        
        # Now there should be exactly one more PatientCoreForm
        self.assertEqual(PatientCoreForm.objects.count(), initial_count + 1)

    def test_core_form_properties_and_sync(self):
        # Create a new patient core form
        core_form = PatientCoreForm.objects.create(submitted_by=self.user)
        
        # Test setter/getter for names
        core_form.first_name = "Alice"
        core_form.middle_name = "B"
        core_form.last_name = "Smith"
        
        # Trigger full name calculation and update
        self.assertEqual(core_form.first_name, "Alice")
        self.assertEqual(core_form.middle_name, "B")
        self.assertEqual(core_form.last_name, "Smith")
        self.assertEqual(core_form.full_name, "Alice B Smith")
        
        # Test other properties
        core_form.marital_status_others = "Separated"
        core_form.tnm = "T1,N0,M0"
        
        self.assertEqual(core_form.marital_status_others, "Separated")
        self.assertEqual(core_form.tnm, "T1,N0,M0")
        
        # Save core_form and verify that it saves demographics and clinical models correctly
        core_form.save()
        
        # Check DemographicRegistrationForm
        from registration.models import DemographicRegistrationForm, ClinicalRegistrationForm
        demo = DemographicRegistrationForm.objects.get(core_form=core_form)
        self.assertEqual(demo.first_name, "Alice")
        self.assertEqual(demo.middle_name, "B")
        self.assertEqual(demo.last_name, "Smith")
        self.assertEqual(demo.patient_fullname, "Alice B Smith")
        self.assertEqual(demo.marital_status_others, "Separated")
        
        # Check ClinicalRegistrationForm
        clinical = ClinicalRegistrationForm.objects.get(core_form=core_form)
        self.assertEqual(clinical.tnm, "T1,N0,M0")

    def test_registration_model_string_representations(self):
        from registration.models import (
            DemographicRegistrationForm,
            ClinicalRegistrationForm,
            LabsRegistrationForm,
            TreatmentRegistrationForm,
            FollowUpRegistrationForm
        )
        
        # 1. Create patient core form
        core_form = PatientCoreForm.objects.create(
            first_name="Jane",
            last_name="Doe",
            full_name="Jane Doe",
            hospital_reg="HOSP-456",
            submitted_by=self.user
        )
        
        # 2. Get/create corresponding registration forms
        demo = DemographicRegistrationForm.objects.get(core_form=core_form)
        clinical = ClinicalRegistrationForm.objects.get(core_form=core_form)
        
        # Get/create corresponding registration forms
        labs, _ = LabsRegistrationForm.objects.get_or_create(core_form=core_form)
        treatment, _ = TreatmentRegistrationForm.objects.get_or_create(core_form=core_form)
        followup, _ = FollowUpRegistrationForm.objects.get_or_create(core_form=core_form)
        
        # 3. Verify string conversions do not raise AttributeError and contain expected values
        str_demo = str(demo)
        str_clinical = str(clinical)
        str_labs = str(labs)
        str_treatment = str(treatment)
        str_followup = str(followup)
        
        self.assertIn("Jane Doe", str_demo)
        self.assertIn("Jane Doe", str_clinical)
        self.assertIn("Jane Doe", str_labs)
        self.assertIn("Jane Doe", str_treatment)
        self.assertIn("Jane Doe", str_followup)
        
        self.assertIn("HOSP-456", str_demo)
        self.assertIn("HOSP-456", str_clinical)
        self.assertIn("HOSP-456", str_labs)
        self.assertIn("HOSP-456", str_treatment)
        self.assertIn("HOSP-456", str_followup)

    def test_registration_forms_metadata_saving(self):
        from registration.models import (
            DemographicRegistrationForm,
            ClinicalRegistrationForm,
            LabsRegistrationForm,
            TreatmentRegistrationForm,
            FollowUpRegistrationForm
        )
        
        # 1. Save Section 1 (Demographics)
        payload1 = {
            "r_institute": "Metadata Test AIIMS",
            "r_fname": "Metadata",
            "r_lname": "Patient",
            "sex": "male",
            "r_problems": "[]"
        }
        res1 = self.client.post(
            reverse('registration:save_section1'),
            data=json.dumps(payload1),
            content_type='application/json'
        )
        self.assertEqual(res1.status_code, 200)
        self.assertTrue(res1.json()['success'])
        
        demographics = DemographicRegistrationForm.objects.get(id=res1.json()['demographics_id'])
        self.assertEqual(demographics.created_by, self.user)
        self.assertEqual(demographics.updated_by, self.user)
        self.assertEqual(demographics.core_form.created_by, self.user)
        self.assertEqual(demographics.core_form.updated_by, self.user)
        
        # 2. Save Section 2 (Clinical)
        payload2 = {
            "r_cs_combined": "Clinical history details...",
            "r_diagnosis": "Colon Cancer",
            "r_organ": "Colon",
            "r_icdo_topo": "",
            "r_icdo_topo_desc": "",
            "r_icdo_morph": "",
            "r_icdo_morph_desc": "",
            "r_stage": "",
            "r_imdc": "",
            "r_risk": "",
            "r_status": "",
            "r_basis": "clinical",
            "r_basis_other": "",
            "r_stage_tnm_t": "t1",
            "r_stage_tnm_n": "n0",
            "r_stage_tnm_m": "m0",
            "laterality": "",
            "r_laterality_paired": "",
            "ecog_ps": ""
        }
        res2 = self.client.post(
            reverse('registration:save_section2'),
            data=json.dumps(payload2),
            content_type='application/json'
        )
        self.assertEqual(res2.status_code, 200)
        self.assertTrue(res2.json()['success'])
        
        clinical = ClinicalRegistrationForm.objects.get(id=res2.json()['clinical_id'])
        self.assertEqual(clinical.created_by, self.user)
        self.assertEqual(clinical.updated_by, self.user)
        self.assertEqual(clinical.core_form.updated_by, self.user)


