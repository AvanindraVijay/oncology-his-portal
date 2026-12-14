from django.core.management.base import BaseCommand
from master.models import (
    MethodOfFollowup, VitalStatus, DiseaseStatus, 
    TreatmentType, PlaceOfDeath, SourceOfInformation, 
    CauseOfDeathInfo
)

class Command(BaseCommand):
    help = 'Populate lookup tables for PatientFollowUpForm'

    def handle(self, *args, **kwargs):
        self.stdout.write('Populating lookup tables...')
        
        # ==========================================
        # METHOD OF FOLLOWUP
        # ==========================================
        methods = [
            {'code': 'hospital_visit', 'display_name': 'Hospital Visit', 'sort_order': 1},
            {'code': 'post_email', 'display_name': 'Post/email', 'sort_order': 2},
            {'code': 'telephone', 'display_name': 'Telephone', 'sort_order': 3},
            {'code': 'house_visit', 'display_name': 'House Visit', 'sort_order': 4},
            {'code': 'public_database', 'display_name': 'Public Database', 'sort_order': 5},
            {'code': 'special_survey', 'display_name': 'Special survey/study', 'sort_order': 6},
            {'code': 'others', 'display_name': 'Others', 'sort_order': 7},
        ]
        
        for method in methods:
            MethodOfFollowup.objects.get_or_create(
                code=method['code'],
                defaults={
                    'display_name': method['display_name'],
                    'sort_order': method['sort_order']
                }
            )
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(methods)} Method of Follow-up entries'))
        
        # ==========================================
        # VITAL STATUS
        # ==========================================
        vital_statuses = [
            {'code': 'alive', 'display_name': 'Alive'},
            {'code': 'dead', 'display_name': 'Dead'},
            {'code': 'unknown', 'display_name': 'Unknown'},
        ]
        
        for status in vital_statuses:
            VitalStatus.objects.get_or_create(
                code=status['code'],
                defaults={'display_name': status['display_name']}
            )
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(vital_statuses)} Vital Status entries'))
        
        # ==========================================
        # DISEASE STATUS
        # ==========================================
        disease_statuses = [
            {'code': 'no_evidence_of_disease', 'display_name': 'No Evidence of Disease', 'category': 'remission', 'sort_order': 1},
            {'code': 'no_evidence_of_disease_but_second_primary_present', 'display_name': 'No Evidence of Disease but Second Primary Present', 'category': 'remission', 'sort_order': 2},
            {'code': 'no_evidence_of_disease_but_other_illness_or_conditions_present', 'display_name': 'No Evidence of Disease but other illness or conditions present', 'category': 'remission', 'sort_order': 3},
            {'code': 'cancer_in_regression_residual_disease', 'display_name': 'Cancer in Regression/Residual Disease', 'category': 'improving', 'sort_order': 4},
            {'code': 'cancer_in_progression_recurrence', 'display_name': 'Cancer in Progression/Recurrence(Primary Disease and/or Metastasis)', 'category': 'progressive', 'sort_order': 5},
            {'code': 'too_advance_cachexia', 'display_name': 'Too Advanced/Cachexia', 'category': 'terminal', 'sort_order': 6},
            {'code': 'no_evidence_of_disease_but_on_chemo_hormonal_therapy', 'display_name': 'No Evidence of Disease but on chemo/hormonal therapy', 'category': 'treatment', 'sort_order': 7},
            {'code': 'others', 'display_name': 'Others(specify)', 'category': 'other', 'sort_order': 8},
            {'code': 'unknown', 'display_name': 'Unknown', 'category': 'unknown', 'sort_order': 9},
        ]
        
        for status in disease_statuses:
            DiseaseStatus.objects.get_or_create(
                code=status['code'],
                defaults={
                    'display_name': status['display_name'],
                    'category': status['category'],
                    'sort_order': status['sort_order']
                }
            )
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(disease_statuses)} Disease Status entries'))
        
        # ==========================================
        # TREATMENT TYPE
        # ==========================================
        treatment_types = [
            {'code': 'allopathic', 'display_name': 'Allopathic'},
            {'code': 'non_allopathic', 'display_name': 'Non Allopathic'},
            {'code': 'both', 'display_name': 'Both'},
        ]
        
        for treatment in treatment_types:
            TreatmentType.objects.get_or_create(
                code=treatment['code'],
                defaults={'display_name': treatment['display_name']}
            )
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(treatment_types)} Treatment Type entries'))
        
        # ==========================================
        # PLACE OF DEATH
        # ==========================================
        places = [
            {'code': 'at_reporting_institution', 'display_name': 'At Reporting Institution(RI)'},
            {'code': 'other_hospital', 'display_name': 'Other hospital'},
            {'code': 'residence', 'display_name': 'Residence'},
            {'code': 'not_available', 'display_name': 'Not available/unknown'},
            {'code': 'others', 'display_name': 'Others(specify)'},
        ]
        
        for place in places:
            PlaceOfDeath.objects.get_or_create(
                code=place['code'],
                defaults={'display_name': place['display_name']}
            )
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(places)} Place of Death entries'))
        
        # ==========================================
        # SOURCE OF INFORMATION
        # ==========================================
        sources = [
            {'code': 'civil_registration_system', 'display_name': 'Civil Registration System(local register office/municipal corporation/all-cause mortality database)', 'sort_order': 1},
            {'code': 'burial_cremation_record', 'display_name': 'Burial/Cremation record', 'sort_order': 2},
            {'code': 'voter_list', 'display_name': 'Voter List', 'sort_order': 3},
            {'code': 'aadhaar', 'display_name': 'Aadhaar', 'sort_order': 4},
            {'code': 'census', 'display_name': 'Census', 'sort_order': 5},
            {'code': 'ayushman_bharat_digital_mission_database', 'display_name': 'Ayushman Bharat Digital Mission Database', 'sort_order': 6},
            {'code': 'others_specify', 'display_name': 'Others specify', 'sort_order': 7},
            {'code': 'not_available', 'display_name': 'Not available/Unknown', 'sort_order': 8},
        ]
        
        for source in sources:
            SourceOfInformation.objects.get_or_create(
                code=source['code'],
                defaults={
                    'display_name': source['display_name'],
                    'sort_order': source['sort_order']
                }
            )
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(sources)} Source of Information entries'))
        
        # ==========================================
        # CAUSE OF DEATH INFORMATION
        # ==========================================
        causes = [
            {'code': 'ia_immediate_cause', 'display_name': 'IA Immediate Cause', 'sort_order': 1},
            {'code': 'ib_antecedent_cause', 'display_name': 'IB Antecedent Cause', 'sort_order': 2},
            {'code': 'ic_underlying_cause', 'display_name': 'IC Underlying Cause', 'sort_order': 3},
            {'code': 'ii_contributory_or_significant_conditions_or_diseases', 'display_name': 'II Contributory or Significant condition/s or Diseases/s', 'sort_order': 4},
        ]
        
        for cause in causes:
            CauseOfDeathInfo.objects.get_or_create(
                code=cause['code'],
                defaults={
                    'display_name': cause['display_name'],
                    'sort_order': cause['sort_order']
                }
            )
        self.stdout.write(self.style.SUCCESS(f'✓ Created {len(causes)} Cause of Death Info entries'))
        
        self.stdout.write(self.style.SUCCESS('\n✅ All lookup tables populated successfully!'))
