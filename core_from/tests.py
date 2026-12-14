from django.test import TestCase

# Create your tests here.
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from core_from.models import PatientCoreForm
from registration.models import DemographicRegistrationForm


class PatientCoreFormHeightWeightTests(TestCase):
    def test_height_and_weight_are_saved_to_demographics_on_create(self):
        User = get_user_model()
        user = User.objects.create_user(username="heightweighttest", email="hw@test.com", password="secret123")

        patient = PatientCoreForm.objects.create(submitted_by=user, created_by=user, updated_by=user)
        patient.height_cm = 170
        patient.weight_kg = 65
        patient.save()

        demo = DemographicRegistrationForm.objects.get(core_form=patient)

        self.assertEqual(demo.height_cm, Decimal("170.00"))
        self.assertEqual(demo.weight_kg, Decimal("65.00"))
        self.assertEqual(patient.height_cm, Decimal("170.00"))
        self.assertEqual(patient.weight_kg, Decimal("65.00"))

    def test_bsa_calculation(self):
        User = get_user_model()
        user = User.objects.create_user(username="bsatest", email="bsa@test.com", password="secret123")
        patient = PatientCoreForm.objects.create(submitted_by=user, created_by=user, updated_by=user)
        patient.height_cm = 180
        patient.weight_kg = 80
        patient.save()

        demo = DemographicRegistrationForm.objects.get(core_form=patient)
        # sqrt(180 * 80 / 3600) = sqrt(14400 / 3600) = sqrt(4) = 2.00
        self.assertEqual(demo.bsa, Decimal("2.00"))

    def test_metadata_sync(self):
        User = get_user_model()
        user1 = User.objects.create_user(username="user1", email="user1@test.com", password="secret123")
        user2 = User.objects.create_user(username="user2", email="user2@test.com", password="secret123")

        # 1. Creation should set created_by/updated_by for all related registration forms
        patient = PatientCoreForm.objects.create(submitted_by=user1, created_by=user1, updated_by=user1)
        
        from registration.models import (
            DemographicRegistrationForm,
            ClinicalRegistrationForm,
            LabsRegistrationForm,
            TreatmentRegistrationForm,
            FollowUpRegistrationForm,
        )
        
        forms = [
            DemographicRegistrationForm.objects.get(core_form=patient),
            ClinicalRegistrationForm.objects.get(core_form=patient),
            LabsRegistrationForm.objects.get(core_form=patient),
            TreatmentRegistrationForm.objects.get(core_form=patient),
            FollowUpRegistrationForm.objects.get(core_form=patient),
        ]
        
        for f in forms:
            self.assertEqual(f.created_by, user1)
            self.assertEqual(f.updated_by, user1)
            self.assertIsNotNone(f.created_at)
            self.assertIsNotNone(f.updated_at)
            
        # Capture original created_at timestamps
        orig_created_ats = [f.created_at for f in forms]
        
        # 2. Update should update updated_by/updated_at but NOT created_by/created_at
        patient.updated_by = user2
        patient.save()
        
        # Reload forms
        forms = [
            DemographicRegistrationForm.objects.get(core_form=patient),
            ClinicalRegistrationForm.objects.get(core_form=patient),
            LabsRegistrationForm.objects.get(core_form=patient),
            TreatmentRegistrationForm.objects.get(core_form=patient),
            FollowUpRegistrationForm.objects.get(core_form=patient),
        ]
        
        for f, orig_created_at in zip(forms, orig_created_ats):
            self.assertEqual(f.created_by, user1)  # Remains user1
            self.assertEqual(f.updated_by, user2)  # Changed to user2
            self.assertEqual(f.created_at, orig_created_at)  # Remains unchanged