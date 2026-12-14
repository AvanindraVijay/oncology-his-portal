"""
Master lookup / reference tables for the Hospital-Based Cancer Registry (HBCR) system.

All dropdown/choice fields are extracted into dedicated master lookup tables.
Each lookup table follows the pattern:
  - code  : short unique identifier  (matches the HTML form value)
  - label : human-readable display name

Master tables are auto-seeded after every `python manage.py migrate` via the
post_migrate signal (see seed_master_tables below).
"""

from django.db import models
from django.db.models.signals import post_migrate
from django.dispatch import receiver
from django.apps import apps


# =============================================================================
# AUTO-SEED
# Runs automatically after every `python manage.py migrate`.
# Uses get_or_create — safe to run multiple times.
# =============================================================================

MASTER_SEED_DATA = {
    # ── Shared: Habits ────────────────────────────────────────────────────────
    "master.Habits": [
        ("smoking", "Smoking"),
        ("smokeless", "Smokeless"),
        ("betel_nut_wit_tobacco", "Betel Nut with Tobacco"),
        ("betel_nut_without_tobacco", "Betel Nut without Tobacco"),
        ("alcohol_use", "Alcohol Use"),
        
    ],
    "master.HabitOptions": [
        ("yes", "Yes"),
        ("never", "Never"),
        ("unknown", "Unknown"),
    ],
    # ── Shared: Co-Morbidities ────────────────────────────────────────────────
    "master.CoMorbidities": [
        ("tuberculosis", "Tuberculosis"),
        ("hypertension", "Hypertension"),
        ("diabetes", "Diabetes"),
        ("ischemic_heart_disease", "Ischemic Heart Disease"),
        ("bronchial_asthma_copd", "Bronchial Asthma/COPD"),
        ("stroke", "Stroke"),
        ("depression", "Depression"),
        ("chronic_hepatitis_b", "Chronic Hepatitis B"),
        ("chronic_hepatitis_c", "Chronic Hepatitis C"),
        ("nafld", "NAFLD"),
        ("chronic_kidney_diseases", "Chronic Kidney Diseases"),
        ("hiv_aids", "HIV/AIDS"),
        ("hypothyroidism", "Hypothyroidism"),
        ("other", "Others(specify)"),
    ],
    
    "master.CoMorbiditieOptions": [
        ("yes", "Yes"),
        ("no", "No"),
        ("unknown", "Unknown"),
    ],
    # ── Section I ─────────────────────────────────────────────────────────────
    "master.CaseRegistrationThrough": [
        ("out_patient", "Out-patient"),
        ("in_patient_elective", "In-patient (elective)"),
        ("in_patient_emergency", "In-patient (emergency)"),
        ("other", "Others (specify)"),
    ],
    "master.ReferralType": [
        ("self", "Self"),
        ("other_hospital_health_facility", "Other Hospital / Health Facility"),
        ("screen_detected", "Screen Detected Referral"),
        ("unknown", "Unknown"),
    ],
    # ── Section II ────────────────────────────────────────────────────────────
    "master.Gender": [
        ("male", "Male"),
        ("female", "Female"),
        ("others", "Others"),
    ],
    "master.UniqueIdentificationType": [
        ("aadhaar", "AADHAAR"),
        ("voter_id", "Voter ID"),
        ("abha_health_id", "ABHA (Health ID)"),
        ("passport_number", "Passport Number"),
        ("beneficiary_health_scheme_name", "Beneficiary Health Scheme Name/No."),
        ("ab_pmjay_id", "AB-PMJAY ID"),
        ("others", "Others"),
        ("unknown", "Unknown"),
    ],
    "master.ResidenceType": [
        ("urban", "Urban Areas (Town / Cities)"),
        ("rural", "Non-urban / Rural Areas"),
    ],
    "master.RelativeType": [
        ("father", "Father"),
        ("mother", "Mother"),
        ("husband", "Husband"),
        ("wife", "Wife"),
        ("son", "Son"),
        ("daughter", "Daughter"),
        ("other", "Others (Friend / Accompanying Person)"),
    ],
    "master.City": [],
    "master.State": [
        # -------- STATES --------
        ("AP", "Andhra Pradesh"),
        ("AR", "Arunachal Pradesh"),
        ("AS", "Assam"),
        ("BR", "Bihar"),
        ("CG", "Chhattisgarh"),
        ("GA", "Goa"),
        ("GJ", "Gujarat"),
        ("HR", "Haryana"),
        ("HP", "Himachal Pradesh"),
        ("JH", "Jharkhand"),
        ("KA", "Karnataka"),
        ("KL", "Kerala"),
        ("MP", "Madhya Pradesh"),
        ("MH", "Maharashtra"),
        ("MN", "Manipur"),
        ("ML", "Meghalaya"),
        ("MZ", "Mizoram"),
        ("NL", "Nagaland"),
        ("OD", "Odisha"),
        ("PB", "Punjab"),
        ("RJ", "Rajasthan"),
        ("SK", "Sikkim"),
        ("TN", "Tamil Nadu"),
        ("TS", "Telangana"),
        ("TR", "Tripura"),
        ("UP", "Uttar Pradesh"),
        ("UK", "Uttarakhand"),
        ("WB", "West Bengal"),
        # -------- UNION TERRITORIES --------
        ("AN", "Andaman and Nicobar Islands"),
        ("CH", "Chandigarh"),
        ("DN", "Dadra and Nagar Haveli and Daman and Diu"),
        ("DL", "Delhi"),
        ("JK", "Jammu and Kashmir"),
        ("LA", "Ladakh"),
        ("LD", "Lakshadweep"),
        ("PY", "Puducherry"),
    ],
    "master.MaritalStatus": [
        ("unmarried", "Unmarried"),
        ("married", "Married"),
        ("widowed", "Widowed"),
        ("divorced", "Divorced"),
        ("separated", "Separated"),
        ("other", "Others (specify)"),
        ("unknown", "Unknown"),
    ],
    "master.EducationLevel": [
        ("not_applicable", "Not applicable (children below 7 years)"),
        ("illiterate", "Illiterate"),
        ("literate", "Literate"),
        ("primary", "Primary"),
        ("middle", "Middle"),
        ("secondary_higher_secondary", "Secondary / Higher Secondary"),
        ("technical_after_matric", "Technical - after matric"),
        ("graduate_and_above", "Graduate and above"),
        ("other", "Others (specify)"),
        ("unknown", "Unknown"),
    ],
    # ── Section III ───────────────────────────────────────────────────────────
    "master.CancerType": [
        ("same", "Same Cancer"),
        ("other", "Other Cancers"),
    ],
    "master.RelativeDegree": [
        ("first", "First Degree"),
        ("second", "Second Degree"),
        ("other", "Others"),
    ],
    "master.MethodOfDiagnosis": [
        ("clinical_only", "Clinical Only"),
        ("microscopic", "Microscopic"),
        ("x_ray_imaging", "X-Ray / Imaging Techniques"),
        ("dco", "DCO"),
        ("others", "Others"),
    ],
    "master.MicroscopicMethod": [
        ("01", "Histology of Primary"),
        ("02", "Histology of Metastasis"),
        ("03", "Autopsy with Histology"),
        ("04", "Bone Marrow"),
        ("05", "Blood Film"),
        ("06", "Cytology of Primary"),
        ("07", "Cytology of Metastasis"),
        ("08", "Immunohistochemistry"),
        ("09", "Cytogenetics"),
        ("10", "Flow Cytometry"),
        ("other", "Others (Specify)"),
    ],
    "master.XRayMethod": [
        ("x_ray", "X-Ray"),
        ("isotope_scan", "Isotope Scan"),
        ("pet_scan", "PET Scan"),
        ("mri", "MRI"),
        ("ct_scan", "CT Scan"),
        ("ultrasonography", "Ultrasonography"),
        ("angiography", "Angiography"),
        ("other", "Others (Specify)"),
    ],
    "master.DiagnosticOtherMethod": [
        ("endoscopy", "Endoscopy"),
        ("surgery_without_histology", "Surgery without Histology"),
        ("biochemical_immunological_tests", "Specific Biochemical and/or Immunological Tests",),
        ("biological_markers", "Biological Markers"),
        ("other", "Others (Specify)"),
    ],
    "master.Laterality": [
        ("not_a_paired_site", "Not a Paired Site"),
        ("paired_site", "Paired Site"),
        ("unknown", "Unknown"),
    ],
    "master.LateralityPairedSite": [
        ("right", "Right"),
        ("left", "Left"),
        ("only_one_side", "Only one side involved, right or left origin unknown"),
        ("bilateral", "Bilateral involvement, laterality origin unknown"),
        ("midline", "Paired site midline tumour"),
        ("paired_unknown", "Paired site, laterality unknown"),
    ],
    "master.SequenceType": [
        ("one_primary", "One primary only"),
        ("first", "First of two or more primaries"),
        ("second", "Second of two or more primaries"),
        ("third", "Third of three or more primaries"),
        ("unspecified", "Unspecified sequence number"),
    ],
    # ── Section IV ────────────────────────────────────────────────────────────
    "master.ClinicalExtentOfDisease": [
        ("in_situ", "In-situ / benign / pre-invasive"),
        ("localized", "Localized"),
        ("direct_extension", "Direct Extension"),
        ("regional_nodes", "Regional Nodes"),
        ("direct_extension_nodes", "Direct Extension with Regional Nodes"),
        ("distant_metastasis", "Distant metastasis"),
        ("not_applicable", "Not Applicable"),
        ("recurrence", "Recurrence"),
        ("unknown_primary", "Unknown Primary"),
        ("other", "Others (specify)"),
    ],
    "master.StagingSystem": [
        ("tnm", "TNM"),
        ("figo", "FIGO"),
        ("ann_arbor", "Ann Arbor"),
        ("toronto", "Toronto Stage System"),
        ("not_applicable", "Not Applicable"),
        ("lugano", "Lugano"),
        ("cog", "COG"),
        ("other", "Others (specify)"),
        ("unknown", "Unknown"),
    ],
    "master.TreatmentAllopathicType": [
        ("allopathic", "Allopathic"),
        ("non_allopathic", "Non-Allopathic"),
        ("both", "Both"),
    ],
    "master.TreatmentIntention": [
        ("curative", "Curative"),
        ("palliative", "Palliative"),
        ("symptomatic", "Symptomatic"),
        ("no_treatment", "No Treatment"),
    ],
    "master.TreatmentRole": [
        ("neo_adjuvant", "Neo Adjuvant"),
        ("definitive", "Definitive"),
        ("adjuvant", "Adjuvant"),
        ("concurrent", "Concurrent"),
    ],
    "master.CDTDetails": [
        ("completed", "Completed Treatment"),
        ("no_treatment", "No Treatment"),
        ("advised_not_accepted", "Treatment Advised but Not Accepted"),
        ("incomplete", "Incomplete Treatment"),
    ],
    "master.TargetedTherapyType": [
        ("tyrosine_kinase", "Tyrosine Kinase Inhibitors"),
        ("immunotherapy", "Immunotherapy"),
        ("monoclonal", "Monoclonal Antibodies"),
        ("antibody_drug", "Antibody Drug Conjugate"),
        ("cdk", "CDK 4/6 Inhibitors"),
        ("mtor", "mTOR Inhibitors"),
        ("parp", "PARP Inhibitors"),
        ("not_given", "Not Given"),
        ("other", "Others (specify)"),
        ("unknown", "Unknown"),
    ],
    # ── Section V ─────────────────────────────────────────────────────────────
    "master.ECOGStatus": [
        ("fully_active", "Grade 0 - Fully active; no restrictions"),
        (
            "restricted_activity",
            "Grade 1 - Restricted in strenuous activity; ambulatory",
        ),
        (
            "ambulatory_self_care",
            "Grade 2 - Ambulatory; capable of self-care; active >50% of waking hours",
        ),
        (
            "limited_self_care",
            "Grade 3 - Limited self-care; confined to bed/chair >50% of waking hours",
        ),
        (
            "completely_disabled",
            "Grade 4 - Completely disabled; no self-care; totally confined",
        ),
        ("death", "Grade 5 - Death"),
    ],
    # ── Follow-up ─────────────────────────────────────────────────────────────
    # "master.MethodOfFollowUp": [
    #     ("hospital_visit", "Hospital Visit"),
    #     ("post_email", "Post / Email"),
    #     ("telephone", "Telephone"),
    #     ("house_visit", "House Visit"),
    #     ("public_database", "Public Database"),
    #     ("special_survey", "Special survey / study"),
    #     ("others", "Others"),
    # ],
    # "master.VitalStatus": [
    #     ("alive", "Alive"),
    #     ("dead", "Dead"),
    #     ("unknown", "Unknown"),
    # ],
    # "master.DiseaseStatus": [
    #     ("no_evidence_of_disease", "No Evidence of Disease"),
    #     (
    #         "no_evidence_of_disease_but_second_primary_present",
    #         "No Evidence of Disease but Second Primary Present",
    #     ),
    #     ("evidence_of_disease", "Evidence of Disease"),
    #     ("unknown", "Unknown"),
    # ],
    # ── Approval ──────────────────────────────────────────────────────────────
    "master.ApprovalStatus": [
        ("pending", "Pending Review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("revision", "Needs Revision"),
    ],
    # ── Schedule ──────────────────────────────────────────────────────────────
    "master.ScheduleUrgency": [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
    ],
    # ── ICD-O-3 Topography (Primary & Secondary Sites) ───────────────────────
    "master.ICDOTopography": [
        ("C00.9", "Lip, NOS", "C00"),
        ("C01.9", "Base of tongue, NOS", "C01"),
        ("C02.9", "Tongue, NOS", "C02"),
        ("C02.0", "Dorsal surface of tongue", "C02"),
        ("C02.1", "Border of tongue", "C02"),
        ("C02.2", "Ventral surface of tongue", "C02"),
        ("C03.9", "Gum, NOS", "C03"),
        ("C04.9", "Floor of mouth, NOS", "C04"),
        ("C05.0", "Hard palate", "C05"),
        ("C05.1", "Soft palate, NOS", "C05"),
        ("C06.9", "Mouth, NOS / Oral cavity", "C06"),
        ("C07.9", "Parotid gland", "C07"),
        ("C08.0", "Submandibular gland", "C08"),
        ("C08.1", "Sublingual gland", "C08"),
        ("C09.9", "Tonsil, NOS", "C09"),
        ("C10.9", "Oropharynx, NOS", "C10"),
        ("C11.9", "Nasopharynx, NOS", "C11"),
        ("C12.9", "Pyriform sinus", "C12"),
        ("C13.9", "Hypopharynx, NOS", "C13"),
        ("C14.0", "Pharynx, NOS", "C14"),
        ("C15.9", "Oesophagus, NOS", "C15"),
        ("C15.0", "Cervical oesophagus", "C15"),
        ("C15.1", "Thoracic oesophagus", "C15"),
        ("C15.2", "Abdominal oesophagus", "C15"),
        ("C16.9", "Stomach, NOS", "C16"),
        ("C16.0", "Cardia / Cardio-oesophageal junction", "C16"),
        ("C16.1", "Fundus of stomach", "C16"),
        ("C16.2", "Body of stomach", "C16"),
        ("C16.3", "Gastric antrum", "C16"),
        ("C16.4", "Pylorus", "C16"),
        ("C17.9", "Small intestine, NOS", "C17"),
        ("C18.9", "Colon, NOS", "C18"),
        ("C18.0", "Caecum", "C18"),
        ("C18.2", "Ascending colon", "C18"),
        ("C18.4", "Transverse colon", "C18"),
        ("C18.5", "Splenic flexure of colon", "C18"),
        ("C18.6", "Descending colon", "C18"),
        ("C18.7", "Sigmoid colon", "C18"),
        ("C19.9", "Rectosigmoid junction", "C19"),
        ("C20.9", "Rectum, NOS", "C20"),
        ("C21.0", "Anus, NOS", "C21"),
        ("C21.1", "Anal canal", "C21"),
        ("C22.0", "Liver, NOS", "C22"),
        ("C22.1", "Intrahepatic bile duct", "C22"),
        ("C23.9", "Gallbladder", "C23"),
        ("C24.0", "Extrahepatic bile duct", "C24"),
        ("C24.1", "Ampulla of Vater", "C24"),
        ("C25.9", "Pancreas, NOS", "C25"),
        ("C25.0", "Head of pancreas", "C25"),
        ("C25.1", "Body of pancreas", "C25"),
        ("C25.2", "Tail of pancreas", "C25"),
        ("C26.9", "Gastrointestinal tract, NOS", "C26"),
        ("C30.0", "Nasal cavity", "C30"),
        ("C30.1", "Middle ear", "C30"),
        ("C31.0", "Maxillary sinus", "C31"),
        ("C31.1", "Ethmoid sinus", "C31"),
        ("C32.9", "Larynx, NOS", "C32"),
        ("C32.0", "Glottis", "C32"),
        ("C32.1", "Supraglottis", "C32"),
        ("C32.2", "Subglottis", "C32"),
        ("C33.9", "Trachea", "C33"),
        ("C34.9", "Bronchus and lung, NOS", "C34"),
        ("C34.1", "Upper lobe, lung", "C34"),
        ("C34.2", "Middle lobe, lung", "C34"),
        ("C34.3", "Lower lobe, lung", "C34"),
        ("C37.9", "Thymus", "C37"),
        ("C38.0", "Heart", "C38"),
        ("C38.4", "Pleura, NOS", "C38"),
        ("C40.9", "Bone of limb, NOS", "C40"),
        ("C41.9", "Bone, NOS", "C41"),
        ("C41.0", "Bones of skull and face", "C41"),
        ("C41.2", "Vertebral column", "C41"),
        ("C41.3", "Rib, sternum, clavicle", "C41"),
        ("C41.4", "Pelvic bones", "C41"),
        ("C42.0", "Blood (haematopoietic)", "C96"),
        ("C42.1", "Bone marrow", "C96"),
        ("C42.3", "Spleen", "C96"),
        ("C44.9", "Skin, NOS", "C44"),
        ("C44.0", "Skin of lip, NOS", "C44"),
        ("C44.1", "Skin of eyelid", "C44"),
        ("C44.2", "Skin of ear", "C44"),
        ("C44.3", "Skin of face, NOS", "C44"),
        ("C44.4", "Skin of scalp and neck", "C44"),
        ("C44.5", "Skin of trunk", "C44"),
        ("C44.6", "Skin of upper limb", "C44"),
        ("C44.7", "Skin of lower limb", "C44"),
        ("C47.9", "Peripheral nerves, NOS", "C47"),
        ("C48.0", "Retroperitoneum", "C48"),
        ("C48.1", "Specified parts of peritoneum", "C48"),
        ("C49.9", "Connective and soft tissue, NOS", "C49"),
        ("C50.9", "Breast, NOS", "C50"),
        ("C50.0", "Nipple and areola", "C50"),
        ("C50.1", "Central portion of breast", "C50"),
        ("C50.2", "Upper inner quadrant of breast", "C50"),
        ("C50.3", "Lower inner quadrant of breast", "C50"),
        ("C50.4", "Upper outer quadrant of breast", "C50"),
        ("C50.5", "Lower outer quadrant of breast", "C50"),
        ("C51.9", "Vulva, NOS", "C51"),
        ("C52.9", "Vagina, NOS", "C52"),
        ("C53.9", "Cervix uteri, NOS", "C53"),
        ("C53.0", "Endocervix", "C53"),
        ("C53.1", "Exocervix", "C53"),
        ("C54.1", "Endometrium", "C54"),
        ("C54.9", "Corpus uteri, NOS", "C54"),
        ("C55.9", "Uterus, NOS", "C55"),
        ("C56.9", "Ovary", "C56"),
        ("C57.0", "Fallopian tube", "C57"),
        ("C58.9", "Placenta", "C58"),
        ("C60.9", "Penis, NOS", "C60"),
        ("C61.9", "Prostate gland", "C61"),
        ("C62.9", "Testis, NOS", "C62"),
        ("C64.9", "Kidney, NOS", "C64"),
        ("C65.9", "Renal pelvis", "C65"),
        ("C66.9", "Ureter", "C66"),
        ("C67.9", "Bladder, NOS", "C67"),
        ("C67.0", "Trigone of bladder", "C67"),
        ("C67.1", "Dome of bladder", "C67"),
        ("C68.9", "Urinary system, NOS", "C68"),
        ("C69.0", "Conjunctiva", "C69"),
        ("C69.2", "Retina", "C69"),
        ("C69.4", "Ciliary body", "C69"),
        ("C69.5", "Lacrimal gland", "C69"),
        ("C69.6", "Orbit, NOS", "C69"),
        ("C70.0", "Cerebral meninges", "C70"),
        ("C70.1", "Spinal meninges", "C70"),
        ("C71.9", "Brain, NOS", "C71"),
        ("C71.0", "Cerebrum", "C71"),
        ("C71.1", "Frontal lobe", "C71"),
        ("C71.2", "Temporal lobe", "C71"),
        ("C71.3", "Parietal lobe", "C71"),
        ("C71.4", "Occipital lobe", "C71"),
        ("C71.5", "Ventricle of brain", "C71"),
        ("C71.6", "Cerebellum, NOS", "C71"),
        ("C71.7", "Brain stem", "C71"),
        ("C72.0", "Spinal cord", "C72"),
        ("C72.3", "Optic nerve", "C72"),
        ("C73.9", "Thyroid gland", "C73"),
        ("C74.0", "Cortex of adrenal gland", "C74"),
        ("C74.1", "Medulla of adrenal gland", "C74"),
        ("C75.0", "Parathyroid gland", "C75"),
        ("C75.1", "Pituitary gland", "C75"),
        ("C75.5", "Pineal gland", "C75"),
        ("C76.0", "Head, face or neck, NOS", "C76"),
        ("C76.1", "Thorax, NOS", "C76"),
        ("C76.2", "Abdomen, NOS", "C76"),
        ("C76.3", "Pelvis, NOS", "C76"),
        ("C77.0", "Lymph nodes of head, face and neck", "C77"),
        ("C77.1", "Intrathoracic lymph nodes", "C77"),
        ("C77.2", "Intra-abdominal lymph nodes", "C77"),
        ("C77.3", "Lymph nodes of axilla or arm", "C77"),
        ("C77.4", "Lymph nodes of inguinal region or leg", "C77"),
        ("C77.5", "Pelvic lymph nodes", "C77"),
        ("C77.9", "Lymph node, NOS", "C77"),
        ("C80.9", "Unknown primary site", "C80"),
    ],
    # ── ICD-O-3 Morphology (Primary Histology & Metastasis) ─────────────────
    "master.ICDOMorphology": [
        ("8000/0", "Neoplasm, benign"),
        ("8000/1", "Neoplasm, uncertain behaviour"),
        ("8000/3", "Neoplasm, malignant"),
        ("8001/3", "Tumour cells, malignant"),
        ("8010/0", "Epithelial tumour, benign"),
        ("8010/3", "Carcinoma, NOS"),
        ("8020/3", "Carcinoma, undifferentiated, NOS"),
        ("8021/3", "Carcinoma, anaplastic, NOS"),
        ("8050/3", "Papillary carcinoma, NOS"),
        ("8051/3", "Verrucous carcinoma, NOS"),
        ("8070/3", "Squamous cell carcinoma, NOS"),
        ("8071/3", "Squamous cell carcinoma, keratinising, NOS"),
        ("8072/3", "Squamous cell carcinoma, large cell, nonkeratinising"),
        ("8140/0", "Adenoma, NOS"),
        ("8140/2", "Adenocarcinoma in situ, NOS"),
        ("8140/3", "Adenocarcinoma, NOS"),
        ("8144/3", "Adenocarcinoma, intestinal type"),
        ("8145/3", "Carcinoma, diffuse type"),
        ("8200/0", "Eccrine dermal cylindroma"),
        ("8200/3", "Adenoid cystic carcinoma"),
        ("8210/0", "Adenomatous polyp, NOS"),
        ("8260/3", "Papillary adenocarcinoma, NOS"),
        ("8265/3", "Micropapillary carcinoma"),
        ("8310/3", "Clear cell adenocarcinoma, NOS"),
        ("8312/3", "Renal cell carcinoma, NOS"),
        ("8380/3", "Endometrioid adenocarcinoma, NOS"),
        ("8440/0", "Cystadenoma, NOS"),
        ("8441/3", "Serous cystadenocarcinoma, NOS"),
        ("8480/3", "Mucinous adenocarcinoma"),
        ("8481/3", "Mucin-producing adenocarcinoma"),
        ("8490/3", "Signet ring cell carcinoma"),
        ("8500/2", "Intraductal carcinoma, noninfiltrating, NOS"),
        ("8500/3", "Infiltrating duct carcinoma, NOS"),
        ("8510/3", "Medullary carcinoma, NOS"),
        ("8520/3", "Lobular carcinoma, NOS"),
        ("8521/3", "Infiltrating ductular carcinoma"),
        ("8522/3", "Infiltrating duct and lobular carcinoma"),
        ("8550/3", "Acinar cell carcinoma"),
        ("8560/3", "Adenosquamous carcinoma"),
        ("8570/3", "Adenocarcinoma with squamous metaplasia"),
        ("8575/3", "Metaplastic carcinoma, NOS"),
        ("8720/3", "Malignant melanoma, NOS"),
        ("8800/3", "Sarcoma, NOS"),
        ("8810/3", "Fibrosarcoma, NOS"),
        ("8850/3", "Liposarcoma, NOS"),
        ("8890/3", "Leiomyosarcoma, NOS"),
        ("8900/3", "Rhabdomyosarcoma, NOS"),
        ("9100/3", "Choriocarcinoma, NOS"),
        ("9140/3", "Kaposi sarcoma"),
        ("9180/3", "Osteosarcoma, NOS"),
        ("9220/3", "Chondrosarcoma, NOS"),
        ("9260/3", "Ewing sarcoma"),
        ("9380/3", "Glioma, malignant"),
        ("9400/3", "Astrocytoma, NOS"),
        ("9440/3", "Glioblastoma, NOS"),
        ("9500/3", "Neuroblastoma, NOS"),
        ("9590/3", "Malignant lymphoma, NOS"),
        ("9650/3", "Hodgkin lymphoma, NOS"),
        ("9680/3", "Malignant lymphoma, large B-cell, diffuse, NOS (DLBCL)"),
        ("9700/3", "Mycosis fungoides"),
        ("9732/3", "Plasma cell myeloma (Multiple myeloma)"),
        ("9800/3", "Leukaemia, NOS"),
        ("9820/3", "Lymphoid leukaemia, NOS"),
        ("9861/3", "Acute myeloid leukaemia, NOS"),
        ("9875/3", "Chronic myelogenous leukaemia, BCR-ABL1 positive"),
        ("8004/3", "Malignant tumour, fusiform cell type"),
        ("8022/3", "Pleomorphic carcinoma"),
        ("8041/3", "Small cell carcinoma, NOS"),
        ("8046/3", "Non-small cell carcinoma"),
        ("8082/3", "Lymphoepithelial carcinoma"),
        ("8083/3", "Basaloid squamous cell carcinoma"),
        ("8090/3", "Basal cell carcinoma, NOS"),
        ("8120/3", "Transitional cell / Urothelial carcinoma, NOS"),
        ("8130/3", "Papillary transitional cell carcinoma"),
        ("8160/3", "Cholangiocarcinoma"),
        ("8170/3", "Hepatocellular carcinoma, NOS (HCC)"),
        ("8180/3", "Combined hepatocellular carcinoma and cholangiocarcinoma"),
        ("8240/1", "Carcinoid tumour, NOS (well-differentiated NET G1)"),
        ("8240/3", "Carcinoid tumour, malignant"),
        ("8246/3", "Neuroendocrine carcinoma, NOS (NEC)"),
        ("8247/3", "Merkel cell carcinoma"),
        ("8249/3", "Atypical carcinoid tumour (NET G2)"),
        ("8330/3", "Follicular adenocarcinoma, NOS (thyroid)"),
        ("8337/3", "Poorly differentiated carcinoma (thyroid)"),
        ("8340/3", "Papillary carcinoma, follicular variant (thyroid)"),
        ("8341/3", "Papillary microcarcinoma (thyroid)"),
        ("8345/3", "Medullary carcinoma with amyloid stroma (thyroid)"),
        ("8370/3", "Adrenal cortical carcinoma"),
        ("8430/3", "Mucoepidermoid carcinoma"),
        ("8453/3", "Intraductal papillary-mucinous carcinoma (IPMC), invasive"),
        ("8460/3", "Papillary serous cystadenocarcinoma"),
        ("8462/1", "Serous borderline tumour (low malignant potential)"),
        ("8503/0", "Intraductal papilloma (breast)"),
        ("8514/3", "Inflammatory carcinoma (breast)"),
        ("8600/0", "Thecoma, NOS"),
        ("8620/1", "Granulosa cell tumour (ovary)"),
        ("8680/1", "Paraganglioma, NOS"),
        ("8700/0", "Phaeochromocytoma, NOS"),
        ("8700/3", "Phaeochromocytoma, malignant"),
        ("8721/3", "Nodular melanoma"),
        ("8742/3", "Lentigo maligna melanoma"),
        ("8743/3", "Superficial spreading melanoma"),
        ("8744/3", "Acral lentiginous melanoma"),
        ("8745/3", "Desmoplastic melanoma"),
        ("8806/3", "Desmoplastic small round cell tumour"),
        ("8815/3", "Solitary fibrous tumour, malignant"),
        (
            "8830/3",
            "Malignant fibrous histiocytoma (MFH / undifferentiated pleomorphic sarcoma)",
        ),
        ("8832/3", "Dermatofibrosarcoma protuberans (DFSP)"),
        ("8851/3", "Well-differentiated liposarcoma / Atypical lipomatous tumour"),
        ("8852/3", "Myxoid liposarcoma"),
        ("8854/3", "Pleomorphic liposarcoma"),
        ("8858/3", "Dedifferentiated liposarcoma"),
        ("8910/3", "Embryonal rhabdomyosarcoma"),
        ("8920/3", "Alveolar rhabdomyosarcoma"),
        ("8930/3", "Endometrial stromal sarcoma"),
        ("8960/3", "Nephroblastoma, NOS (Wilms tumour)"),
        ("8963/3", "Malignant rhabdoid tumour"),
        ("8970/3", "Hepatoblastoma"),
        ("9020/3", "Phyllodes tumour, malignant (breast)"),
        ("9060/3", "Dysgerminoma"),
        ("9061/3", "Seminoma, NOS"),
        ("9070/3", "Embryonal carcinoma, NOS"),
        ("9071/3", "Yolk sac tumour"),
        ("9080/3", "Teratoma, malignant"),
        ("9085/3", "Mixed germ cell tumour"),
        ("9120/3", "Angiosarcoma"),
        ("9240/3", "Mesenchymal chondrosarcoma"),
        ("9250/3", "Giant cell tumour of bone, malignant"),
        ("9364/3", "Peripheral primitive neuroectodermal tumour (pPNET)"),
        ("9370/3", "Chordoma, NOS"),
        ("9401/3", "Astrocytoma, anaplastic (Grade III)"),
        ("9442/3", "Gliosarcoma"),
        ("9445/3", "Glioblastoma, IDH-mutant"),
        ("9450/3", "Oligodendroglioma, NOS (Grade II)"),
        ("9451/3", "Oligodendroglioma, anaplastic (Grade III)"),
        ("9470/3", "Medulloblastoma, NOS"),
        ("9508/3", "Atypical teratoid/rhabdoid tumour (ATRT)"),
        ("9510/3", "Retinoblastoma, NOS"),
        ("9540/3", "Malignant peripheral nerve sheath tumour (MPNST)"),
        ("9560/0", "Schwannoma (Neurilemoma), NOS"),
        ("9651/3", "Hodgkin lymphoma, lymphocyte-rich"),
        ("9652/3", "Hodgkin lymphoma, mixed cellularity"),
        ("9659/3", "Nodular lymphocyte predominant Hodgkin lymphoma (NLPHL)"),
        ("9663/3", "Hodgkin lymphoma, nodular sclerosis"),
        ("9670/3", "Small lymphocytic lymphoma / CLL"),
        ("9673/3", "Mantle cell lymphoma"),
        ("9687/3", "Burkitt lymphoma, NOS"),
        ("9689/3", "Splenic marginal zone lymphoma"),
        ("9690/3", "Follicular lymphoma, NOS"),
        (
            "9699/3",
            "Extranodal marginal zone lymphoma of mucosa-associated lymphoid tissue (MALT)",
        ),
        ("9701/3", "Sézary syndrome"),
        ("9702/3", "Peripheral T-cell lymphoma, NOS"),
        ("9705/3", "Angioimmunoblastic T-cell lymphoma (AITL)"),
        ("9714/3", "Anaplastic large cell lymphoma, ALK-positive (ALCL ALK+)"),
        ("9715/3", "Anaplastic large cell lymphoma, ALK-negative (ALCL ALK-)"),
        ("9719/3", "Extranodal NK/T-cell lymphoma, nasal type"),
        ("9727/3", "Precursor cell lymphoblastic lymphoma, NOS"),
        ("9728/3", "Precursor B-cell lymphoblastic lymphoma (B-ALL)"),
        ("9729/3", "Precursor T-cell lymphoblastic lymphoma (T-ALL)"),
        ("9734/3", "Plasmacytoma, extramedullary"),
        ("9891/3", "Acute monocytic leukaemia (FAB M5)"),
        ("9895/3", "AML with myelodysplasia-related changes"),
        ("9896/3", "AML with t(8;21) RUNX1-RUNX1T1 (FAB M2)"),
        ("9910/3", "Acute megakaryoblastic leukaemia (FAB M7)"),
        ("9920/3", "Therapy-related myeloid neoplasm"),
        ("9930/3", "Myeloid sarcoma (Chloroma / Granulocytic sarcoma)"),
        ("9940/3", "Hairy cell leukaemia (HCL)"),
        ("9945/3", "Chronic myelomonocytic leukaemia (CMML)"),
        ("9950/3", "Polycythaemia vera"),
        ("9961/3", "Primary myelofibrosis"),
        ("9962/3", "Essential thrombocythaemia"),
        ("9980/3", "Refractory anaemia (MDS)"),
        ("9983/3", "Refractory anaemia with excess blasts (RAEB)"),
        ("9986/3", "Myelodysplastic syndrome with isolated del(5q)"),
    ],

    
    "master.RHBsAg": [
        ("positive", "Positive"),
        ("negative", "Negative"),
        ("not_done", "Not done"),
    ],
    
    "master.RAntiHCV": [
        ("positive", "Positive"),
        ("negative", "Negative"),
        ("not_done", "Not done"),
    ],
    
    "master.RHIV": [
        ("positive", "Positive"),
        ("negative", "Negative"),
        ("not_done", "Not done"),
    ],
    
    "master.RStatus": [
        ("active", "Active"),
        ("controlled", "controlled"),
        ("resolved", "Resolved"),
    ],

    
    "master.RClinicalStage": [
        ("stage_i", "Stage I"),
        ("stage_i_a", "Stage IA"),
        ("stage_i_b", "Stage IB"),
        ("stage_ii", "Stage II"),
        ("stage_ii_a", "Stage IIA"),
        ("stage_ii_b", "Stage IIB"),
        ("stage_iii", "Stage III"),
        ("stage_iii_a", "Stage IIIA"),
        ("stage_iii_b", "Stage IIIB"),
        ("stage_iii_c", "Stage IIIC"),
        ("stage_iv", "Stage IV"),
        ("stage_iv_a", "Stage IVA"),
        ("stage_iv_b", "Stage IVB"),
    ],
    
    "master.RIMDCRiskScore": [
        ("n/a", "N/A"),
        ("favorable", "Favorable"),
        ("intermediate", "Intermediate"),
        ("poor", "Poor"),
    ],
    
    "master.RTreatmentMain": [
        ("palliative", "Palliative"),
        ("curative", "Curative"),
    ],
    
    "master.RTreatmentSub": [
        ("neoadjuvant", "Neoadjuvant"),
        ("adjuvant", "Adjuvant"),
        ("definitive", "Definitive"),
    ],
    
    "master.RClinicalTrail": [
        ("enrolled", "Enrolled"),
        ("eligible", "Eligible"),
        ("no", "No"),
    ],

    
    "master.RDifferentiationGrade": [
        ("well_differentiated", "Well differentiated (Grade 1)"),
        ("moderately_differentiated", "Moderately differentiated (Grade 2)"),
        ("poorly_differentiated", "Poorly differentiated (Grade 3)"),
        ("undifferentiated", "Undifferentiated (Grade 4)"),
        ("not_graded", "Not graded"),
    ],
    
    "master.RLymphovascularInvasion": [
        ("n_a", "N/A"),
        ("Present", "Present"),
        ("Absent", "Absent"),
        ("Cannot assess", "Cannot assess"),
    ],
    
    "master.RPerineuralInvasion": [
        ("n_a", "N/A"),
        ("Present", "Present"),
        ("Absent", "Absent"),
        ("Cannot assess", "Cannot assess"),
    ],

    "master.RSurgicalMargins": [
        ("n_a", "N/A"),
        ("clear", "Clear (R0)"),
        ("microscopically_positive", "Microscopically positive (R1)"),
        ("macroscopically_positive", "Macroscopically positive (R2)"),
    ],
    
    "master.RMSIStatus": [
        ("msi_h_dmmr", "MSI-H / dMMR"),
        ("mss_pmmr", "MSS / pMMR"),
        ("msi_l", "MSI-L"),
        ("not_tested", "Not tested"),
    ],

    "master.RHER2Status": [
        ("positive", "Positive (IHC 3+)"),
        ("equivocal", "Equivocal (IHC 2+ / FISH+)"),
        ("low", "Low (IHC 1+ or 2+/FISH-)"),
        ("negative", "Negative (IHC 0)"),
        ("not_tested", "Not tested"),
    ],

    "master.REGFRMutation": [
        ("exon_19_del", "Exon 19 del"),
        ("l858r", "L858R (Exon 21)"),
        ("exon_20_ins", "Exon 20 ins"),
        ("t790m", "T790M"),
        ("wild_type", "Wild-type"),
        ("not_tested", "Not tested"),
    ],

    "master.RALKFusion": [
        ("positive", "Positive"),
        ("negative", "Negative"),
        ("not_tested", "Not tested"),
    ],

    "master.RROS1Fusion": [
        ("positive", "Positive"),
        ("negative", "Negative"),
        ("not_tested", "Not tested"),
    ],

    "master.RKRASMutation": [
        ("g12c", "G12C"),
        ("g12d", "G12D"),
        ("g12v", "G12V"),
        ("other_kras", "Other KRAS"),
        ("wild_type", "Wild-type"),
        ("not_tested", "Not tested"),
    ],
    
    "master.RBRAFMutation": [
        ("v600e", "V600E"),
        ("other_braf", "Other BRAF"),
        ("wild_type", "Wild-type"),
        ("not_tested", "Not tested"),
    ],
    
    "master.RPrimaryImagingModality": [
        ("ct_chest_abdomen_pelvis", "CT Chest + Abdomen + Pelvis"),
        ("pet_ct", "PET-CT (FDG)"),
        ("mri", "MRI"),
        ("ultrasound", "Ultrasound"),
        ("bone_scan_ct", "Bone Scan + CT"),
    ],
    
    "master.RSurgeryPerformed": [
        ("yes", "Yes"),
        ("no", "No"),
        ("planned", "Planned"),
    ],

    "master.RSurgicalIntent": [
        ("curative", "Curative - R0"),
        ("debulking", "Debulking"),
        ("palliative", "Palliative (symptom relief)"),
        ("diagnostic_biopsy", "Diagnostic / Biopsy"),
        ("reconstructive", "Reconstructive"),
    ],

    "master.RLymphNodeDissection": [
        ("d1", "D1"),
        ("d2", "D2"),
        ("d3", "D3"),
        ("selective_slnb", "Selective / SLNB"),
        ("none", "None"),
    ],
    
    "master.RRadiationGiven": [
        ("yes", "Yes"),
        ("no", "No"),
        ("planned", "Planned"),
    ],
    
    "master.RRadiationTechnique": [
        ("3d_crt", "3D-CRT"),
        ("imrt", "IMRT"),
        ("vmat_rapidArc", "VMAT / RapidArc"),
        ("sbrt_sabr", "SBRT / SABR"),
        ("srs_gamma_knife", "SRS / Gamma Knife"),
        ("brachytherapy", "Brachytherapy"),
        ("proton_therapy", "Proton therapy"),
        ("conventional_rt", "Conventional RT"),
        ("palliative_rt", "Palliative RT"),
    ],
    
    "master.RLineofTherapy": [
        ("1st_line", "1st Line"),
        ("2nd_line", "2nd Line"),
        ("3rd_line", "3rd Line"),
        ("4th_line", "4th Line"),
        ("5th_line+", "5th Line+"),
        ("neoadjuvant", "Neoadjuvant"),
        ("adjuvant", "Adjuvant"),
        ("maintenance", "Maintenance"),
    ],
    
    "master.RICIAgent": [
        ("pembrolizumab", "Pembrolizumab"),
        ("nivolumab", "Nivolumab"),
        ("atezolizumab", "Atezolizumab"),
        ("durvalumab", "Durvalumab"),
        ("ipilimumab", "Ipilimumab"),
        ("tremelimumab", "Tremelimumab"),
        ("other_ici", "Other ICI"),
    ],
    
    "master.RICIFrequency": [
        ("q2w", "Q2W"),
        ("q3w", "Q3W"),
        ("q4w", "Q4W"),
        ("q6w", "Q6W"),
        ("weekly", "Weekly"),
    ],
    
    "master.RFollowUpFrequency": [
        ("every_3_weeks", "Every 3 weeks (on treatment)"),
        ("monthly", "Monthly"),
        ("every_2_months", "Every 2 months"),
        ("every_3_months", "Every 3 months"),
        ("every_6_months", "Every 6 months"),
        ("annual", "Annual"),
    ],
    
    "master.RInformedConsentObtained": [
        ("yes", "Yes"),
        ("no", "No"),
        ("verbal_only", "Verbal only"),
    ],
    
    "master.RPalliativeCareReferral": [
        ("yes", "Yes"),
        ("no", "No"),
    ],
    
    "master.TreatmentModality": [
        ("surgery", "Surgery"),
        ("radio", "Radio Therapy"),
        ("chemo", "Chemo Therapy"),
        ("hormone", "Hormone Therapy"),
        ("targeted", "Targeted Therapy"),
        ("other", "Other")
    ],

    "master.ChemoLoadProtocol": [
        {'tumour': 'Lung (NSCLC)', 'name': 'Carboplatin + Pemetrexed + Pembrolizumab (KPP)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Carboplatin', 'dose': 'AUC 5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': 'Pemetrexed', 'dose': '500 mg/m²', 'diluent': '100mL NS', 'route': 'IV', 'duration': '10 min'}], 'freq': 'Q3W x 4 cycles, then Pembro + Pemetrexed maintenance', 'prehydr': '500mL NS over 1 hr before Carboplatin', 'posthydr': '500mL NS over 1 hr post', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV pre; Aprepitant 125mg D1, 80mg D2-D3', 'gcsf': 'Consider G-CSF if febrile neutropenia risk >20%', 'notes': 'Dexamethasone 4mg BD D3-D5 to prevent pemetrexed rash/fatigue. Folic acid 400mcg OD + Vit B12 1000mcg IM Q9W.', 'monitoring': 'Check renal function (CrCl >45).', 'additional_nursing': ''},
        {'tumour': 'Lung (NSCLC)', 'name': 'Carboplatin + Paclitaxel + Bevacizumab + Atezolizumab (BEP-A)', 'drugs': [{'drug': 'Atezolizumab', 'dose': '1200mg flat', 'diluent': '250mL NS', 'route': 'IV', 'duration': '60 min (1st), 30 min (sub)'}, {'drug': 'Bevacizumab', 'dose': '15mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90 min (1st), 60 min, 30 min'}, {'drug': 'Carboplatin', 'dose': 'AUC 6', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}], 'freq': 'Q3W x 4-6 cycles, then Atezolizumab + Bevacizumab maintenance', 'prehydr': '1L NS over 1 hr. Premedicate: Dexamethasone 12mg IV, Chlorphenamine 10mg IV, Ranitidine 50mg IV (30 min before Paclitaxel)', 'posthydr': '500mL NS over 1 hr', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV; Aprepitant D1-D3', 'gcsf': 'G-CSF D3-D10 or pegfilgrastim D2', 'notes': 'No Bevacizumab if squamous histology, haemoptysis, or recent surgery.', 'monitoring': 'Monitor BP each cycle (Bevacizumab).', 'additional_nursing': 'Paclitaxel hypersensitivity protocol in place.'},
        {'tumour': 'Lung (NSCLC)', 'name': 'Nivolumab + Ipilimumab (Dual ICI)', 'drugs': [{'drug': 'Nivolumab', 'dose': '3mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Ipilimumab', 'dose': '1mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W x 4 cycles (both), then Nivolumab 480mg Q4W maintenance', 'prehydr': 'None required', 'posthydr': 'Flush 30mL NS post each drug', 'antiemetic': 'Ondansetron 8mg IV prn', 'gcsf': 'Not routine', 'notes': '', 'monitoring': 'Monitor LFTs, TFTs, cortisol each cycle.', 'additional_nursing': 'irAE protocol in place. Do not co-administer; separate infusions.'},
        {'tumour': 'Lung (NSCLC)', 'name': 'Pembrolizumab monotherapy (PDL1 ≥50%)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W or 400mg Q6W; up to 35 cycles (2 years)', 'prehydr': 'None', 'posthydr': 'Flush 30mL NS', 'antiemetic': 'Prn only', 'gcsf': 'Not routine', 'notes': 'Confirm PDL1 TPS ≥50% (22C3 assay). Thyroid function Q3 cycles.', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Lung (NSCLC)', 'name': 'Carboplatin + Gemcitabine (Squamous)', 'drugs': [{'drug': 'Gemcitabine', 'dose': '1250 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Carboplatin', 'dose': 'AUC 5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Gemcitabine D1+D8, Carboplatin D1 Q3W x 4-6 cycles', 'prehydr': '500mL NS pre-Carboplatin', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV', 'gcsf': 'As required', 'notes': 'Reduce Gemcitabine if grade 3/4 haematotoxicity.', 'monitoring': 'Monitor FBC before D8 (hold Gemcitabine if ANC <1.0 or Plt <75).', 'additional_nursing': ''},
        {'tumour': 'Lung (NSCLC)', 'name': 'Docetaxel monotherapy (2nd line)', 'drugs': [{'drug': 'Docetaxel', 'dose': '75 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}], 'freq': 'Q3W or 36mg/m² weekly', 'prehydr': 'Premedicate: Dexamethasone 8mg BD x 3 days (D-1, D0, D1)', 'posthydr': 'None', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV', 'gcsf': 'G-CSF D3-D10 prophylaxis recommended', 'notes': 'Peripheral neuropathy — dose reduce if G2.', 'monitoring': 'Fluid retention cumulative — monitor oedema.', 'additional_nursing': 'Nail changes: patient counselling.'},
        {'tumour': 'Lung (SCLC)', 'name': 'Carboplatin + Etoposide + Atezolizumab (IMpower133)', 'drugs': [{'drug': 'Atezolizumab', 'dose': '1200mg flat', 'diluent': '250mL NS', 'route': 'IV', 'duration': '60 min (1st), 30 min'}, {'drug': 'Carboplatin', 'dose': 'AUC 5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': 'Etoposide', 'dose': '100 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '1 hr'}], 'freq': 'Etoposide D1-D3, Carboplatin D1, Atezolizumab D1 Q3W x 4 cycles; then Atezolizumab maintenance', 'prehydr': '500mL NS pre-Carboplatin', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV; Aprepitant D1-D3', 'gcsf': 'G-CSF D5-D10 prophylaxis', 'notes': '', 'monitoring': 'Monitor BP and infusion reactions with Atezolizumab.', 'additional_nursing': 'irAE protocol active.'},
        {'tumour': 'Lung (SCLC)', 'name': 'Carboplatin + Etoposide (Classic EP)', 'drugs': [{'drug': 'Carboplatin', 'dose': 'AUC 5-6', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': 'Etoposide', 'dose': '100 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '1 hr'}], 'freq': 'Etoposide D1-D3, Carboplatin D1 Q3W x 4-6 cycles', 'prehydr': '500mL NS', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV; Aprepitant D1-D3', 'gcsf': 'G-CSF prophylaxis strongly recommended', 'notes': 'Alopecia universal. Myelosuppression nadir D10-14. SVCO: treat empirically if diagnosis established.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Lung (SCLC)', 'name': 'Topotecan (2nd line)', 'drugs': [{'drug': 'Topotecan', 'dose': '1.5 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'D1-D5 Q3W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron 8mg IV', 'gcsf': 'G-CSF D7-D12', 'notes': 'Severe myelosuppression expected. Reduce dose if CrCl <40. Oral formulation available at 2.3mg/m².', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Breast', 'name': 'AC → Paclitaxel + Trastuzumab (HER2+)', 'drugs': [{'drug': 'Doxorubicin', 'dose': '60 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': '5-10 min'}, {'drug': 'Cyclophosphamide', 'dose': '600 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q2W x 4 cycles AC (dose-dense), then Paclitaxel 80mg/m² weekly + Trastuzumab Q3W x 12 weeks', 'prehydr': '1L NS over 1 hr', 'posthydr': '500mL NS', 'antiemetic': '5HT3 antagonist + NK1 antagonist + Dexamethasone (HEC protocol)', 'gcsf': 'Pegfilgrastim D2 (dose-dense mandatory)', 'notes': '', 'monitoring': 'MUGA/Echo before anthracycline and Q3 cycles with Trastuzumab. Cardiotoxicity monitoring. LVEF must be >50%.', 'additional_nursing': 'Red urine from Doxorubicin: counsel patient.'},
        {'tumour': 'Breast', 'name': 'Pembrolizumab + Nab-Paclitaxel (TNBC, KEYNOTE-522)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Nab-Paclitaxel', 'dose': '260 mg/m²', 'diluent': '20mL NS (reconstituted)', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Pembro + Nab-paclitaxel Q3W x 4 neoadjuvant, then Pembro + AC Q3W x 4, then surgery, then Pembro adjuvant Q3W x 9', 'prehydr': 'None (Nab-paclitaxel requires no steroid premedication)', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV', 'gcsf': 'G-CSF support', 'notes': 'PDL1 CPS ≥10 preferred.', 'monitoring': 'irAE monitoring throughout.', 'additional_nursing': 'No Cremophor — no hypersensitivity premedication needed.'},
        {'tumour': 'Breast', 'name': 'Capecitabine + Lapatinib (HER2+ refractory)', 'drugs': [{'drug': 'Lapatinib', 'dose': '1250mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'OD continuous'}, {'drug': 'Capecitabine', 'dose': '2000 mg/m²/day in 2 divided doses', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D14'}], 'freq': 'Q3W, Capecitabine D1-D14; Lapatinib continuous', 'prehydr': 'N/A (oral)', 'posthydr': 'N/A', 'antiemetic': 'Domperidone/Metoclopramide prn', 'gcsf': 'Not routine', 'notes': 'Hand-foot syndrome: emollients, dose reduce for G2+. Take Capecitabine within 30 min of food.', 'monitoring': 'Lapatinib: QTc monitoring, diarrhoea management.', 'additional_nursing': ''},
        {'tumour': 'Breast', 'name': 'FEC100 (Adjuvant)', 'drugs': [{'drug': '5-Fluorouracil', 'dose': '500 mg/m²', 'diluent': '100mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': 'Epirubicin', 'dose': '100 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': '5-10 min'}, {'drug': 'Cyclophosphamide', 'dose': '500 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q3W x 3 cycles, then Docetaxel x 3', 'prehydr': '1L NS', 'posthydr': '500mL NS', 'antiemetic': '5HT3 + NK1 + Dexamethasone (HEC)', 'gcsf': 'G-CSF D3-D10 or pegfilgrastim D2', 'notes': 'Cumulative Epirubicin limit 900mg/m². Amenorrhoea common. Fertility discussion pre-treatment.', 'monitoring': 'LVEF monitoring.', 'additional_nursing': ''},
        {'tumour': 'Breast', 'name': 'Eribulin (metastatic, 2nd line+)', 'drugs': [{'drug': 'Eribulin', 'dose': '1.4 mg/m²', 'diluent': '5mL NS', 'route': 'IV', 'duration': '2-5 min bolus'}], 'freq': 'D1+D8 Q3W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron prn', 'gcsf': 'G-CSF if nadir severe', 'notes': 'Neutropenia nadir D10-14. Hold D8 if ANC <1.0.', 'monitoring': 'QTc prolongation: baseline ECG.', 'additional_nursing': ''},
        {'tumour': 'Colorectal', 'name': 'FOLFOX + Bevacizumab', 'drugs': [{'drug': 'Bevacizumab', 'dose': '5mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90 min (1st), 60 min, 30 min'}, {'drug': 'Oxaliplatin', 'dose': '85 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Leucovorin', 'dose': '400 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr (concurrent)'}, {'drug': '5-FU bolus', 'dose': '400 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': '5-FU infusion', 'dose': '2400 mg/m²', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '46 hr pump'}], 'freq': 'Q2W', 'prehydr': 'Warm patient extremities during Oxaliplatin (cold sensitivity)', 'posthydr': 'Flush after 5-FU bolus', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV', 'gcsf': 'Not routine for FOLFOX', 'notes': 'Oxaliplatin cumulative neuropathy: dose reduce at G2. 5-FU toxicity if DPD deficient (test pre-treatment).', 'monitoring': '', 'additional_nursing': 'Cold precautions 3-5 days post infusion. 5-FU pump: patient education for extravasation, pump malfunction.'},
        {'tumour': 'Colorectal', 'name': 'FOLFIRI + Bevacizumab', 'drugs': [{'drug': 'Bevacizumab', 'dose': '5mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90 min (1st), 60 min, 30 min'}, {'drug': 'Irinotecan', 'dose': '180 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '90 min'}, {'drug': 'Leucovorin', 'dose': '400 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': '5-FU bolus', 'dose': '400 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': '5-FU infusion', 'dose': '2400 mg/m²', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '46 hr pump'}], 'freq': 'Q2W', 'prehydr': 'None special', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone + Atropine 0.25mg SC before Irinotecan (cholinergic syndrome)', 'gcsf': 'Consider if neutropenia', 'notes': 'Irinotecan: delayed diarrhoea D3-D10 — Loperamide 4mg stat then 2mg Q2H until diarrhoea-free 12 hr. UGT1A1*28 testing (dose reduce if homozygous).', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Colorectal', 'name': 'FOLFOX + Cetuximab (RAS/BRAF WT)', 'drugs': [{'drug': 'Cetuximab', 'dose': '400mg/m² loading, then 250mg/m² weekly', 'diluent': '250mL NS', 'route': 'IV', 'duration': '120 min loading, 60 min sub'}, {'drug': 'Oxaliplatin', 'dose': '85 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Leucovorin', 'dose': '400 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': '5-FU bolus', 'dose': '400 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': '5-FU infusion', 'dose': '2400 mg/m²', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '46 hr pump'}], 'freq': 'Q2W (Cetuximab weekly or Q2W)', 'prehydr': 'Antihistamine + steroid 30-60 min before Cetuximab (infusion reaction)', 'posthydr': 'Flush', 'antiemetic': 'Standard', 'gcsf': 'As needed', 'notes': 'Hypomagnesaemia: supplement Mg. Only for RAS/RAF wild-type left-sided tumours.', 'monitoring': '', 'additional_nursing': 'Acneiform rash predicts response — skin care protocol.'},
        {'tumour': 'Colorectal', 'name': 'Capecitabine + Oxaliplatin (XELOX/CAPOX)', 'drugs': [{'drug': 'Oxaliplatin', 'dose': '130 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Capecitabine', 'dose': '1000 mg/m² BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D14'}], 'freq': 'Q3W', 'prehydr': 'Warm extremities during Oxaliplatin', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone D1; Domperidone prn oral days', 'gcsf': 'Not routine', 'notes': 'More convenient than FOLFOX. Similar efficacy. Cold precautions post Oxaliplatin.', 'monitoring': '', 'additional_nursing': 'Hand-foot syndrome, neuropathy as per protocol.'},
        {'tumour': 'Colorectal', 'name': 'Nivolumab + Ipilimumab (MSI-H/dMMR)', 'drugs': [{'drug': 'Nivolumab', 'dose': '3mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Ipilimumab', 'dose': '1mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W x 4 cycles, then Nivolumab 480mg Q4W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Only for MSI-H / dMMR confirmed. First-line approved in MSI-H mCRC.', 'monitoring': 'irAE monitoring mandatory.', 'additional_nursing': ''},
        {'tumour': 'Gastric / GEJ', 'name': 'FLOT (Perioperative)', 'drugs': [{'drug': 'Docetaxel', 'dose': '50 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}, {'drug': 'Oxaliplatin', 'dose': '85 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Leucovorin', 'dose': '200 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': '5-FU', 'dose': '2600 mg/m²', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '24 hr pump'}], 'freq': 'Q2W x 4 pre-op + 4 post-op', 'prehydr': 'Dexamethasone 8mg BD D-1,D0,D1 (for Docetaxel)', 'posthydr': '500mL NS', 'antiemetic': '5HT3 + NK1 + Dexamethasone', 'gcsf': 'G-CSF D3-D8 or pegfilgrastim D2', 'notes': 'Performance status must allow surgery. Dose delays common — manage neutropenia. Superior to ECF/ECX in resectable gastric/GEJ.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Gastric / GEJ', 'name': 'Nivolumab + FOLFOX (CheckMate-649, 1st line)', 'drugs': [{'drug': 'Nivolumab', 'dose': '360mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Oxaliplatin', 'dose': '85 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Leucovorin', 'dose': '400 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': '5-FU bolus', 'dose': '400 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': '5-FU infusion', 'dose': '2400 mg/m²', 'diluent': '500mL NS', 'route': 'IV infusion', 'duration': '46 hr pump'}], 'freq': 'Q2W', 'prehydr': 'None special', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'As needed', 'notes': 'CPS ≥5 preferred. Nivolumab every 2 weeks with FOLFOX. Consider switch to maintenance after 6 cycles chemo.', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Gastric / GEJ', 'name': 'Trastuzumab + XELOX (HER2+ ToGA)', 'drugs': [{'drug': 'Trastuzumab', 'dose': '8mg/kg loading, 6mg/kg sub', 'diluent': '250mL NS', 'route': 'IV', 'duration': '90 min (1st), 30-60 min'}, {'drug': 'Oxaliplatin', 'dose': '130 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Capecitabine', 'dose': '1000 mg/m² BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D14'}], 'freq': 'Q3W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'Not routine', 'notes': 'HER2 IHC3+ or IHC2+/FISH+. HFS management for Capecitabine.', 'monitoring': 'ECHO before and every 3 cycles.', 'additional_nursing': ''},
        {'tumour': 'Gastric / GEJ', 'name': 'Ramucirumab + Paclitaxel (2nd line)', 'drugs': [{'drug': 'Ramucirumab', 'dose': '8mg/kg', 'diluent': '250mL NS', 'route': 'IV', 'duration': '60 min'}, {'drug': 'Paclitaxel', 'dose': '80 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '60 min'}], 'freq': 'Ramucirumab D1+D15, Paclitaxel D1+D8+D15 Q4W', 'prehydr': 'Premedicate: Dexamethasone 10mg IV + Chlorphenamine 10mg IV + Ranitidine 50mg IV (Paclitaxel HSR)', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'As needed', 'notes': 'Peripheral neuropathy accumulates with Paclitaxel. Hold if Grade 2+ neuropathy until recovery.', 'monitoring': 'BP monitoring (Ramucirumab).', 'additional_nursing': ''},
        {'tumour': 'Hepatocellular (HCC)', 'name': 'Atezolizumab + Bevacizumab (IMbrave150, 1st line)', 'drugs': [{'drug': 'Atezolizumab', 'dose': '1200mg flat', 'diluent': '250mL NS', 'route': 'IV', 'duration': '60 min (1st), 30 min'}, {'drug': 'Bevacizumab', 'dose': '15mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90 min (1st), 60 min, 30 min'}], 'freq': 'Q3W; continue until progression', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Upper GI endoscopy within 6 months (variceal bleeding risk with Bevacizumab). Child-Pugh A only.', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Hepatocellular (HCC)', 'name': 'Nivolumab + Ipilimumab (2nd line)', 'drugs': [{'drug': 'Nivolumab', 'dose': '1mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Ipilimumab', 'dose': '3mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W x 4 cycles, then Nivolumab 240mg Q2W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'High irAE rate with this dosing. Liver toxicity particularly common in HCC (underlying cirrhosis). Child-Pugh B7 — use with caution.', 'monitoring': 'Close LFT monitoring.', 'additional_nursing': ''},
        {'tumour': 'Hepatocellular (HCC)', 'name': 'Sorafenib (Targeted therapy — oral)', 'drugs': [{'drug': 'Sorafenib', 'dose': '400mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Continuous daily; take on empty stomach', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Domperidone prn', 'gcsf': 'Not routine', 'notes': 'HFS: urea cream prophylaxis. Diarrhoea, hypertension, fatigue. Dose reduce to 400mg OD if G2 HFS. Avoid strong CYP3A4 inducers.', 'monitoring': 'LFT monitoring.', 'additional_nursing': ''},
        {'tumour': 'Pancreatic', 'name': 'FOLFIRINOX', 'drugs': [{'drug': 'Oxaliplatin', 'dose': '85 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Irinotecan', 'dose': '180 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '90 min'}, {'drug': 'Leucovorin', 'dose': '400 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': '5-FU bolus', 'dose': '400 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': '5-FU infusion', 'dose': '2400 mg/m²', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '46 hr pump'}], 'freq': 'Q2W', 'prehydr': 'Atropine 0.25mg SC pre-Irinotecan', 'posthydr': 'Flush', 'antiemetic': '5HT3 + NK1 + Dexamethasone (HEC — 3 drugs Irinotecan+Oxaliplatin)', 'gcsf': 'G-CSF D3-D8 prophylaxis (high febrile neutropenia risk)', 'notes': 'ECOG 0-1 only. Neuropathy accumulates. Modified FOLFIRINOX (no 5-FU bolus, Irinotecan 150mg/m²) for ECOG 0-1 borderline. Biliary stent before starting.', 'monitoring': '', 'additional_nursing': 'Delayed diarrhoea Irinotecan — Loperamide protocol.'},
        {'tumour': 'Pancreatic', 'name': 'Gemcitabine + Nab-Paclitaxel (1st line)', 'drugs': [{'drug': 'Nab-Paclitaxel', 'dose': '125 mg/m²', 'diluent': '20mL NS (reconstituted)', 'route': 'IV', 'duration': '30-40 min'}, {'drug': 'Gemcitabine', 'dose': '1000 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'D1+D8+D15 Q4W (3 weeks on, 1 week off)', 'prehydr': 'None (no Cremophor — no steroid premedication)', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV', 'gcsf': 'G-CSF D5-D10 if myelosuppressive', 'notes': 'No steroid premedication needed for Nab-paclitaxel. Hold D8/D15 if ANC <1.5 or Plt <100. Neuropathy — dose reduce Nab-paclitaxel for G2+.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Pancreatic', 'name': 'Gemcitabine monotherapy (palliative/frail)', 'drugs': [{'drug': 'Gemcitabine', 'dose': '1000 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min (infusion rate 10mg/m²/min)'}], 'freq': 'D1+D8+D15 Q4W', 'prehydr': 'None', 'posthydr': 'None', 'antiemetic': 'Ondansetron prn', 'gcsf': 'As needed', 'notes': 'Well-tolerated in elderly/frail. Flu-like symptoms common. LFTs may derange.', 'monitoring': 'Monitor FBC before each dose.', 'additional_nursing': ''},
        {'tumour': 'Bladder / Urothelial', 'name': 'Pembrolizumab + Enfortumab Vedotin (EV-302)', 'drugs': [{'drug': 'Enfortumab Vedotin', 'dose': '1.25 mg/kg', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'D1+D8 EV, Pembro D1 Q3W', 'prehydr': 'Premedicate: Diphenhydramine 25mg IV + Dexamethasone 8mg IV (EV peripheral neuropathy/skin reactions)', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron prn', 'gcsf': 'Not routine', 'notes': 'Neuropathy. Hyperglycaemia. Do not use if uncontrolled DM. EV holds if G2+ neuropathy.', 'monitoring': 'Skin toxicity (rash, SJS risk) — monitor closely.', 'additional_nursing': ''},
        {'tumour': 'Bladder / Urothelial', 'name': 'Gemcitabine + Cisplatin (GC, 1st line cisplatin-eligible)', 'drugs': [{'drug': 'Gemcitabine', 'dose': '1000 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Cisplatin', 'dose': '70 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '2-4 hr'}], 'freq': 'Gemcitabine D1+D8, Cisplatin D1 Q3W x 4-6 cycles', 'prehydr': '2L NS + KCl 20mEq + MgSO4 1g over 2 hr pre-Cisplatin; 1L NS + KCl 20mEq post', 'posthydr': '1L NS over 2-4 hr. Mannitol 20% 100mL with Cisplatin', 'antiemetic': '5HT3 + NK1 + Dexamethasone (Cisplatin HEC)', 'gcsf': 'G-CSF D3-D10 if febrile neutropenia risk', 'notes': 'CrCl must be ≥60 for Cisplatin. Mg supplementation. ENT review if hearing loss.', 'monitoring': 'Audiometry baseline. Nephrotoxicity monitoring.', 'additional_nursing': ''},
        {'tumour': 'Bladder / Urothelial', 'name': 'Pembrolizumab monotherapy (cisplatin-ineligible, PDL1+)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W up to 35 cycles', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'CPS ≥10 required.', 'monitoring': 'irAE monitoring. Thyroid, adrenal, glucose monitoring Q3 cycles.', 'additional_nursing': ''},
        {'tumour': 'Renal Cell (RCC)', 'name': 'Pembrolizumab + Axitinib (KEYNOTE-426)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Axitinib', 'dose': '5mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous (hold 2 days pre/post Pembro)'}], 'freq': 'Pembro Q3W; Axitinib continuous OD', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Axitinib: hypertension (>90% incidence), fatigue, hand-foot. irAE + VEGFR toxicity overlap. Axitinib dose titrate up to 7mg/10mg if tolerated.', 'monitoring': 'BP monitoring. Hepatotoxicity monitoring.', 'additional_nursing': ''},
        {'tumour': 'Renal Cell (RCC)', 'name': 'Nivolumab + Cabozantinib (CheckMate-9ER)', 'drugs': [{'drug': 'Nivolumab', 'dose': '240mg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Cabozantinib', 'dose': '40mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Nivolumab Q2W; Cabozantinib continuous', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Cabozantinib: hypertension, HFS, diarrhoea. Do not take with food (2 hr before / 1 hr after meals). irAE + cabozantinib toxicity overlap.', 'monitoring': 'Thyroid monitoring.', 'additional_nursing': ''},
        {'tumour': 'Renal Cell (RCC)', 'name': 'Nivolumab + Ipilimumab (Intermediate/Poor risk)', 'drugs': [{'drug': 'Nivolumab', 'dose': '3mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Ipilimumab', 'dose': '1mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W x 4 doses (induction), then Nivolumab 480mg Q4W maintenance', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'IMDC intermediate/poor risk. High irAE rate: colitis, hepatitis, endocrinopathy.', 'monitoring': 'Close monitoring first 12 weeks.', 'additional_nursing': 'Steroid protocol for irAE management.'},
        {'tumour': 'Renal Cell (RCC)', 'name': 'Sunitinib (targeted, clear cell)', 'drugs': [{'drug': 'Sunitinib', 'dose': '50mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D28 (4 weeks on, 2 weeks off)'}], 'freq': '4/2 schedule Q6W', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Domperidone prn', 'gcsf': 'Not routine', 'notes': 'Hypertension — anti-hypertensives. HFS. 37.5mg continuous schedule alternative.', 'monitoring': 'Hypothyroidism common (check TFT Q3 cycles).', 'additional_nursing': 'Yellow skin discolouration (counsel patient).'},
        {'tumour': 'Ovarian', 'name': 'Carboplatin + Paclitaxel (1st line)', 'drugs': [{'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}, {'drug': 'Carboplatin', 'dose': 'AUC 5-6', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q3W x 6-8 cycles', 'prehydr': 'Premedicate: Dexamethasone 12mg IV + Chlorphenamine 10mg IV + Ranitidine 50mg IV (Paclitaxel HSR — 30 min before)', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone (Carboplatin MEC)', 'gcsf': 'G-CSF D3-D10 or pegfilgrastim D2', 'notes': 'Cumulative neuropathy — dose reduce/switch to Carboplatin-Caelyx at G2+.', 'monitoring': 'CA-125 monitoring.', 'additional_nursing': 'First infusion Paclitaxel: stay bedside 30 min, have epinephrine ready.'},
        {'tumour': 'Ovarian', 'name': 'Carboplatin + Paclitaxel + Bevacizumab (GOG-0218)', 'drugs': [{'drug': 'Bevacizumab', 'dose': '15mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90→60→30 min'}, {'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}, {'drug': 'Carboplatin', 'dose': 'AUC 6', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q3W; Bevacizumab starts Cycle 2, continues maintenance x 16 cycles', 'prehydr': 'Paclitaxel premedication as above', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF support', 'notes': 'Bowel perforation risk (hold if bowel obstruction symptoms). Wound healing: hold 4 weeks pre/post surgery.', 'monitoring': 'BP monitoring.', 'additional_nursing': ''},
        {'tumour': 'Ovarian', 'name': 'Niraparib maintenance (BRCA/HRD)', 'drugs': [{'drug': 'Niraparib', 'dose': '200mg or 300mg OD (weight-based)', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous maintenance'}], 'freq': 'Daily; 200mg if WT <77kg or Plt <150; 300mg otherwise', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Monitor FBC weekly x 4 weeks', 'notes': 'PARP inhibitor maintenance after platinum response. FBC weekly first month — thrombocytopenia, anaemia common. MDS/AML risk (rare). Fatigue, nausea.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Cervical', 'name': 'Pembrolizumab + Carboplatin + Paclitaxel ± Bevacizumab (KEYNOTE-826)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}, {'drug': 'Carboplatin', 'dose': 'AUC 5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': 'Bevacizumab (if applicable)', 'dose': '15mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90→30 min'}], 'freq': 'Q3W x 6 cycles (chemo), then Pembro Q3W maintenance', 'prehydr': 'Paclitaxel premedication', 'posthydr': '500mL NS', 'antiemetic': 'Standard MEC/HEC', 'gcsf': 'G-CSF support', 'notes': 'CPS ≥1 (PDL1). Bevacizumab: avoid if fistula risk (post-radiation), haemoptysis, uncontrolled hypertension.', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Cervical', 'name': 'Cisplatin concurrent with radical radiotherapy', 'drugs': [{'drug': 'Cisplatin', 'dose': '40 mg/m² (max 70mg)', 'diluent': '500mL NS', 'route': 'IV', 'duration': '1-2 hr'}], 'freq': 'Weekly x 5-6 cycles during external beam radiotherapy', 'prehydr': '1L NS + KCl 20mEq + MgSO4 1g over 2 hr pre; 1L NS post', 'posthydr': '1L NS over 2-4 hr', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV', 'gcsf': 'Not routine', 'notes': 'Radiosensitiser. CrCl ≥60 required. Weekly FBC. Acute diarrhoea/cystitis from radiation — manage supportively. Coordination with radiation oncology.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Head & Neck (HNSCC)', 'name': 'Pembrolizumab + Carboplatin + 5-FU (KEYNOTE-048)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Carboplatin', 'dose': 'AUC 5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': '5-FU', 'dose': '1000 mg/m²/day', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '96 hr (D1-D4) pump'}], 'freq': 'Q3W x 6 cycles (chemo), then Pembro maintenance Q3W', 'prehydr': '500mL NS pre-Carboplatin', 'posthydr': 'Flush after 5-FU', 'antiemetic': 'Ondansetron + Dexamethasone (MEC); monitor 5-FU mucositis', 'gcsf': 'G-CSF as needed', 'notes': 'CPS ≥1 or CPS ≥20 (stratify benefit).', 'monitoring': '', 'additional_nursing': 'Oral hygiene essential. Mucositis management protocol. 5-FU pump: patient/carer education.'},
        {'tumour': 'Head & Neck (HNSCC)', 'name': 'Cetuximab + Radiotherapy (Bonner, locally advanced)', 'drugs': [{'drug': 'Cetuximab', 'dose': '400mg/m² loading week 1, then 250mg/m² weekly x 7', 'diluent': '250mL NS', 'route': 'IV', 'duration': '120 min loading, 60 min sub'}], 'freq': 'Weekly during radiotherapy (7 weeks total)', 'prehydr': 'Antihistamine + steroid 30-60 min before (infusion reaction risk)', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Acneiform rash correlates with response. Hypomagnesaemia. Coordinate with radiation oncology.', 'monitoring': '', 'additional_nursing': 'Infusion reaction (grade 3-4): ~3%.'},
        {'tumour': 'Head & Neck (HNSCC)', 'name': 'Nivolumab monotherapy (2nd line)', 'drugs': [{'drug': 'Nivolumab', 'dose': '240mg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q2W or 480mg Q4W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Thyroid Q3 cycles.', 'monitoring': 'CheckMate-141. irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Oesophageal', 'name': 'Nivolumab + Ipilimumab (CheckMate-648, 1st line)', 'drugs': [{'drug': 'Nivolumab', 'dose': '3mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Ipilimumab', 'dose': '1mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W x 4 cycles, then Nivolumab 480mg Q4W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'PDL1 CPS ≥10 or tumour PDL1 ≥1% (assay varies). High irAE burden.', 'monitoring': '', 'additional_nursing': 'irAE protocol active.'},
        {'tumour': 'Oesophageal', 'name': 'Pembrolizumab + Cisplatin + 5-FU (KEYNOTE-590)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Cisplatin', 'dose': '80 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '2-4 hr'}, {'drug': '5-FU', 'dose': '800 mg/m²/day', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '120 hr (D1-D5) pump'}], 'freq': 'Q3W x up to 6 cycles chemo, then Pembro maintenance', 'prehydr': 'Full Cisplatin hydration: 1L NS + KCl + MgSO4 x2 (pre and post)', 'posthydr': '1L NS post Cisplatin', 'antiemetic': '5HT3 + NK1 + Dexamethasone (Cisplatin HEC)', 'gcsf': 'G-CSF support', 'notes': 'CPS ≥10.', 'monitoring': 'Cisplatin nephrotoxicity monitoring. irAE monitoring.', 'additional_nursing': 'Mucositis from 5-FU pump — oral care.'},
        {'tumour': 'Lymphoma (DLBCL / NHL)', 'name': 'R-CHOP', 'drugs': [{'drug': 'Rituximab', 'dose': '375 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': 'Start 50mg/hr → titrate to 400mg/hr (1st); 100mg/hr → 400mg/hr (sub)'}, {'drug': 'Cyclophosphamide', 'dose': '750 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': 'Doxorubicin', 'dose': '50 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': '5-10 min'}, {'drug': 'Vincristine', 'dose': '1.4 mg/m² (max 2mg)', 'diluent': '50mL NS', 'route': 'IV', 'duration': '15 min (via fast-running drip — vesicant)'}, {'drug': 'Prednisolone', 'dose': '100mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D5'}], 'freq': 'Q3W x 6-8 cycles', 'prehydr': 'Premedicate before Rituximab: Paracetamol 1g PO + Chlorphenamine 10mg IV + (Dexamethasone 8mg IV if 1st cycle)', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone (MEC-HEC)', 'gcsf': 'G-CSF D4-D10 prophylaxis', 'notes': 'HBsAg screening before Rituximab (reactivation risk — start entecavir prophylaxis if positive). Tumour lysis risk — hydration, allopurinol.', 'monitoring': 'LVEF baseline and Q3 cycles (Doxorubicin).', 'additional_nursing': 'Vincristine vesicant: extravasation protocol.'},
        {'tumour': 'Lymphoma (DLBCL / NHL)', 'name': 'R-EPOCH (aggressive DLBCL)', 'drugs': [{'drug': 'Rituximab', 'dose': '375 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': 'Standard Rituximab infusion'}, {'drug': 'Etoposide', 'dose': '50 mg/m²/day', 'diluent': '1000mL NS (pump)', 'route': 'IV infusion', 'duration': '96 hr D1-D4 pump'}, {'drug': 'Prednisolone', 'dose': '60 mg/m² BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D5'}, {'drug': 'Vincristine', 'dose': '0.4 mg/m²/day', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '96 hr D1-D4 pump (no max cap)'}, {'drug': 'Cyclophosphamide', 'dose': 'Dose-adjusted', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr D5'}, {'drug': 'Doxorubicin', 'dose': '10 mg/m²/day', 'diludle': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '96 hr D1-D4 pump'}], 'freq': 'Q3W; dose adjust based on nadir ANC', 'prehydr': 'Rituximab premedication + full hydration', 'posthydr': 'None', 'antiemetic': '5HT3 + NK1 (Cyclophosphamide HEC)', 'gcsf': 'G-CSF D6 mandatory (dose-adjusted protocol)', 'notes': 'DA-EPOCH: dose escalate/de-escalate cyclophosphamide based on nadir. Pump management.', 'monitoring': '', 'additional_nursing': 'Specialised protocol — oncology pharmacy involvement essential.'},
        {'tumour': 'Hodgkin Lymphoma', 'name': 'ABVD', 'drugs': [{'drug': 'Doxorubicin', 'dose': '25 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': 'Bleomycin', 'dose': '10 units/m²', 'diluent': '100mL NS', 'route': 'IV', 'duration': '10 min'}, {'drug': 'Vinblastine', 'dose': '6 mg/m²', 'dilulet': '50mL NS', 'route': 'IV', 'duration': 'Push (vesicant)'}, {'drug': 'Dacarbazine', 'dose': '375 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '15-30 min (light-protect)'}], 'freq': 'D1+D15 Q4W (each treatment = 1 cycle = D1+D15)', 'prehydr': 'None', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone (Dacarbazine MEC)', 'gcsf': 'Not routine (bleomycin lung toxicity if G-CSF — avoid)', 'notes': 'DO NOT USE G-CSF (pulmonary toxicity with Bleomycin).', 'monitoring': 'Bleomycin lung: serial SpO2 and PFTs — stop if clinically significant decline. LVEF baseline.', 'additional_nursing': 'Vinblastine vesicant.'},
        {'tumour': 'Hodgkin Lymphoma', 'name': 'BEACOPPesc (Advanced stage)', 'drugs': [{'drug': 'Bleomycin', 'dose': '10 units/m²', 'diluent': '100mL NS', 'route': 'IV', 'duration': '10 min'}, {'drug': 'Etoposide', 'dose': '200 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '1 hr D1-D3'}, {'drug': 'Doxorubicin', 'dose': '35 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push D1'}, {'drug': 'Cyclophosphamide', 'dose': '1250 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '1-2 hr D1'}, {'drug': 'Vincristine', 'dose': '1.4 mg/m² (max 2mg)', 'diluent': '50mL NS', 'route': 'IV', 'duration': '15 min D8'}, {'drug': 'Procarbazine', 'dose': '100 mg/m²', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D7'}, {'drug': 'Prednisolone', 'dose': '40mg/m²', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D14'}], 'freq': 'Q3W x 6-8 cycles', 'prehydr': '1L NS + hydration (high dose Cyclophosphamide)', 'posthydr': '1L NS', 'antiemetic': '5HT3 + NK1 + Dexamethasone (HEC)', 'gcsf': 'G-CSF D9 onwards mandatory', 'notes': 'Do NOT use G-CSF D1-D8 (bleomycin). Procarbazine: food interactions (tyramine), alcohol interaction, MAOI-like.', 'monitoring': 'LVEF monitoring.', 'additional_nursing': 'Secondary malignancy risk with escalated protocol.'},
        {'tumour': 'Multiple Myeloma', 'name': 'VRd (Bortezomib + Lenalidomide + Dexamethasone)', 'drugs': [{'drug': 'Bortezomib', 'dose': '1.3 mg/m²', 'diluent': '2mL NS (SC)', 'route': 'SC', 'duration': 'SC injection D1,D8,D15,D22'}, {'drug': 'Lenalidomide', 'dose': '25mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D21'}, {'drug': 'Dexamethasone', 'dose': '20mg', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1,D2,D8,D9,D15,D16,D22,D23'}], 'freq': 'Q4W (28-day cycles)', 'prehydr': 'N/A (SC)', 'posthydr': 'N/A', 'antiemetic': 'Prn (low emetogenic risk)', 'gcsf': 'DVT prophylaxis — aspirin or LMWH (lenalidomide)', 'notes': 'SC Bortezomib preferred (less neuropathy). Lenalidomide: creatinine adjustment. VTE prophylaxis mandatory. Herpes zoster prophylaxis (acyclovir).', 'monitoring': 'Peripheral neuropathy monitoring — reduce or switch to weekly if G2+.', 'additional_nursing': ''},
        {'tumour': 'Multiple Myeloma', 'name': 'DRd (Daratumumab + Lenalidomide + Dexamethasone)', 'drugs': [{'drug': 'Daratumumab', 'dose': '16mg/kg', 'diluent': '500-1000mL NS (dose-dependent volume)', 'route': 'IV', 'duration': 'Cycle 1: over 7+ hr; subsequent: 3-4 hr (split-dose D1+D2 C1)'}, {'drug': 'Lenalidomide', 'dose': '25mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D21'}, {'drug': 'Dexamethasone', 'dose': '40mg (20mg pre-Dara infusion)', 'diluent': 'IV then oral', 'route': 'IV+PO', 'duration': 'Weekly'}], 'freq': 'Dara weekly cycles 1-2, Q2W cycles 3-6, Q4W thereafter', 'prehydr': 'Premedicate before Dara: Methylprednisolone 100mg IV + Paracetamol 1g + Cetirizine 10mg (1 hr before)', 'posthydr': 'Post-Dara: Methylprednisolone 20mg x 2 days (bronchospasm prevention)', 'antiemetic': 'Prn', 'gcsf': 'VTE prophylaxis mandatory', 'notes': 'SC Dara available (1800mg flat dose). Lenalidomide VTE prophylaxis. CD38 interference with blood bank tests — notify blood bank.', 'monitoring': '', 'additional_nursing': 'Infusion reactions in ~40% Cycle 1 — have resuscitation ready.'},
        {'tumour': 'Melanoma', 'name': 'Nivolumab + Ipilimumab (1st line, advanced)', 'drugs': [{'drug': 'Nivolumab', 'dose': '1mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Ipilimumab', 'dose': '3mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W x 4 doses (induction), then Nivolumab 480mg Q4W maintenance', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Highest irAE rate of any ICI regimen (59% G3-4). High cure rate in responding patients. LFTs, TFTs, cortisol each cycle.', 'monitoring': 'CheckMate-067.', 'additional_nursing': 'Colitis most common — early steroid protocol.'},
        {'tumour': 'Melanoma', 'name': 'Pembrolizumab monotherapy (1st line)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W or 400mg Q6W; up to 2 years', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'KEYNOTE-006. Equivalent to Nivo+Ipi in some patients with lower toxicity. Vitiligo: associated with better response.', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Melanoma', 'name': 'Dabrafenib + Trametinib (BRAF V600E/K+)', 'drugs': [{'drug': 'Dabrafenib', 'dose': '150mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous (fasting: 1 hr before or 2 hr after food)'}, {'drug': 'Trametinib', 'dose': '2mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous (fasting: 1 hr before or 2 hr after food)'}], 'freq': 'Continuous; take on empty stomach', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'BRAF V600E/K testing mandatory. Pyrexia common (Dabrafenib) — Paracetamol, steroids, treatment breaks. Ophthalmology review.', 'monitoring': 'Cutaneous SCC monitoring monthly. QTc monitoring.', 'additional_nursing': ''},
        {'tumour': 'Sarcoma', 'name': 'Doxorubicin + Ifosfamide (AI)', 'drugs': [{'drug': 'Doxorubicin', 'dose': '75 mg/m² (or 25mg/m² D1-D3)', 'diluent': '50mL NS', 'route': 'IV bolus / infusion', 'duration': 'Push or 4hr infusion'}, {'drug': 'Ifosfamide', 'dose': '2500 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr D1-D3'}, {'drug': 'Mesna', 'dose': '60% Ifosfamide dose (in 3 divided doses)', 'diluent': '250mL NS', 'route': 'IV', 'duration': '15 min at 0hr, 4hr, 8hr post Ifosfamide'}], 'freq': 'Q3W x 6 cycles', 'prehydr': '2L NS over 4 hr pre-Ifosfamide; 1L NS post', 'posthydr': 'Continuous hydration during Ifosfamide', 'antiemetic': '5HT3 + NK1 + Dexamethasone (HEC)', 'gcsf': 'G-CSF D5-D10 mandatory', 'notes': 'Mesna mandatory for haemorrhagic cystitis prevention. Encephalopathy risk with Ifosfamide (methylene blue for treatment).', 'monitoring': 'Haematuria monitoring. LVEF monitoring (Doxorubicin).', 'additional_nursing': ''},
        {'tumour': 'Sarcoma', 'name': 'Gemcitabine + Docetaxel (GD, 2nd line)', 'drugs': [{'drug': 'Gemcitabine', 'dose': '900 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '90 min (fixed-dose rate 10mg/m²/min)'}, {'drug': 'Docetaxel', 'dose': '100 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr D8'}], 'freq': 'D1+D8 Q3W', 'prehydr': 'Dexamethasone 8mg BD D7-D9 (Docetaxel premedication)', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF D9-D14', 'notes': 'Effective in leiomyosarcoma. Fixed-dose rate Gemcitabine important for synergy. Hold D8 if ANC <1.5. Fluid retention (Docetaxel): dexamethasone pre-treatment essential.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Glioblastoma', 'name': 'Temozolomide + Radiotherapy (Stupp Protocol)', 'drugs': [{'drug': 'Temozolomide', 'dose': '75 mg/m² OD', 'diluent': 'Oral (concurrent)', 'route': 'PO', 'duration': 'Daily during 6 weeks RT, then 150mg/m² D1-D5 adjuvant (cycle 1), escalate to 200mg/m²'}], 'freq': 'Concurrent: daily x 42 days with RT; Adjuvant: 150-200mg/m² D1-D5 Q4W x 6 cycles', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Ondansetron 8mg BD during concurrent phase', 'gcsf': 'PCP prophylaxis: Cotrimoxazole 480mg OD during concurrent phase (lymphopenia risk)', 'notes': 'MGMT methylation predicts benefit. Concurrent with 60Gy radiotherapy. LFTs monthly. Anti-emetics during concurrent phase (take Temozolomide 1 hr before RT).', 'monitoring': 'Myelosuppression monitoring.', 'additional_nursing': ''},
        {'tumour': 'Prostate', 'name': 'Docetaxel + Prednisolone (mCRPC)', 'drugs': [{'drug': 'Docetaxel', 'dose': '75 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}, {'drug': 'Prednisolone', 'dose': '10mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Q3W x up to 10 cycles', 'prehydr': 'Dexamethasone 8mg IV 1 hr before, 12 hr before, 12 hr after (or 8mg BD D-1,D0,D1)', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF D3-D10 prophylaxis', 'notes': 'TAX327 regimen. Neuropathy, alopecia, nail toxicity. Fluid retention: dexamethasone premedication essential.', 'monitoring': 'PSA monitoring.', 'additional_nursing': ''},
        {'tumour': 'Prostate', 'name': 'Cabazitaxel + Prednisolone (2nd line)', 'drugs': [{'drug': 'Cabazitaxel', 'dose': '25 mg/m² (or 20mg/m² for tolerability)', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}, {'drug': 'Prednisolone', 'dose': '10mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Q3W x up to 10 cycles', 'prehydr': 'Premedicate: Dexamethasone 8mg IV + Ranitidine 50mg IV + Diphenhydramine 25mg IV', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF D3-D10 mandatory (high febrile neutropenia risk)', 'notes': 'Post-Docetaxel mCRPC. Higher myelotoxicity than Docetaxel. 20mg/m² less toxic with similar efficacy (PROSELICA).', 'monitoring': '', 'additional_nursing': 'Resuscitation facilities available.'},
        {'tumour': 'Cholangiocarcinoma', 'name': 'Gemcitabine + Cisplatin (ABC-02)', 'drugs': [{'drug': 'Gemcitabine', 'dose': '1000 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Cisplatin', 'dose': '25 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}], 'freq': 'D1+D8 Q3W x up to 8 cycles', 'prehydr': '500mL NS pre-Cisplatin; 500mL NS post', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone (MEC-HEC)', 'gcsf': 'As needed', 'notes': 'ABC-02 regimen. Lower Cisplatin dose (25mg/m²) vs other regimens.', 'monitoring': 'Biliary stent patent before starting — check LFTs. Audiometry baseline. Renal monitoring.', 'additional_nursing': ''},
        {'tumour': 'Cholangiocarcinoma', 'name': 'Durvalumab + Gemcitabine + Cisplatin (TOPAZ-1)', 'drugs': [{'drug': 'Durvalumab', 'dose': '1500mg flat', 'diluent': '250mL NS', 'route': 'IV', 'duration': '60 min'}, {'drug': 'Gemcitabine', 'dose': '1000 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Cisplatin', 'dose': '25 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}], 'freq': 'D1+D8 Q3W x 8 cycles, then Durvalumab maintenance 1500mg Q4W', 'prehydr': 'Cisplatin hydration as above', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'As needed', 'notes': 'TOPAZ-1 approval. Biliary stent patency essential.', 'monitoring': 'irAE monitoring.', 'additional_nursing': 'Durvalumab: infusion reaction — premedication as needed.'},
        {'tumour': 'Endometrial', 'name': 'Pembrolizumab + Carboplatin + Paclitaxel (RUBY)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}, {'drug': 'Carboplatin', 'dose': 'AUC 5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q3W x 6 cycles, then Pembro maintenance Q3W x up to 2 years', 'prehydr': 'Paclitaxel premedication', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF support', 'notes': 'RUBY trial. dMMR/MSI-H subgroup benefits most.', 'monitoring': 'irAE monitoring.', 'additional_nursing': 'Paclitaxel HSR protocol.'},
        {'tumour': 'Endometrial', 'name': 'Carboplatin + Paclitaxel (1st line)', 'drugs': [{'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}, {'drug': 'Carboplatin', 'dose': 'AUC 5-6', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q3W x 6-8 cycles', 'prehydr': 'Paclitaxel premedication: Dexamethasone 12mg IV + Chlorphenamine 10mg IV + Ranitidine 50mg IV', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF support', 'notes': 'GOG-209 standard. Neuropathy accumulates.', 'monitoring': 'CA-125 / imaging monitoring.', 'additional_nursing': ''},
        {'tumour': 'Thyroid', 'name': 'Lenvatinib (advanced thyroid)', 'drugs': [{'drug': 'Lenvatinib', 'dose': '24mg OD (DTC) or 18mg OD (MTC)', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Daily; dose reduce to 14mg → 10mg → 8mg for toxicity', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'SELECT trial (DTC). Hypertension, proteinuria, hand-foot, diarrhoea, fatigue. Urine protein monthly. Food effect: take consistently with or without food.', 'monitoring': 'BP monitoring D1, weekly x 4, monthly. QTc monitoring.', 'additional_nursing': ''},
        {'tumour': 'Thyroid', 'name': 'Sorafenib (radioiodine-refractory DTC)', 'drugs': [{'drug': 'Sorafenib', 'dose': '400mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous (on empty stomach)'}], 'freq': 'Continuous; dose reduce to 400mg OD or 400mg every other day for G3 toxicity', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'DECISION trial. HFS most common (urea cream prophylaxis). Hypertension. Avoid high-fat meals (reduces absorption by 29%).', 'monitoring': 'QTc monitoring.', 'additional_nursing': ''},
        {'tumour': 'Lung (NSCLC)', 'name': 'Durvalumab maintenance (Stage III, post-CRT)', 'drugs': [{'drug': 'Durvalumab', 'dose': '10mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '60 min'}], 'freq': 'Q2W x up to 12 months (PACIFIC)', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'PACIFIC trial. Start within 1-42 days post-CRT. No progression after CRT. Pneumonitis risk (overlap with radiation pneumonitis).', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Lung (NSCLC)', 'name': 'Pemetrexed maintenance (non-squamous)', 'drugs': [{'drug': 'Pemetrexed', 'dose': '500 mg/m²', 'diluent': '100mL NS', 'route': 'IV', 'duration': '10 min'}], 'freq': 'Q3W until progression', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Dexamethasone 4mg BD D1-D3', 'gcsf': 'Not routine', 'notes': 'Folic acid 400mcg OD + B12 1000mcg IM Q9W supplementation mandatory.', 'monitoring': 'Renal function monitoring (hold if CrCl <45).', 'additional_nursing': ''},
        {'tumour': 'Breast', 'name': 'Trastuzumab + Pertuzumab + Docetaxel (THP, HER2+)', 'drugs': [{'drug': 'Pertuzumab', 'dose': '840mg loading, 420mg sub', 'diluent': '250mL NS', 'route': 'IV', 'duration': '60 min loading, 30-60 min'}, {'drug': 'Trastuzumab', 'dose': '8mg/kg loading, 6mg/kg sub', 'diluent': '250mL NS', 'route': 'IV', 'duration': '90→30 min'}, {'drug': 'Docetaxel', 'dose': '75mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}], 'freq': 'Q3W x 6 cycles, then T+P maintenance (CLEOPATRA)', 'prehydr': 'Dexamethasone 8mg BD D-1,D0,D1 (Docetaxel)', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF D3-D10', 'notes': 'Pertuzumab: diarrhoea management. Left HER2+ metastatic or neoadjuvant first choice.', 'monitoring': 'ECHO before and Q3 cycles.', 'additional_nursing': ''},
        {'tumour': 'Breast', 'name': 'CDK4/6i + Letrozole (HR+ HER2-, 1st line mBC)', 'drugs': [{'drug': 'Ribociclib (or Palbociclib)', 'dose': 'Ribociclib 600mg OD D1-D21 / Palbociclib 125mg D1-D21', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D21 Q4W'}, {'drug': 'Letrozole', 'dose': '2.5mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Ribociclib/Palbociclib D1-D21 Q4W; Letrozole continuous', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'FBC D14 Cycle 1', 'notes': 'Fatigue, nausea common. VTE awareness.', 'monitoring': 'Neutropenia nadir D15 — FBC monitoring. QTc monitoring (Ribociclib — baseline, D14, C2D1). Palbociclib: no QTc concern.', 'additional_nursing': ''},
        {'tumour': 'Breast', 'name': 'Olaparib (BRCA-mutated, HER2-)', 'drugs': [{'drug': 'Olaparib', 'dose': '300mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Continuous; 250mg BD if interacting drugs', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn (nausea common — take with food)', 'gcsf': 'FBC monitoring', 'notes': 'gBRCA1/2 or sBRCA mutation. Anaemia, nausea, fatigue. MDS/AML risk (long-term). Avoid CYP3A4 inhibitors (itraconazole). Pneumonitis (rare).', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Ovarian', 'name': 'Bevacizumab + Carboplatin + Paclitaxel (ICON7)', 'drugs': [{'drug': 'Bevacizumab', 'dose': '7.5mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90→60→30 min'}, {'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}, {'drug': 'Carboplatin', 'dose': 'AUC 5-6', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q3W x 6 cycles, then Bevacizumab maintenance Q3W x 12 cycles', 'prehydr': 'Paclitaxel premedication', 'posthydr': '500mL NS', 'antiemetic': 'Standard', 'gcsf': 'G-CSF support', 'notes': 'ICON7/GOG-0218. Bevacizumab from Cycle 1 in ICON7 (different to GOG). Wound healing: hold perioperatively.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Bladder / Urothelial', 'name': 'Carboplatin + Gemcitabine (cisplatin-ineligible)', 'drugs': [{'drug': 'Gemcitabine', 'dose': '1000 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Carboplatin', 'dose': 'AUC 4.5-5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'D1+D8 Q3W x 4-6 cycles', 'prehydr': '500mL NS', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'As needed', 'notes': 'GCa regimen for cisplatin-ineligible (CrCl 30-60, ECOG 2, cardiac impairment). Less nephrotoxic. Maintenance Avelumab after stable/CR/PR.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Colorectal', 'name': 'Regorafenib (3rd line, mCRC)', 'drugs': [{'drug': 'Regorafenib', 'dose': '160mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D21 Q4W (low dose start: 80mg → 120mg → 160mg)'}], 'freq': 'D1-D21 Q4W; dose escalate from 80mg', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'CORRECT/CONCUR. Low dose start (80mg) then titrate reduces toxicity. HFS, fatigue, hypertension, hepatotoxicity (LFT weekly first 2 cycles). Take with low-fat breakfast.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Colorectal', 'name': 'TAS-102 (Trifluridine/Tipiracil, 3rd line)', 'drugs': [{'drug': 'TAS-102 (Lonsurf)', 'dose': '35 mg/m² BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D5 + D8-D12 Q4W'}], 'freq': 'D1-D5 and D8-D12 per 28-day cycle', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn (low emetogenic)', 'gcsf': 'G-CSF if febrile neutropenia', 'notes': 'RECOURSE trial. Myelosuppression: FBC before D8 (hold if ANC <0.5 or Plt <50). Take within 1 hour after meals. GI tolerability better than 5-FU.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Head & Neck (HNSCC)', 'name': 'Pembrolizumab monotherapy (recurrent/metastatic, CPS≥1)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W up to 35 cycles', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'KEYNOTE-048 (CPS≥1 or CPS≥20 for monotherapy). Thyroid Q3 cycles. Consider for PDL1 high patients.', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Pancreatic', 'name': 'mFOLFIRINOX (modified, adjuvant)', 'drugs': [{'drug': 'Oxaliplatin', 'dose': '85 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Irinotecan', 'dose': '150 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '90 min'}, {'drug': 'Leucovorin', 'dose': '400 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': '5-FU infusion', 'dose': '2400 mg/m²', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '46 hr pump'}], 'freq': 'Q2W x 12 cycles (6 months adjuvant)', 'prehydr': 'Atropine 0.25mg SC pre-Irinotecan', 'posthydr': 'Flush', 'antiemetic': '5HT3 + NK1 + Dexamethasone', 'gcsf': 'G-CSF D3-D8', 'notes': 'PRODIGE24 trial (adjuvant). No 5-FU bolus (modified). Start 3-12 weeks post-resection. ECOG 0-1 only.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Renal Cell (RCC)', 'name': 'Everolimus (2nd line, targeted)', 'drugs': [{'drug': 'Everolimus', 'dose': '10mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Daily; dose reduce to 5mg if G2+ toxicity', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'mTOR inhibitor. Pneumonitis (non-infectious) — steroid dose reduce. Stomatitis: dexamethasone mouthwash. Hyperglycaemia, hyperlipidaemia. PCP prophylaxis if on steroids.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Multiple Myeloma', 'name': 'Bortezomib + Cyclophosphamide + Dexamethasone (VCd)', 'drugs': [{'drug': 'Bortezomib', 'dose': '1.3 mg/m²', 'diluent': '2mL NS SC', 'route': 'SC', 'duration': 'D1,D8,D15,D22'}, {'drug': 'Cyclophosphamide', 'dose': '500mg', 'diluent': 'Oral (or IV)', 'route': 'PO', 'duration': 'D1,D8,D15'}, {'drug': 'Dexamethasone', 'dose': '40mg', 'diluent': 'Oral/IV', 'route': 'PO', 'duration': 'D1,D8,D15,D22'}], 'freq': 'Q4W x 4-6 cycles (induction)', 'prehydr': 'N/A (SC Bortezomib)', 'posthydr': 'N/A', 'antiemetic': 'Ondansetron prn', 'gcsf': 'VTE prophylaxis; Acyclovir prophylaxis', 'notes': 'Induction pre-ASCT. SC Bortezomib preferred (less neuropathy). Hold Cyclophosphamide if Plt <75.', 'monitoring': 'Dexamethasone: gastric protection, glucose monitoring.', 'additional_nursing': ''},
        {'tumour': 'Sarcoma', 'name': 'Trabectedin (L-sarcoma, 2nd line)', 'drugs': [{'drug': 'Trabectedin', 'dose': '1.5 mg/m²', 'diluent': '500mL NS', 'route': 'IV central', 'duration': '24 hr continuous infusion (CENTRAL LINE ONLY)'}], 'freq': 'Q3W via central venous access', 'prehydr': 'Dexamethasone 20mg IV before infusion (hepatoprotection)', 'posthydr': 'None', 'antiemetic': '5HT3 + Dexamethasone', 'gcsf': 'G-CSF if neutropenia; not day of infusion', 'notes': 'Liposarcoma/Leiomyosarcoma. LFTs — transaminase elevation common (usually reversible). Weekly FBC.', 'monitoring': 'CK monitoring (rhabdomyolysis rare).', 'additional_nursing': 'Central line mandatory (vesicant).'},
        {'tumour': 'Hepatocellular (HCC)', 'name': 'Lenvatinib (1st line alternative to Sorafenib)', 'drugs': [{'drug': 'Lenvatinib', 'dose': '12mg OD (BW≥60kg) or 8mg OD (BW<60kg)', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Daily; dose reduce to 8mg → 4mg for toxicity', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'REFLECT non-inferiority vs Sorafenib. Proteinuria (urine dipstick monthly). Hypothyroidism. Fatigue. Avoid if main portal vein involvement (≥50%).', 'monitoring': 'BP monitoring weekly first month.', 'additional_nursing': ''},
        {'tumour': 'Lymphoma (DLBCL / NHL)', 'name': 'Bendamustine + Rituximab (B-R, indolent NHL)', 'drugs': [{'drug': 'Rituximab', 'dose': '375 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': 'Standard Rituximab infusion'}, {'drug': 'Bendamustine', 'dose': '90 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '30-60 min D1+D2'}], 'freq': 'Q4W x 6 cycles', 'prehydr': 'Rituximab premedication; 500mL NS before Bendamustine', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF as needed', 'notes': 'STiL/BRIGHT trials. Less myelosuppression than R-CHOP. Nausea D1-D2 predictable. HBV reactivation with Rituximab.', 'monitoring': '', 'additional_nursing': 'Infusion reactions D1 (Bendamustine — slower rate).'},
    ],
    
}


@receiver(post_migrate)
def seed_master_tables(sender, **kwargs):
    """Auto-populate all mst_ lookup tables after migrations."""
    if sender.name != "master":
        return
    for model_label, entries in MASTER_SEED_DATA.items():
        try:
            model = apps.get_model(model_label)
            for entry in entries:
                if model_label == "master.ICDOTopography":
                    # ICDOTopography has (code, description, icd10_code)
                    code, description, icd10_code = entry
                    model.objects.get_or_create(
                        icdo_code=code,
                        defaults={"description": description, "icd10_code": icd10_code},
                    )
                elif model_label == "master.ICDOMorphology":
                    # ICDOMorphology has (code, description)
                    code, description = entry
                    model.objects.get_or_create(
                        icdo_code=code, defaults={"description": description}
                    )
                elif model_label == "master.ChemoLoadProtocol":
                    from django.utils.text import slugify
                    protocol = entry
                    label = (protocol.get("name") or "").strip()
                    tumour_label = (protocol.get("tumour") or "Unknown").strip()
                    if not label:
                        continue
                    base_code = slugify(f"{tumour_label}-{label}")
                    if not base_code:
                        import uuid
                        base_code = f"protocol-{uuid.uuid4().hex[:8]}"
                    code = base_code[:255]
                    defaults = {
                        "label": label,
                        "tumour_label": tumour_label,
                        "frequency": protocol.get("freq") or "",
                        "pre_hydration": protocol.get("prehydr") or "",
                        "post_hydration": protocol.get("posthydr") or "",
                        "antiemetic_protocol": protocol.get("antiemetic") or "",
                        "gcsf": protocol.get("gcsf") or "",
                        "monitoring": protocol.get("monitoring") or "",
                        "additional_nursing": protocol.get("additional_nursing") or "",
                        "notes": protocol.get("notes") or "",
                        "drug_schedule": [{"drug": d.get("drug") or "", "dose": d.get("dose") or "", "diluent": d.get("diluent") or "", "route": d.get("route") or "", "duration": d.get("duration") or ""} for d in (protocol.get("drugs") or [])]
                    }
                    model.objects.update_or_create(code=code, defaults=defaults)
                else:
                    # Standard LookupBase models: (code, label)
                    code, label = entry
                    model.objects.get_or_create(code=code, defaults={"label": label})
        except Exception:
            pass  # table may not exist yet on first migration — skip safely


# =============================================================================
# ABSTRACT BASE FOR ALL MASTER / LOOKUP TABLES
# =============================================================================


class LookupBase(models.Model):
    """Abstract base for all lookup / reference tables."""

    code = models.CharField(max_length=50, unique=True)
    label = models.CharField(max_length=255)

    class Meta:
        abstract = True
        ordering = ["label"]

    def __str__(self):
        return self.label


# =============================================================================
# MASTER LOOKUP TABLES
# =============================================================================

# ── Shared ────────────────────────────────────────────────────────────────────

class Habits(LookupBase):

    class Meta(LookupBase.Meta):
        db_table = "mst_habits"
        verbose_name = "Habit"
        verbose_name_plural = "Habits"

class HabitOptions(LookupBase):
    """Yes / Never / Unknown — used by all habit fields."""

    class Meta(LookupBase.Meta):
        db_table = "mst_habit_options"
        verbose_name = "Habit Option"
        verbose_name_plural = "Habit Options"

class CoMorbidities(LookupBase):

    class Meta(LookupBase.Meta):
        db_table = "mst_co_morbidities"
        verbose_name = "Co-Morbidity"
        verbose_name_plural = "Co-Morbidities"


class CoMorbiditieOptions(LookupBase):
    """
    Yes / No / Unknown — used by co-morbidity, familial cancer,
    treatment-given, and microscopic-confirmation fields.
    DB table name is UNCHANGED: mst_co_morbidities
    """

    class Meta(LookupBase.Meta):
        db_table = "mst_co_morbiditie_options"
        verbose_name = "Co-Morbidity Option"
        verbose_name_plural = "Co-Morbidity Options"


# ── Section I: Identifying Information ───────────────────────────────────────


class CaseRegistrationThrough(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_case_registration_through"
        verbose_name = "Case Registration Route"
        verbose_name_plural = "Case Registration Routes"


class ReferralType(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_referral_type"
        verbose_name = "Referral Type"
        verbose_name_plural = "Referral Types"


# ── Section II: Patient Demographics ─────────────────────────────────────────


class Gender(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_gender"
        verbose_name = "Gender"
        verbose_name_plural = "Gender Options"


class UniqueIdentificationType(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_unique_identification_type"
        verbose_name = "Unique Identification Type"
        verbose_name_plural = "Unique Identification Types"


class ResidenceType(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_residence_type"
        verbose_name = "Residence Type"
        verbose_name_plural = "Residence Types"

class RelativeType(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_relative_type"
        verbose_name = "Relative Type"
        verbose_name_plural = "Relative Types"

class City(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_city_ut"
        verbose_name = "City"
        verbose_name_plural = "Cities"

class State(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_state_ut"
        verbose_name = "State"
        verbose_name_plural = "States"


class MaritalStatus(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_marital_status"
        verbose_name = "Marital Status"
        verbose_name_plural = "Marital Statuses"


class EducationLevel(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_education_level"
        verbose_name = "Education Level"
        verbose_name_plural = "Education Levels"


# ── Section III: Familial Cancer History ─────────────────────────────────────


class CancerType(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_cancer_type"
        verbose_name = "Cancer Type (Familial)"
        verbose_name_plural = "Cancer Types (Familial)"


class ChemoLoadProtocol(models.Model):
    code = models.CharField(max_length=255, unique=True)
    label = models.CharField(max_length=255)
    tumour_label = models.CharField(max_length=255)
    frequency = models.CharField(max_length=255, blank=True, null=True)
    pre_hydration = models.TextField(blank=True, null=True)
    post_hydration = models.TextField(blank=True, null=True)
    antiemetic_protocol = models.TextField(blank=True, null=True)
    gcsf = models.TextField(blank=True, null=True)
    monitoring = models.TextField(blank=True, null=True)
    additional_nursing = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    drug_schedule = models.JSONField(blank=True, null=True, default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "mst_chemoloadprotocol"
        verbose_name = "Chemo Load Protocol"
        verbose_name_plural = "Chemo Load Protocols"
        ordering = ["tumour_label", "label"]

    def __str__(self):
        return f"{self.tumour_label} - {self.label}"




class RelativeDegree(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_relative_degree"
        verbose_name = "Relative Degree"
        verbose_name_plural = "Relative Degrees"


# ── Section III: Method of Diagnosis ─────────────────────────────────────────


class MethodOfDiagnosis(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_method_of_diagnosis"
        verbose_name = "Method of Diagnosis"
        verbose_name_plural = "Methods of Diagnosis"


# ── Section III: Diagnostic Details ──────────────────────────────────────────

class MicroscopicMethod(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_microscopic_method_type"
        verbose_name = "MicroscopicMethod"
        verbose_name_plural = "MicroscopicMethod Options"

class XRayMethod(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_xray_method_type"
        verbose_name = "MicroscopicMethod"
        verbose_name_plural = "MicroscopicMethod Options"

class DiagnosticOtherMethod(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_diag_others_method_type"
        verbose_name = "MicroscopicMethod"
        verbose_name_plural = "MicroscopicMethod Options"

class Laterality(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_laterality"
        verbose_name = "Laterality"
        verbose_name_plural = "Laterality Options"


class LateralityPairedSite(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_laterality_paired_site"
        verbose_name = "Laterality — Paired Site Detail"
        verbose_name_plural = "Laterality — Paired Site Details"


class SequenceType(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_sequence_type"
        verbose_name = "Sequence Type"
        verbose_name_plural = "Sequence Types"

# ── Section III-IV: ICD-O-3 Coding (Topography & Morphology) ─────────────────


class ICDOTopography(models.Model):
    """ICD-O-3 Topography codes for cancer sites (primary & secondary)."""

    icdo_code = models.CharField(
        max_length=20,
        unique=True,
        db_index=True,
        verbose_name="ICD-O-3 Topography Code",
    )
    description = models.CharField(
        max_length=255, verbose_name="Anatomical Site Description"
    )
    icd10_code = models.CharField(
        max_length=10, verbose_name="ICD-10 Code", help_text="Mapped ICD-10 cancer code"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "mst_icdo_topography"
        verbose_name = "ICD-O-3 Topography"
        verbose_name_plural = "ICD-O-3 Topographies"
        ordering = ["icdo_code"]

    def __str__(self):
        return f"{self.icdo_code} - {self.description}"


class ICDOMorphology(models.Model):
    """ICD-O-3 Morphology codes for tumor histology types."""

    icdo_code = models.CharField(
        max_length=20,
        unique=True,
        db_index=True,
        verbose_name="ICD-O-3 Morphology Code",
    )
    description = models.CharField(
        max_length=255, verbose_name="Morphology Description"
    )
    icd10_code = models.CharField(
        max_length=10,
        blank=True,
        null=True,
        verbose_name="ICD-10 Code",
        help_text="Mapped ICD-10 cancer code",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "mst_icdo_morphology"
        verbose_name = "ICD-O-3 Morphology"
        verbose_name_plural = "ICD-O-3 Morphologies"
        ordering = ["icdo_code"]

    def __str__(self):
        return f"{self.icdo_code} - {self.description}"


# ── Section IV: Clinical Stage & Treatment ────────────────────────────────────


class ClinicalExtentOfDisease(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_clinical_extent_of_disease"
        verbose_name = "Clinical Extent of Disease"
        verbose_name_plural = "Clinical Extents of Disease"


class StagingSystem(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_staging_system"
        verbose_name = "Staging System"
        verbose_name_plural = "Staging Systems"


class TreatmentAllopathicType(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_treatment_allopathic_type"
        verbose_name = "Treatment Allopathic Type"
        verbose_name_plural = "Treatment Allopathic Types"


class TargetedTherapyType(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_targeted_therapy_type"
        verbose_name = "Targeted Therapy Type"
        verbose_name_plural = "Targeted Therapy Types"


# ── Section V: ECOG ──────────────────────────────────────────────────────────


class ECOGStatus(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_ecog_status"
        verbose_name = "ECOG Performance Status"
        verbose_name_plural = "ECOG Performance Statuses"


# ── Follow-up ─────────────────────────────────────────────────────────────────


# class MethodOfFollowUp(LookupBase):
#     class Meta(LookupBase.Meta):
#         db_table = "mst_method_of_followup"
#         verbose_name = "Method of Follow-Up"
#         verbose_name_plural = "Methods of Follow-Up"


# class VitalStatus(LookupBase):
#     class Meta(LookupBase.Meta):
#         db_table = "mst_vital_status"
#         verbose_name = "Vital Status"
#         verbose_name_plural = "Vital Statuses"


# class DiseaseStatus(LookupBase):
#     class Meta(LookupBase.Meta):
#         db_table = "mst_disease_status"
#         verbose_name = "Disease Status"
#         verbose_name_plural = "Disease Statuses"


# ── Approval ──────────────────────────────────────────────────────────────────


class ApprovalStatus(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_approval_status"
        verbose_name = "Approval Status"
        verbose_name_plural = "Approval Statuses"


# ── Schedule ──────────────────────────────────────────────────────────────────


class ScheduleUrgency(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_schedule_urgency"
        verbose_name = "Schedule Urgency"
        verbose_name_plural = "Schedule Urgencies"

class TreatmentIntention(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_treatment_intention"
        verbose_name = "Treatment Intention"
        verbose_name_plural = "Treatment Intentions"

class TreatmentRole(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_treatment_role"
        verbose_name = "Treatment Role"
        verbose_name_plural = "Treatment Roles"

class CDTDetails(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_cdt_details"
        verbose_name = "CDT Detail"
        verbose_name_plural = "CDT Details"


class RHBsAg(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rhbsag"
        verbose_name = "HBsAg"
        verbose_name_plural = "HBsAg"

class RAntiHCV(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_ranti_hcv"
        verbose_name = "AntiHCV"
        verbose_name_plural = "AntiHCV"
    
class RHIV(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rhiv"
        verbose_name = "HIV"
        verbose_name_plural = "HIV"

class RStatus(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rstatus"
        verbose_name = "Status"
        verbose_name_plural = "RStatus"


class RClinicalStage(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rclinical_stage"
        verbose_name = "ClinicalStage"
        verbose_name_plural = "ClinicalStage"
        
class RIMDCRiskScore(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rimdc_risk_score"
        verbose_name = "IMDC Risk Score"
        verbose_name_plural = "IMDC Risk Score"

class RTreatmentMain(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rtreatment_main"
        verbose_name = "Treatment Main"
        verbose_name_plural = "Treatment Main"

class RTreatmentSub(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rtreatment_sub"
        verbose_name = "Treatment Sub"
        verbose_name_plural = "Treatment Sub"

class RClinicalTrail(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rclinical_trail"
        verbose_name = "Clinical Trail"
        verbose_name_plural = "Clinical Trail"


class RDifferentiationGrade(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rdifferentiation_grade"
        verbose_name = "Differentiation / Grade"
        verbose_name_plural = "Differentiation / Grade"

class RLymphovascularInvasion(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rlymphovascular_invasion"
        verbose_name = "Lymphovascular Invasion"
        verbose_name_plural = "Lymphovascular Invasion"

class RPerineuralInvasion(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rperineural_invasion"
        verbose_name = "Perineural Invasion"
        verbose_name_plural = "Perineural Invasion"

class RSurgicalMargins(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rsurgical_margins"
        verbose_name = "Surgical Margins"
        verbose_name_plural = "Surgical Margins"

class RMSIStatus(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rmsi_status"
        verbose_name = "MSI Status"
        verbose_name_plural = " MSI Status"

class RHER2Status(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rher2_status"
        verbose_name = "HER2 Status"
        verbose_name_plural = "HER2 Status"

class REGFRMutation(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_regfr_mutation"
        verbose_name = "EGFR Mutation"
        verbose_name_plural = "EGFR Mutation"

class RALKFusion(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_ralk_fusion"
        verbose_name = "ALK Fusion"
        verbose_name_plural = "ALK Fusion"

class RROS1Fusion(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rros1_fusion"
        verbose_name = "ROS1 Fusion"
        verbose_name_plural = "ROS1 Fusion"

class RKRASMutation(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rkras_mutation"
        verbose_name = "KRAS Mutation"
        verbose_name_plural = "KRAS Mutation"

class RBRAFMutation(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rbraf_mutation"
        verbose_name = "BRAF Mutation"
        verbose_name_plural = "BRAF Mutation"

class RPrimaryImagingModality(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rprimary_imaging_modality"
        verbose_name = "Primary Imaging Modality"
        verbose_name_plural = "Primary Imaging Modality"

class RSurgeryPerformed(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rsurgery_performed"
        verbose_name = "Surgery Performed"
        verbose_name_plural = "Surgery Performed"

class RSurgicalIntent(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rsurgical_intent"
        verbose_name = "Surgical Intent"
        verbose_name_plural = "Surgical Intent"

class RLymphNodeDissection(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rlymph_node_dissection"
        verbose_name = "Lymph Node Dissection"
        verbose_name_plural = "Lymph Node Dissection"

class RRadiationGiven(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rradiation_given"
        verbose_name = "Radiation Given"
        verbose_name_plural = "Radiation Given"

class RRadiationTechnique(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rradiation_technique"
        verbose_name = "Radiation Technique"
        verbose_name_plural = "Radiation Technique"

class RLineofTherapy(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rline_of_therapy"
        verbose_name = "Line of Therapy"
        verbose_name_plural = "Line of Therapy"

class RICIAgent(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rici_agent"
        verbose_name = "ICI Agent"
        verbose_name_plural = "ICI Agent"

class RICIFrequency(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rici_frequency"
        verbose_name = "ICI Frequency"
        verbose_name_plural = "ICI Frequency"

class RFollowUpFrequency(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rfollowup_frequency"
        verbose_name = "Follow-Up Frequency"
        verbose_name_plural = "Follow-Up Frequency"

class RInformedConsentObtained(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rinformed_consent_obtained"
        verbose_name = "Informed Consent Obtained"
        verbose_name_plural = "Informed Consent Obtained"

class RPalliativeCareReferral(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_rpalliative_care_referral"
        verbose_name = "Palliative Care Referral"
        verbose_name_plural = "Palliative Care Referral"

class TreatmentModality(LookupBase):
    class Meta(LookupBase.Meta):
        db_table = "mst_treatment_modality"
        verbose_name = "Treatment Modality"
        verbose_name_plural = "Treatment Modalities"




"""
Lookup / reference tables for Patient Follow-Up Form.

All dropdown/choice fields are extracted into dedicated lookup tables.
Each lookup table follows the pattern:
  - code  : short unique identifier (matches the HTML form value)
  - label : human-readable display name

Lookup tables are auto-seeded after every `python manage.py migrate` via the
post_migrate signal.
"""

# =============================================================================
# AUTO-SEED DATA
# Runs automatically after every `python manage.py migrate`.
# Uses get_or_create — safe to run multiple times.
# =============================================================================

FOLLOWUP_SEED_DATA = {
    "master.MethodOfFollowup": [
        ("hospital_visit", "Hospital Visit"),
        ("post_email", "Post/email"),
        ("telephone", "Telephone"),
        ("house_visit", "House Visit"),
        ("public_database", "Public Database"),
        ("special_survey", "Special survey/study"),
        ("others", "Others"),
    ],
    "master.VitalStatus": [
        ("alive", "Alive"),
        ("dead", "Dead"),
        ("unknown", "Unknown"),
    ],
    "master.DiseaseStatus": [
        ("no_evidence_of_disease", "No Evidence of Disease"),
        ("no_evidence_of_disease_but_second_primary_present", "No Evidence of Disease but Second Primary Present"),
        ("no_evidence_of_disease_but_other_illness_or_conditions_present", "No Evidence of Disease but other illness or conditions present"),
        ("cancer_in_regression_residual_disease", "Cancer in Regression/Residual Disease"),
        ("cancer_in_progression_recurrence", "Cancer in Progression/Recurrence(Primary Disease and/or Metastasis)"),
        ("too_advance_cachexia", "Too Advanced/Cachexia"),
        ("no_evidence_of_disease_but_on_chemo_hormonal_therapy", "No Evidence of Disease but on chemo/hormonal therapy"),
        ("others", "Others(specify)"),
        ("unknown", "Unknown"),
    ],
    "master.Treatment": [
        ("yes", "Yes"),
        ("no", "No"),
    ],
    "master.TreatmentType": [
        ("allopathic", "Allopathic"),
        ("non_allopathic", "Non Allopathic"),
        ("both", "Both"),
    ],
    "master.PlaceOfDeath": [
        ("at_reporting_institution", "At Reporting Institution(RI)"),
        ("other_hospital", "Other hospital"),
        ("residence", "Residence"),
        ("not_available", "Not available/unknown"),
        ("others", "Others(specify)"),
    ],
    "master.SourceOfInformation": [
        ("civil_registration_system", "Civil Registration System(local register office/municipal corporation/all-cause mortality database)"),
        ("burial_cremation_record", "Burial/Cremation record"),
        ("voter_list", "Voter List"),
        ("aadhaar", "Aadhaar"),
        ("census", "Census"),
        ("ayushman_bharat_digital_mission_database", "Ayushman Bharat Digital Mission Database"),
        ("others_specify", "Others specify"),
        ("not_available", "Not available/Unknown"),
    ],
    "master.CauseOfDeathInfo": [
        ("ia_immediate_cause", "IA Immediate Cause"),
        ("ib_antecedent_cause", "IB Antecedent Cause"),
        ("ic_underlying_cause", "IC Underlying Cause"),
        ("ii_contributory_or_significant_conditions_or_diseases", "II Contributory or Significant condition/s or Diseases/s"),
    ],
    "master.FollowupVisitType": [
        ("routine_follow_up", "Routine Follow-Up"),
        ("on_treatment_visit", "On-Treatment Visit"),
        ("response_assessment", "Response Assessment"),
        ("toxicity_review", "Toxicity Review"),
        ("end_of_treatment", "End of Treatment"),
        ("progression_assessment", "Progression Assessment"),
        ("palliative_care_review", "Palliative Care Review"),
        ("unscheduled_emergency", "Unscheduled / Emergency"),
    ],
    "master.FollowupResponseCriteria": [
        ("recist_1_1", "RECIST 1.1"),
        ("irecist", "iRECIST"),
        ("irrc", "irRC"),
        ("clinical_assessment", "Clinical assessment"),
        ("tumour_marker", "Tumour marker"),
    ],
    "master.FollowupResponseAssessment": [
        ("cr", "CR - Complete Response"),
        ("pr", "PR - Partial Response"),
        ("sd", "SD - Stable Disease"),
        ("pd", "PD - Progressive Disease"),
        ("icr", "iCR"),
        ("ipr", "iPR"),
        ("isd", "iSD"),
        ("ipd", "iPD"),
        ("upd", "uPD"),
        ("ne", "NE"),
        ("too_early_to_assess", "Too early to assess"),
    ],
    "master.FollowupBestOverallResponse": [
        ("cr", "CR"),
        ("pr", "PR"),
        ("sd", "SD"),
        ("pd", "PD"),
        ("ne", "NE"),
    ],
    "master.FollowupDiseaseEventType": [
        ("none_ongoing", "None / Ongoing"),
        ("progression", "Progression"),
        ("hyperprogression", "Hyperprogression"),
        ("mixed_response", "Mixed Response"),
        ("pseudoprogression", "Pseudoprogression"),
        ("lost_to_follow_up", "Lost to Follow Up"),
        ("treatment_completed", "Treatment Completed"),
        ("treatment_discontinued_toxicity", "Treatment Discontinued - Toxicity"),
        ("death", "Death"),
        ("other", "Other"),
    ],
    "master.FollowupScanType": [
        ("ct_chest", "CT Chest"),
        ("ct_abdomen_pelvis", "CT Abdomen / Pelvis"),
        ("pet_ct", "PET-CT (FDG)"),
        ("mri_brain", "MRI Brain"),
        ("mri_spine", "MRI Spine"),
        ("bone_scan", "Bone Scan"),
        ("usg_abdomen", "USG Abdomen"),
        ("echocardiography", "Echocardiography"),
        ("hrct_chest", "HRCT Chest"),
        ("other_scan", "Other"),
    ],
    "master.FollowupIraeToxicity": [
        ("pneumonitis", "Pneumonitis"),
        ("colitis_diarrhoea", "Colitis / Diarrhoea"),
        ("hepatitis", "Hepatitis"),
        ("dermatitis_rash", "Dermatitis / Rash"),
        ("thyroiditis", "Thyroiditis"),
        ("adrenal_insufficiency", "Adrenal insufficiency"),
        ("nephritis", "Nephritis"),
        ("myocarditis", "Myocarditis"),
        ("neuropathy", "Neuropathy"),
        ("arthritis_myalgia", "Arthritis / Myalgia"),
        ("hypophysitis", "Hypophysitis"),
        ("uveitis", "Uveitis"),
        ("pancreatitis", "Pancreatitis"),
        ("other_irae", "Other irAE"),
    ],
    "master.FollowupChemoToxicity": [
        ("nausea_vomiting", "Nausea / Vomiting"),
        ("neutropenia", "Neutropenia"),
        ("anaemia", "Anaemia"),
        ("thrombocytopenia", "Thrombocytopenia"),
        ("fatigue", "Fatigue / Asthenia"),
        ("peripheral_neuropathy", "Peripheral Neuropathy"),
        ("mucositis", "Mucositis / Stomatitis"),
        ("alopecia", "Alopecia"),
        ("diarrhoea", "Diarrhoea"),
        ("nephrotoxicity", "Nephrotoxicity"),
        ("ototoxicity", "Ototoxicity"),
        ("hand_foot_syndrome", "Hand-Foot Syndrome"),
        ("constipation", "Constipation"),
        ("other", "Other"),
    ],
    "master.FollowupNextPlan": [
        ("continue_same_regimen", "Continue same regimen"),
        ("continue_ici_reduce_chemo_dose", "Continue ICI - reduce chemo dose"),
        ("continue_ici_hold_chemo", "Continue ICI - hold chemo"),
        ("hold_ici_continue_chemo", "Hold ICI - continue chemo"),
        ("hold_both_reassess", "Hold both - reassess"),
        ("change_regimen_progression", "Change regimen - progression"),
        ("change_regimen_toxicity", "Change regimen - toxicity"),
        ("switch_to_2nd_line", "Switch to 2nd line"),
        ("switch_to_3rd_line", "Switch to 3rd line"),
        ("palliative_best_supportive_care", "Palliative / Best supportive care"),
        ("radiotherapy_referral", "Radiotherapy referral"),
        ("surgical_referral", "Surgical referral"),
        ("maintenance_ici", "Maintenance ICI"),
        ("treatment_completed_surveillance", "Treatment completed - surveillance"),
        ("clinical_trial_referral", "Clinical trial referral"),
    ],
    "master.ChemoLoadProtocol": [
        {'tumour': 'Lung (NSCLC)', 'name': 'Carboplatin + Pemetrexed + Pembrolizumab (KPP)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Carboplatin', 'dose': 'AUC 5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': 'Pemetrexed', 'dose': '500 mg/m²', 'diluent': '100mL NS', 'route': 'IV', 'duration': '10 min'}], 'freq': 'Q3W x 4 cycles, then Pembro + Pemetrexed maintenance', 'prehydr': '500mL NS over 1 hr before Carboplatin', 'posthydr': '500mL NS over 1 hr post', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV pre; Aprepitant 125mg D1, 80mg D2-D3', 'gcsf': 'Consider G-CSF if febrile neutropenia risk >20%', 'notes': 'Dexamethasone 4mg BD D3-D5 to prevent pemetrexed rash/fatigue. Folic acid 400mcg OD + Vit B12 1000mcg IM Q9W.', 'monitoring': 'Check renal function (CrCl >45).', 'additional_nursing': ''},
        {'tumour': 'Lung (NSCLC)', 'name': 'Carboplatin + Paclitaxel + Bevacizumab + Atezolizumab (BEP-A)', 'drugs': [{'drug': 'Atezolizumab', 'dose': '1200mg flat', 'diluent': '250mL NS', 'route': 'IV', 'duration': '60 min (1st), 30 min (sub)'}, {'drug': 'Bevacizumab', 'dose': '15mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90 min (1st), 60 min, 30 min'}, {'drug': 'Carboplatin', 'dose': 'AUC 6', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}], 'freq': 'Q3W x 4-6 cycles, then Atezolizumab + Bevacizumab maintenance', 'prehydr': '1L NS over 1 hr. Premedicate: Dexamethasone 12mg IV, Chlorphenamine 10mg IV, Ranitidine 50mg IV (30 min before Paclitaxel)', 'posthydr': '500mL NS over 1 hr', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV; Aprepitant D1-D3', 'gcsf': 'G-CSF D3-D10 or pegfilgrastim D2', 'notes': 'No Bevacizumab if squamous histology, haemoptysis, or recent surgery.', 'monitoring': 'Monitor BP each cycle (Bevacizumab).', 'additional_nursing': 'Paclitaxel hypersensitivity protocol in place.'},
        {'tumour': 'Lung (NSCLC)', 'name': 'Nivolumab + Ipilimumab (Dual ICI)', 'drugs': [{'drug': 'Nivolumab', 'dose': '3mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Ipilimumab', 'dose': '1mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W x 4 cycles (both), then Nivolumab 480mg Q4W maintenance', 'prehydr': 'None required', 'posthydr': 'Flush 30mL NS post each drug', 'antiemetic': 'Ondansetron 8mg IV prn', 'gcsf': 'Not routine', 'notes': '', 'monitoring': 'Monitor LFTs, TFTs, cortisol each cycle.', 'additional_nursing': 'irAE protocol in place. Do not co-administer; separate infusions.'},
        {'tumour': 'Lung (NSCLC)', 'name': 'Pembrolizumab monotherapy (PDL1 ≥50%)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W or 400mg Q6W; up to 35 cycles (2 years)', 'prehydr': 'None', 'posthydr': 'Flush 30mL NS', 'antiemetic': 'Prn only', 'gcsf': 'Not routine', 'notes': 'Confirm PDL1 TPS ≥50% (22C3 assay). Thyroid function Q3 cycles.', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Lung (NSCLC)', 'name': 'Carboplatin + Gemcitabine (Squamous)', 'drugs': [{'drug': 'Gemcitabine', 'dose': '1250 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Carboplatin', 'dose': 'AUC 5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Gemcitabine D1+D8, Carboplatin D1 Q3W x 4-6 cycles', 'prehydr': '500mL NS pre-Carboplatin', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV', 'gcsf': 'As required', 'notes': 'Reduce Gemcitabine if grade 3/4 haematotoxicity.', 'monitoring': 'Monitor FBC before D8 (hold Gemcitabine if ANC <1.0 or Plt <75).', 'additional_nursing': ''},
        {'tumour': 'Lung (NSCLC)', 'name': 'Docetaxel monotherapy (2nd line)', 'drugs': [{'drug': 'Docetaxel', 'dose': '75 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}], 'freq': 'Q3W or 36mg/m² weekly', 'prehydr': 'Premedicate: Dexamethasone 8mg BD x 3 days (D-1, D0, D1)', 'posthydr': 'None', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV', 'gcsf': 'G-CSF D3-D10 prophylaxis recommended', 'notes': 'Peripheral neuropathy — dose reduce if G2.', 'monitoring': 'Fluid retention cumulative — monitor oedema.', 'additional_nursing': 'Nail changes: patient counselling.'},
        {'tumour': 'Lung (SCLC)', 'name': 'Carboplatin + Etoposide + Atezolizumab (IMpower133)', 'drugs': [{'drug': 'Atezolizumab', 'dose': '1200mg flat', 'diluent': '250mL NS', 'route': 'IV', 'duration': '60 min (1st), 30 min'}, {'drug': 'Carboplatin', 'dose': 'AUC 5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': 'Etoposide', 'dose': '100 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '1 hr'}], 'freq': 'Etoposide D1-D3, Carboplatin D1, Atezolizumab D1 Q3W x 4 cycles; then Atezolizumab maintenance', 'prehydr': '500mL NS pre-Carboplatin', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV; Aprepitant D1-D3', 'gcsf': 'G-CSF D5-D10 prophylaxis', 'notes': '', 'monitoring': 'Monitor BP and infusion reactions with Atezolizumab.', 'additional_nursing': 'irAE protocol active.'},
        {'tumour': 'Lung (SCLC)', 'name': 'Carboplatin + Etoposide (Classic EP)', 'drugs': [{'drug': 'Carboplatin', 'dose': 'AUC 5-6', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': 'Etoposide', 'dose': '100 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '1 hr'}], 'freq': 'Etoposide D1-D3, Carboplatin D1 Q3W x 4-6 cycles', 'prehydr': '500mL NS', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV; Aprepitant D1-D3', 'gcsf': 'G-CSF prophylaxis strongly recommended', 'notes': 'Alopecia universal. Myelosuppression nadir D10-14. SVCO: treat empirically if diagnosis established.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Lung (SCLC)', 'name': 'Topotecan (2nd line)', 'drugs': [{'drug': 'Topotecan', 'dose': '1.5 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'D1-D5 Q3W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron 8mg IV', 'gcsf': 'G-CSF D7-D12', 'notes': 'Severe myelosuppression expected. Reduce dose if CrCl <40. Oral formulation available at 2.3mg/m².', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Breast', 'name': 'AC → Paclitaxel + Trastuzumab (HER2+)', 'drugs': [{'drug': 'Doxorubicin', 'dose': '60 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': '5-10 min'}, {'drug': 'Cyclophosphamide', 'dose': '600 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q2W x 4 cycles AC (dose-dense), then Paclitaxel 80mg/m² weekly + Trastuzumab Q3W x 12 weeks', 'prehydr': '1L NS over 1 hr', 'posthydr': '500mL NS', 'antiemetic': '5HT3 antagonist + NK1 antagonist + Dexamethasone (HEC protocol)', 'gcsf': 'Pegfilgrastim D2 (dose-dense mandatory)', 'notes': '', 'monitoring': 'MUGA/Echo before anthracycline and Q3 cycles with Trastuzumab. Cardiotoxicity monitoring. LVEF must be >50%.', 'additional_nursing': 'Red urine from Doxorubicin: counsel patient.'},
        {'tumour': 'Breast', 'name': 'Pembrolizumab + Nab-Paclitaxel (TNBC, KEYNOTE-522)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Nab-Paclitaxel', 'dose': '260 mg/m²', 'diluent': '20mL NS (reconstituted)', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Pembro + Nab-paclitaxel Q3W x 4 neoadjuvant, then Pembro + AC Q3W x 4, then surgery, then Pembro adjuvant Q3W x 9', 'prehydr': 'None (Nab-paclitaxel requires no steroid premedication)', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV', 'gcsf': 'G-CSF support', 'notes': 'PDL1 CPS ≥10 preferred.', 'monitoring': 'irAE monitoring throughout.', 'additional_nursing': 'No Cremophor — no hypersensitivity premedication needed.'},
        {'tumour': 'Breast', 'name': 'Capecitabine + Lapatinib (HER2+ refractory)', 'drugs': [{'drug': 'Lapatinib', 'dose': '1250mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'OD continuous'}, {'drug': 'Capecitabine', 'dose': '2000 mg/m²/day in 2 divided doses', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D14'}], 'freq': 'Q3W, Capecitabine D1-D14; Lapatinib continuous', 'prehydr': 'N/A (oral)', 'posthydr': 'N/A', 'antiemetic': 'Domperidone/Metoclopramide prn', 'gcsf': 'Not routine', 'notes': 'Hand-foot syndrome: emollients, dose reduce for G2+. Take Capecitabine within 30 min of food.', 'monitoring': 'Lapatinib: QTc monitoring, diarrhoea management.', 'additional_nursing': ''},
        {'tumour': 'Breast', 'name': 'FEC100 (Adjuvant)', 'drugs': [{'drug': '5-Fluorouracil', 'dose': '500 mg/m²', 'diluent': '100mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': 'Epirubicin', 'dose': '100 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': '5-10 min'}, {'drug': 'Cyclophosphamide', 'dose': '500 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q3W x 3 cycles, then Docetaxel x 3', 'prehydr': '1L NS', 'posthydr': '500mL NS', 'antiemetic': '5HT3 + NK1 + Dexamethasone (HEC)', 'gcsf': 'G-CSF D3-D10 or pegfilgrastim D2', 'notes': 'Cumulative Epirubicin limit 900mg/m². Amenorrhoea common. Fertility discussion pre-treatment.', 'monitoring': 'LVEF monitoring.', 'additional_nursing': ''},
        {'tumour': 'Breast', 'name': 'Eribulin (metastatic, 2nd line+)', 'drugs': [{'drug': 'Eribulin', 'dose': '1.4 mg/m²', 'diluent': '5mL NS', 'route': 'IV', 'duration': '2-5 min bolus'}], 'freq': 'D1+D8 Q3W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron prn', 'gcsf': 'G-CSF if nadir severe', 'notes': 'Neutropenia nadir D10-14. Hold D8 if ANC <1.0.', 'monitoring': 'QTc prolongation: baseline ECG.', 'additional_nursing': ''},
        {'tumour': 'Colorectal', 'name': 'FOLFOX + Bevacizumab', 'drugs': [{'drug': 'Bevacizumab', 'dose': '5mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90 min (1st), 60 min, 30 min'}, {'drug': 'Oxaliplatin', 'dose': '85 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Leucovorin', 'dose': '400 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr (concurrent)'}, {'drug': '5-FU bolus', 'dose': '400 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': '5-FU infusion', 'dose': '2400 mg/m²', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '46 hr pump'}], 'freq': 'Q2W', 'prehydr': 'Warm patient extremities during Oxaliplatin (cold sensitivity)', 'posthydr': 'Flush after 5-FU bolus', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV', 'gcsf': 'Not routine for FOLFOX', 'notes': 'Oxaliplatin cumulative neuropathy: dose reduce at G2. 5-FU toxicity if DPD deficient (test pre-treatment).', 'monitoring': '', 'additional_nursing': 'Cold precautions 3-5 days post infusion. 5-FU pump: patient education for extravasation, pump malfunction.'},
        {'tumour': 'Colorectal', 'name': 'FOLFIRI + Bevacizumab', 'drugs': [{'drug': 'Bevacizumab', 'dose': '5mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90 min (1st), 60 min, 30 min'}, {'drug': 'Irinotecan', 'dose': '180 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '90 min'}, {'drug': 'Leucovorin', 'dose': '400 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': '5-FU bolus', 'dose': '400 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': '5-FU infusion', 'dose': '2400 mg/m²', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '46 hr pump'}], 'freq': 'Q2W', 'prehydr': 'None special', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone + Atropine 0.25mg SC before Irinotecan (cholinergic syndrome)', 'gcsf': 'Consider if neutropenia', 'notes': 'Irinotecan: delayed diarrhoea D3-D10 — Loperamide 4mg stat then 2mg Q2H until diarrhoea-free 12 hr. UGT1A1*28 testing (dose reduce if homozygous).', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Colorectal', 'name': 'FOLFOX + Cetuximab (RAS/BRAF WT)', 'drugs': [{'drug': 'Cetuximab', 'dose': '400mg/m² loading, then 250mg/m² weekly', 'diluent': '250mL NS', 'route': 'IV', 'duration': '120 min loading, 60 min sub'}, {'drug': 'Oxaliplatin', 'dose': '85 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Leucovorin', 'dose': '400 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': '5-FU bolus', 'dose': '400 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': '5-FU infusion', 'dose': '2400 mg/m²', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '46 hr pump'}], 'freq': 'Q2W (Cetuximab weekly or Q2W)', 'prehydr': 'Antihistamine + steroid 30-60 min before Cetuximab (infusion reaction)', 'posthydr': 'Flush', 'antiemetic': 'Standard', 'gcsf': 'As needed', 'notes': 'Hypomagnesaemia: supplement Mg. Only for RAS/RAF wild-type left-sided tumours.', 'monitoring': '', 'additional_nursing': 'Acneiform rash predicts response — skin care protocol.'},
        {'tumour': 'Colorectal', 'name': 'Capecitabine + Oxaliplatin (XELOX/CAPOX)', 'drugs': [{'drug': 'Oxaliplatin', 'dose': '130 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Capecitabine', 'dose': '1000 mg/m² BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D14'}], 'freq': 'Q3W', 'prehydr': 'Warm extremities during Oxaliplatin', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone D1; Domperidone prn oral days', 'gcsf': 'Not routine', 'notes': 'More convenient than FOLFOX. Similar efficacy. Cold precautions post Oxaliplatin.', 'monitoring': '', 'additional_nursing': 'Hand-foot syndrome, neuropathy as per protocol.'},
        {'tumour': 'Colorectal', 'name': 'Nivolumab + Ipilimumab (MSI-H/dMMR)', 'drugs': [{'drug': 'Nivolumab', 'dose': '3mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Ipilimumab', 'dose': '1mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W x 4 cycles, then Nivolumab 480mg Q4W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Only for MSI-H / dMMR confirmed. First-line approved in MSI-H mCRC.', 'monitoring': 'irAE monitoring mandatory.', 'additional_nursing': ''},
        {'tumour': 'Gastric / GEJ', 'name': 'FLOT (Perioperative)', 'drugs': [{'drug': 'Docetaxel', 'dose': '50 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}, {'drug': 'Oxaliplatin', 'dose': '85 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Leucovorin', 'dose': '200 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': '5-FU', 'dose': '2600 mg/m²', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '24 hr pump'}], 'freq': 'Q2W x 4 pre-op + 4 post-op', 'prehydr': 'Dexamethasone 8mg BD D-1,D0,D1 (for Docetaxel)', 'posthydr': '500mL NS', 'antiemetic': '5HT3 + NK1 + Dexamethasone', 'gcsf': 'G-CSF D3-D8 or pegfilgrastim D2', 'notes': 'Performance status must allow surgery. Dose delays common — manage neutropenia. Superior to ECF/ECX in resectable gastric/GEJ.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Gastric / GEJ', 'name': 'Nivolumab + FOLFOX (CheckMate-649, 1st line)', 'drugs': [{'drug': 'Nivolumab', 'dose': '360mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Oxaliplatin', 'dose': '85 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Leucovorin', 'dose': '400 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': '5-FU bolus', 'dose': '400 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': '5-FU infusion', 'dose': '2400 mg/m²', 'diluent': '500mL NS', 'route': 'IV infusion', 'duration': '46 hr pump'}], 'freq': 'Q2W', 'prehydr': 'None special', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'As needed', 'notes': 'CPS ≥5 preferred. Nivolumab every 2 weeks with FOLFOX. Consider switch to maintenance after 6 cycles chemo.', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Gastric / GEJ', 'name': 'Trastuzumab + XELOX (HER2+ ToGA)', 'drugs': [{'drug': 'Trastuzumab', 'dose': '8mg/kg loading, 6mg/kg sub', 'diluent': '250mL NS', 'route': 'IV', 'duration': '90 min (1st), 30-60 min'}, {'drug': 'Oxaliplatin', 'dose': '130 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Capecitabine', 'dose': '1000 mg/m² BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D14'}], 'freq': 'Q3W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'Not routine', 'notes': 'HER2 IHC3+ or IHC2+/FISH+. HFS management for Capecitabine.', 'monitoring': 'ECHO before and every 3 cycles.', 'additional_nursing': ''},
        {'tumour': 'Gastric / GEJ', 'name': 'Ramucirumab + Paclitaxel (2nd line)', 'drugs': [{'drug': 'Ramucirumab', 'dose': '8mg/kg', 'diluent': '250mL NS', 'route': 'IV', 'duration': '60 min'}, {'drug': 'Paclitaxel', 'dose': '80 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '60 min'}], 'freq': 'Ramucirumab D1+D15, Paclitaxel D1+D8+D15 Q4W', 'prehydr': 'Premedicate: Dexamethasone 10mg IV + Chlorphenamine 10mg IV + Ranitidine 50mg IV (Paclitaxel HSR)', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'As needed', 'notes': 'Peripheral neuropathy accumulates with Paclitaxel. Hold if Grade 2+ neuropathy until recovery.', 'monitoring': 'BP monitoring (Ramucirumab).', 'additional_nursing': ''},
        {'tumour': 'Hepatocellular (HCC)', 'name': 'Atezolizumab + Bevacizumab (IMbrave150, 1st line)', 'drugs': [{'drug': 'Atezolizumab', 'dose': '1200mg flat', 'diluent': '250mL NS', 'route': 'IV', 'duration': '60 min (1st), 30 min'}, {'drug': 'Bevacizumab', 'dose': '15mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90 min (1st), 60 min, 30 min'}], 'freq': 'Q3W; continue until progression', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Upper GI endoscopy within 6 months (variceal bleeding risk with Bevacizumab). Child-Pugh A only.', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Hepatocellular (HCC)', 'name': 'Nivolumab + Ipilimumab (2nd line)', 'drugs': [{'drug': 'Nivolumab', 'dose': '1mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Ipilimumab', 'dose': '3mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W x 4 cycles, then Nivolumab 240mg Q2W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'High irAE rate with this dosing. Liver toxicity particularly common in HCC (underlying cirrhosis). Child-Pugh B7 — use with caution.', 'monitoring': 'Close LFT monitoring.', 'additional_nursing': ''},
        {'tumour': 'Hepatocellular (HCC)', 'name': 'Sorafenib (Targeted therapy — oral)', 'drugs': [{'drug': 'Sorafenib', 'dose': '400mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Continuous daily; take on empty stomach', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Domperidone prn', 'gcsf': 'Not routine', 'notes': 'HFS: urea cream prophylaxis. Diarrhoea, hypertension, fatigue. Dose reduce to 400mg OD if G2 HFS. Avoid strong CYP3A4 inducers.', 'monitoring': 'LFT monitoring.', 'additional_nursing': ''},
        {'tumour': 'Pancreatic', 'name': 'FOLFIRINOX', 'drugs': [{'drug': 'Oxaliplatin', 'dose': '85 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Irinotecan', 'dose': '180 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '90 min'}, {'drug': 'Leucovorin', 'dose': '400 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': '5-FU bolus', 'dose': '400 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': '5-FU infusion', 'dose': '2400 mg/m²', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '46 hr pump'}], 'freq': 'Q2W', 'prehydr': 'Atropine 0.25mg SC pre-Irinotecan', 'posthydr': 'Flush', 'antiemetic': '5HT3 + NK1 + Dexamethasone (HEC — 3 drugs Irinotecan+Oxaliplatin)', 'gcsf': 'G-CSF D3-D8 prophylaxis (high febrile neutropenia risk)', 'notes': 'ECOG 0-1 only. Neuropathy accumulates. Modified FOLFIRINOX (no 5-FU bolus, Irinotecan 150mg/m²) for ECOG 0-1 borderline. Biliary stent before starting.', 'monitoring': '', 'additional_nursing': 'Delayed diarrhoea Irinotecan — Loperamide protocol.'},
        {'tumour': 'Pancreatic', 'name': 'Gemcitabine + Nab-Paclitaxel (1st line)', 'drugs': [{'drug': 'Nab-Paclitaxel', 'dose': '125 mg/m²', 'diluent': '20mL NS (reconstituted)', 'route': 'IV', 'duration': '30-40 min'}, {'drug': 'Gemcitabine', 'dose': '1000 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'D1+D8+D15 Q4W (3 weeks on, 1 week off)', 'prehydr': 'None (no Cremophor — no steroid premedication)', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV', 'gcsf': 'G-CSF D5-D10 if myelosuppressive', 'notes': 'No steroid premedication needed for Nab-paclitaxel. Hold D8/D15 if ANC <1.5 or Plt <100. Neuropathy — dose reduce Nab-paclitaxel for G2+.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Pancreatic', 'name': 'Gemcitabine monotherapy (palliative/frail)', 'drugs': [{'drug': 'Gemcitabine', 'dose': '1000 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min (infusion rate 10mg/m²/min)'}], 'freq': 'D1+D8+D15 Q4W', 'prehydr': 'None', 'posthydr': 'None', 'antiemetic': 'Ondansetron prn', 'gcsf': 'As needed', 'notes': 'Well-tolerated in elderly/frail. Flu-like symptoms common. LFTs may derange.', 'monitoring': 'Monitor FBC before each dose.', 'additional_nursing': ''},
        {'tumour': 'Bladder / Urothelial', 'name': 'Pembrolizumab + Enfortumab Vedotin (EV-302)', 'drugs': [{'drug': 'Enfortumab Vedotin', 'dose': '1.25 mg/kg', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'D1+D8 EV, Pembro D1 Q3W', 'prehydr': 'Premedicate: Diphenhydramine 25mg IV + Dexamethasone 8mg IV (EV peripheral neuropathy/skin reactions)', 'posthydr': 'Flush', 'antiemetic': 'Ondansetron prn', 'gcsf': 'Not routine', 'notes': 'Neuropathy. Hyperglycaemia. Do not use if uncontrolled DM. EV holds if G2+ neuropathy.', 'monitoring': 'Skin toxicity (rash, SJS risk) — monitor closely.', 'additional_nursing': ''},
        {'tumour': 'Bladder / Urothelial', 'name': 'Gemcitabine + Cisplatin (GC, 1st line cisplatin-eligible)', 'drugs': [{'drug': 'Gemcitabine', 'dose': '1000 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Cisplatin', 'dose': '70 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '2-4 hr'}], 'freq': 'Gemcitabine D1+D8, Cisplatin D1 Q3W x 4-6 cycles', 'prehydr': '2L NS + KCl 20mEq + MgSO4 1g over 2 hr pre-Cisplatin; 1L NS + KCl 20mEq post', 'posthydr': '1L NS over 2-4 hr. Mannitol 20% 100mL with Cisplatin', 'antiemetic': '5HT3 + NK1 + Dexamethasone (Cisplatin HEC)', 'gcsf': 'G-CSF D3-D10 if febrile neutropenia risk', 'notes': 'CrCl must be ≥60 for Cisplatin. Mg supplementation. ENT review if hearing loss.', 'monitoring': 'Audiometry baseline. Nephrotoxicity monitoring.', 'additional_nursing': ''},
        {'tumour': 'Bladder / Urothelial', 'name': 'Pembrolizumab monotherapy (cisplatin-ineligible, PDL1+)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W up to 35 cycles', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'CPS ≥10 required.', 'monitoring': 'irAE monitoring. Thyroid, adrenal, glucose monitoring Q3 cycles.', 'additional_nursing': ''},
        {'tumour': 'Renal Cell (RCC)', 'name': 'Pembrolizumab + Axitinib (KEYNOTE-426)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Axitinib', 'dose': '5mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous (hold 2 days pre/post Pembro)'}], 'freq': 'Pembro Q3W; Axitinib continuous OD', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Axitinib: hypertension (>90% incidence), fatigue, hand-foot. irAE + VEGFR toxicity overlap. Axitinib dose titrate up to 7mg/10mg if tolerated.', 'monitoring': 'BP monitoring. Hepatotoxicity monitoring.', 'additional_nursing': ''},
        {'tumour': 'Renal Cell (RCC)', 'name': 'Nivolumab + Cabozantinib (CheckMate-9ER)', 'drugs': [{'drug': 'Nivolumab', 'dose': '240mg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Cabozantinib', 'dose': '40mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Nivolumab Q2W; Cabozantinib continuous', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Cabozantinib: hypertension, HFS, diarrhoea. Do not take with food (2 hr before / 1 hr after meals). irAE + cabozantinib toxicity overlap.', 'monitoring': 'Thyroid monitoring.', 'additional_nursing': ''},
        {'tumour': 'Renal Cell (RCC)', 'name': 'Nivolumab + Ipilimumab (Intermediate/Poor risk)', 'drugs': [{'drug': 'Nivolumab', 'dose': '3mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Ipilimumab', 'dose': '1mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W x 4 doses (induction), then Nivolumab 480mg Q4W maintenance', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'IMDC intermediate/poor risk. High irAE rate: colitis, hepatitis, endocrinopathy.', 'monitoring': 'Close monitoring first 12 weeks.', 'additional_nursing': 'Steroid protocol for irAE management.'},
        {'tumour': 'Renal Cell (RCC)', 'name': 'Sunitinib (targeted, clear cell)', 'drugs': [{'drug': 'Sunitinib', 'dose': '50mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D28 (4 weeks on, 2 weeks off)'}], 'freq': '4/2 schedule Q6W', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Domperidone prn', 'gcsf': 'Not routine', 'notes': 'Hypertension — anti-hypertensives. HFS. 37.5mg continuous schedule alternative.', 'monitoring': 'Hypothyroidism common (check TFT Q3 cycles).', 'additional_nursing': 'Yellow skin discolouration (counsel patient).'},
        {'tumour': 'Ovarian', 'name': 'Carboplatin + Paclitaxel (1st line)', 'drugs': [{'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}, {'drug': 'Carboplatin', 'dose': 'AUC 5-6', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q3W x 6-8 cycles', 'prehydr': 'Premedicate: Dexamethasone 12mg IV + Chlorphenamine 10mg IV + Ranitidine 50mg IV (Paclitaxel HSR — 30 min before)', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone (Carboplatin MEC)', 'gcsf': 'G-CSF D3-D10 or pegfilgrastim D2', 'notes': 'Cumulative neuropathy — dose reduce/switch to Carboplatin-Caelyx at G2+.', 'monitoring': 'CA-125 monitoring.', 'additional_nursing': 'First infusion Paclitaxel: stay bedside 30 min, have epinephrine ready.'},
        {'tumour': 'Ovarian', 'name': 'Carboplatin + Paclitaxel + Bevacizumab (GOG-0218)', 'drugs': [{'drug': 'Bevacizumab', 'dose': '15mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90→60→30 min'}, {'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}, {'drug': 'Carboplatin', 'dose': 'AUC 6', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q3W; Bevacizumab starts Cycle 2, continues maintenance x 16 cycles', 'prehydr': 'Paclitaxel premedication as above', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF support', 'notes': 'Bowel perforation risk (hold if bowel obstruction symptoms). Wound healing: hold 4 weeks pre/post surgery.', 'monitoring': 'BP monitoring.', 'additional_nursing': ''},
        {'tumour': 'Ovarian', 'name': 'Niraparib maintenance (BRCA/HRD)', 'drugs': [{'drug': 'Niraparib', 'dose': '200mg or 300mg OD (weight-based)', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous maintenance'}], 'freq': 'Daily; 200mg if WT <77kg or Plt <150; 300mg otherwise', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Monitor FBC weekly x 4 weeks', 'notes': 'PARP inhibitor maintenance after platinum response. FBC weekly first month — thrombocytopenia, anaemia common. MDS/AML risk (rare). Fatigue, nausea.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Cervical', 'name': 'Pembrolizumab + Carboplatin + Paclitaxel ± Bevacizumab (KEYNOTE-826)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}, {'drug': 'Carboplatin', 'dose': 'AUC 5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': 'Bevacizumab (if applicable)', 'dose': '15mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90→30 min'}], 'freq': 'Q3W x 6 cycles (chemo), then Pembro Q3W maintenance', 'prehydr': 'Paclitaxel premedication', 'posthydr': '500mL NS', 'antiemetic': 'Standard MEC/HEC', 'gcsf': 'G-CSF support', 'notes': 'CPS ≥1 (PDL1). Bevacizumab: avoid if fistula risk (post-radiation), haemoptysis, uncontrolled hypertension.', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Cervical', 'name': 'Cisplatin concurrent with radical radiotherapy', 'drugs': [{'drug': 'Cisplatin', 'dose': '40 mg/m² (max 70mg)', 'diluent': '500mL NS', 'route': 'IV', 'duration': '1-2 hr'}], 'freq': 'Weekly x 5-6 cycles during external beam radiotherapy', 'prehydr': '1L NS + KCl 20mEq + MgSO4 1g over 2 hr pre; 1L NS post', 'posthydr': '1L NS over 2-4 hr', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone 8mg IV', 'gcsf': 'Not routine', 'notes': 'Radiosensitiser. CrCl ≥60 required. Weekly FBC. Acute diarrhoea/cystitis from radiation — manage supportively. Coordination with radiation oncology.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Head & Neck (HNSCC)', 'name': 'Pembrolizumab + Carboplatin + 5-FU (KEYNOTE-048)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Carboplatin', 'dose': 'AUC 5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': '5-FU', 'dose': '1000 mg/m²/day', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '96 hr (D1-D4) pump'}], 'freq': 'Q3W x 6 cycles (chemo), then Pembro maintenance Q3W', 'prehydr': '500mL NS pre-Carboplatin', 'posthydr': 'Flush after 5-FU', 'antiemetic': 'Ondansetron + Dexamethasone (MEC); monitor 5-FU mucositis', 'gcsf': 'G-CSF as needed', 'notes': 'CPS ≥1 or CPS ≥20 (stratify benefit).', 'monitoring': '', 'additional_nursing': 'Oral hygiene essential. Mucositis management protocol. 5-FU pump: patient/carer education.'},
        {'tumour': 'Head & Neck (HNSCC)', 'name': 'Cetuximab + Radiotherapy (Bonner, locally advanced)', 'drugs': [{'drug': 'Cetuximab', 'dose': '400mg/m² loading week 1, then 250mg/m² weekly x 7', 'diluent': '250mL NS', 'route': 'IV', 'duration': '120 min loading, 60 min sub'}], 'freq': 'Weekly during radiotherapy (7 weeks total)', 'prehydr': 'Antihistamine + steroid 30-60 min before (infusion reaction risk)', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Acneiform rash correlates with response. Hypomagnesaemia. Coordinate with radiation oncology.', 'monitoring': '', 'additional_nursing': 'Infusion reaction (grade 3-4): ~3%.'},
        {'tumour': 'Head & Neck (HNSCC)', 'name': 'Nivolumab monotherapy (2nd line)', 'drugs': [{'drug': 'Nivolumab', 'dose': '240mg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q2W or 480mg Q4W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Thyroid Q3 cycles.', 'monitoring': 'CheckMate-141. irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Oesophageal', 'name': 'Nivolumab + Ipilimumab (CheckMate-648, 1st line)', 'drugs': [{'drug': 'Nivolumab', 'dose': '3mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Ipilimumab', 'dose': '1mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W x 4 cycles, then Nivolumab 480mg Q4W', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'PDL1 CPS ≥10 or tumour PDL1 ≥1% (assay varies). High irAE burden.', 'monitoring': '', 'additional_nursing': 'irAE protocol active.'},
        {'tumour': 'Oesophageal', 'name': 'Pembrolizumab + Cisplatin + 5-FU (KEYNOTE-590)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Cisplatin', 'dose': '80 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '2-4 hr'}, {'drug': '5-FU', 'dose': '800 mg/m²/day', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '120 hr (D1-D5) pump'}], 'freq': 'Q3W x up to 6 cycles chemo, then Pembro maintenance', 'prehydr': 'Full Cisplatin hydration: 1L NS + KCl + MgSO4 x2 (pre and post)', 'posthydr': '1L NS post Cisplatin', 'antiemetic': '5HT3 + NK1 + Dexamethasone (Cisplatin HEC)', 'gcsf': 'G-CSF support', 'notes': 'CPS ≥10.', 'monitoring': 'Cisplatin nephrotoxicity monitoring. irAE monitoring.', 'additional_nursing': 'Mucositis from 5-FU pump — oral care.'},
        {'tumour': 'Lymphoma (DLBCL / NHL)', 'name': 'R-CHOP', 'drugs': [{'drug': 'Rituximab', 'dose': '375 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': 'Start 50mg/hr → titrate to 400mg/hr (1st); 100mg/hr → 400mg/hr (sub)'}, {'drug': 'Cyclophosphamide', 'dose': '750 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}, {'drug': 'Doxorubicin', 'dose': '50 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': '5-10 min'}, {'drug': 'Vincristine', 'dose': '1.4 mg/m² (max 2mg)', 'diluent': '50mL NS', 'route': 'IV', 'duration': '15 min (via fast-running drip — vesicant)'}, {'drug': 'Prednisolone', 'dose': '100mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D5'}], 'freq': 'Q3W x 6-8 cycles', 'prehydr': 'Premedicate before Rituximab: Paracetamol 1g PO + Chlorphenamine 10mg IV + (Dexamethasone 8mg IV if 1st cycle)', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone (MEC-HEC)', 'gcsf': 'G-CSF D4-D10 prophylaxis', 'notes': 'HBsAg screening before Rituximab (reactivation risk — start entecavir prophylaxis if positive). Tumour lysis risk — hydration, allopurinol.', 'monitoring': 'LVEF baseline and Q3 cycles (Doxorubicin).', 'additional_nursing': 'Vincristine vesicant: extravasation protocol.'},
        {'tumour': 'Lymphoma (DLBCL / NHL)', 'name': 'R-EPOCH (aggressive DLBCL)', 'drugs': [{'drug': 'Rituximab', 'dose': '375 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': 'Standard Rituximab infusion'}, {'drug': 'Etoposide', 'dose': '50 mg/m²/day', 'diluent': '1000mL NS (pump)', 'route': 'IV infusion', 'duration': '96 hr D1-D4 pump'}, {'drug': 'Prednisolone', 'dose': '60 mg/m² BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D5'}, {'drug': 'Vincristine', 'dose': '0.4 mg/m²/day', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '96 hr D1-D4 pump (no max cap)'}, {'drug': 'Cyclophosphamide', 'dose': 'Dose-adjusted', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr D5'}, {'drug': 'Doxorubicin', 'dose': '10 mg/m²/day', 'diludle': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '96 hr D1-D4 pump'}], 'freq': 'Q3W; dose adjust based on nadir ANC', 'prehydr': 'Rituximab premedication + full hydration', 'posthydr': 'None', 'antiemetic': '5HT3 + NK1 (Cyclophosphamide HEC)', 'gcsf': 'G-CSF D6 mandatory (dose-adjusted protocol)', 'notes': 'DA-EPOCH: dose escalate/de-escalate cyclophosphamide based on nadir. Pump management.', 'monitoring': '', 'additional_nursing': 'Specialised protocol — oncology pharmacy involvement essential.'},
        {'tumour': 'Hodgkin Lymphoma', 'name': 'ABVD', 'drugs': [{'drug': 'Doxorubicin', 'dose': '25 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push'}, {'drug': 'Bleomycin', 'dose': '10 units/m²', 'diluent': '100mL NS', 'route': 'IV', 'duration': '10 min'}, {'drug': 'Vinblastine', 'dose': '6 mg/m²', 'dilulet': '50mL NS', 'route': 'IV', 'duration': 'Push (vesicant)'}, {'drug': 'Dacarbazine', 'dose': '375 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '15-30 min (light-protect)'}], 'freq': 'D1+D15 Q4W (each treatment = 1 cycle = D1+D15)', 'prehydr': 'None', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone (Dacarbazine MEC)', 'gcsf': 'Not routine (bleomycin lung toxicity if G-CSF — avoid)', 'notes': 'DO NOT USE G-CSF (pulmonary toxicity with Bleomycin).', 'monitoring': 'Bleomycin lung: serial SpO2 and PFTs — stop if clinically significant decline. LVEF baseline.', 'additional_nursing': 'Vinblastine vesicant.'},
        {'tumour': 'Hodgkin Lymphoma', 'name': 'BEACOPPesc (Advanced stage)', 'drugs': [{'drug': 'Bleomycin', 'dose': '10 units/m²', 'diluent': '100mL NS', 'route': 'IV', 'duration': '10 min'}, {'drug': 'Etoposide', 'dose': '200 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '1 hr D1-D3'}, {'drug': 'Doxorubicin', 'dose': '35 mg/m²', 'diluent': '50mL NS', 'route': 'IV bolus', 'duration': 'Push D1'}, {'drug': 'Cyclophosphamide', 'dose': '1250 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '1-2 hr D1'}, {'drug': 'Vincristine', 'dose': '1.4 mg/m² (max 2mg)', 'diluent': '50mL NS', 'route': 'IV', 'duration': '15 min D8'}, {'drug': 'Procarbazine', 'dose': '100 mg/m²', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D7'}, {'drug': 'Prednisolone', 'dose': '40mg/m²', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D14'}], 'freq': 'Q3W x 6-8 cycles', 'prehydr': '1L NS + hydration (high dose Cyclophosphamide)', 'posthydr': '1L NS', 'antiemetic': '5HT3 + NK1 + Dexamethasone (HEC)', 'gcsf': 'G-CSF D9 onwards mandatory', 'notes': 'Do NOT use G-CSF D1-D8 (bleomycin). Procarbazine: food interactions (tyramine), alcohol interaction, MAOI-like.', 'monitoring': 'LVEF monitoring.', 'additional_nursing': 'Secondary malignancy risk with escalated protocol.'},
        {'tumour': 'Multiple Myeloma', 'name': 'VRd (Bortezomib + Lenalidomide + Dexamethasone)', 'drugs': [{'drug': 'Bortezomib', 'dose': '1.3 mg/m²', 'diluent': '2mL NS (SC)', 'route': 'SC', 'duration': 'SC injection D1,D8,D15,D22'}, {'drug': 'Lenalidomide', 'dose': '25mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D21'}, {'drug': 'Dexamethasone', 'dose': '20mg', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1,D2,D8,D9,D15,D16,D22,D23'}], 'freq': 'Q4W (28-day cycles)', 'prehydr': 'N/A (SC)', 'posthydr': 'N/A', 'antiemetic': 'Prn (low emetogenic risk)', 'gcsf': 'DVT prophylaxis — aspirin or LMWH (lenalidomide)', 'notes': 'SC Bortezomib preferred (less neuropathy). Lenalidomide: creatinine adjustment. VTE prophylaxis mandatory. Herpes zoster prophylaxis (acyclovir).', 'monitoring': 'Peripheral neuropathy monitoring — reduce or switch to weekly if G2+.', 'additional_nursing': ''},
        {'tumour': 'Multiple Myeloma', 'name': 'DRd (Daratumumab + Lenalidomide + Dexamethasone)', 'drugs': [{'drug': 'Daratumumab', 'dose': '16mg/kg', 'diluent': '500-1000mL NS (dose-dependent volume)', 'route': 'IV', 'duration': 'Cycle 1: over 7+ hr; subsequent: 3-4 hr (split-dose D1+D2 C1)'}, {'drug': 'Lenalidomide', 'dose': '25mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D21'}, {'drug': 'Dexamethasone', 'dose': '40mg (20mg pre-Dara infusion)', 'diluent': 'IV then oral', 'route': 'IV+PO', 'duration': 'Weekly'}], 'freq': 'Dara weekly cycles 1-2, Q2W cycles 3-6, Q4W thereafter', 'prehydr': 'Premedicate before Dara: Methylprednisolone 100mg IV + Paracetamol 1g + Cetirizine 10mg (1 hr before)', 'posthydr': 'Post-Dara: Methylprednisolone 20mg x 2 days (bronchospasm prevention)', 'antiemetic': 'Prn', 'gcsf': 'VTE prophylaxis mandatory', 'notes': 'SC Dara available (1800mg flat dose). Lenalidomide VTE prophylaxis. CD38 interference with blood bank tests — notify blood bank.', 'monitoring': '', 'additional_nursing': 'Infusion reactions in ~40% Cycle 1 — have resuscitation ready.'},
        {'tumour': 'Melanoma', 'name': 'Nivolumab + Ipilimumab (1st line, advanced)', 'drugs': [{'drug': 'Nivolumab', 'dose': '1mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Ipilimumab', 'dose': '3mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W x 4 doses (induction), then Nivolumab 480mg Q4W maintenance', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'Highest irAE rate of any ICI regimen (59% G3-4). High cure rate in responding patients. LFTs, TFTs, cortisol each cycle.', 'monitoring': 'CheckMate-067.', 'additional_nursing': 'Colitis most common — early steroid protocol.'},
        {'tumour': 'Melanoma', 'name': 'Pembrolizumab monotherapy (1st line)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W or 400mg Q6W; up to 2 years', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'KEYNOTE-006. Equivalent to Nivo+Ipi in some patients with lower toxicity. Vitiligo: associated with better response.', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Melanoma', 'name': 'Dabrafenib + Trametinib (BRAF V600E/K+)', 'drugs': [{'drug': 'Dabrafenib', 'dose': '150mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous (fasting: 1 hr before or 2 hr after food)'}, {'drug': 'Trametinib', 'dose': '2mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous (fasting: 1 hr before or 2 hr after food)'}], 'freq': 'Continuous; take on empty stomach', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'BRAF V600E/K testing mandatory. Pyrexia common (Dabrafenib) — Paracetamol, steroids, treatment breaks. Ophthalmology review.', 'monitoring': 'Cutaneous SCC monitoring monthly. QTc monitoring.', 'additional_nursing': ''},
        {'tumour': 'Sarcoma', 'name': 'Doxorubicin + Ifosfamide (AI)', 'drugs': [{'drug': 'Doxorubicin', 'dose': '75 mg/m² (or 25mg/m² D1-D3)', 'diluent': '50mL NS', 'route': 'IV bolus / infusion', 'duration': 'Push or 4hr infusion'}, {'drug': 'Ifosfamide', 'dose': '2500 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr D1-D3'}, {'drug': 'Mesna', 'dose': '60% Ifosfamide dose (in 3 divided doses)', 'diluent': '250mL NS', 'route': 'IV', 'duration': '15 min at 0hr, 4hr, 8hr post Ifosfamide'}], 'freq': 'Q3W x 6 cycles', 'prehydr': '2L NS over 4 hr pre-Ifosfamide; 1L NS post', 'posthydr': 'Continuous hydration during Ifosfamide', 'antiemetic': '5HT3 + NK1 + Dexamethasone (HEC)', 'gcsf': 'G-CSF D5-D10 mandatory', 'notes': 'Mesna mandatory for haemorrhagic cystitis prevention. Encephalopathy risk with Ifosfamide (methylene blue for treatment).', 'monitoring': 'Haematuria monitoring. LVEF monitoring (Doxorubicin).', 'additional_nursing': ''},
        {'tumour': 'Sarcoma', 'name': 'Gemcitabine + Docetaxel (GD, 2nd line)', 'drugs': [{'drug': 'Gemcitabine', 'dose': '900 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '90 min (fixed-dose rate 10mg/m²/min)'}, {'drug': 'Docetaxel', 'dose': '100 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr D8'}], 'freq': 'D1+D8 Q3W', 'prehydr': 'Dexamethasone 8mg BD D7-D9 (Docetaxel premedication)', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF D9-D14', 'notes': 'Effective in leiomyosarcoma. Fixed-dose rate Gemcitabine important for synergy. Hold D8 if ANC <1.5. Fluid retention (Docetaxel): dexamethasone pre-treatment essential.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Glioblastoma', 'name': 'Temozolomide + Radiotherapy (Stupp Protocol)', 'drugs': [{'drug': 'Temozolomide', 'dose': '75 mg/m² OD', 'diluent': 'Oral (concurrent)', 'route': 'PO', 'duration': 'Daily during 6 weeks RT, then 150mg/m² D1-D5 adjuvant (cycle 1), escalate to 200mg/m²'}], 'freq': 'Concurrent: daily x 42 days with RT; Adjuvant: 150-200mg/m² D1-D5 Q4W x 6 cycles', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Ondansetron 8mg BD during concurrent phase', 'gcsf': 'PCP prophylaxis: Cotrimoxazole 480mg OD during concurrent phase (lymphopenia risk)', 'notes': 'MGMT methylation predicts benefit. Concurrent with 60Gy radiotherapy. LFTs monthly. Anti-emetics during concurrent phase (take Temozolomide 1 hr before RT).', 'monitoring': 'Myelosuppression monitoring.', 'additional_nursing': ''},
        {'tumour': 'Prostate', 'name': 'Docetaxel + Prednisolone (mCRPC)', 'drugs': [{'drug': 'Docetaxel', 'dose': '75 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}, {'drug': 'Prednisolone', 'dose': '10mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Q3W x up to 10 cycles', 'prehydr': 'Dexamethasone 8mg IV 1 hr before, 12 hr before, 12 hr after (or 8mg BD D-1,D0,D1)', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF D3-D10 prophylaxis', 'notes': 'TAX327 regimen. Neuropathy, alopecia, nail toxicity. Fluid retention: dexamethasone premedication essential.', 'monitoring': 'PSA monitoring.', 'additional_nursing': ''},
        {'tumour': 'Prostate', 'name': 'Cabazitaxel + Prednisolone (2nd line)', 'drugs': [{'drug': 'Cabazitaxel', 'dose': '25 mg/m² (or 20mg/m² for tolerability)', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}, {'drug': 'Prednisolone', 'dose': '10mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Q3W x up to 10 cycles', 'prehydr': 'Premedicate: Dexamethasone 8mg IV + Ranitidine 50mg IV + Diphenhydramine 25mg IV', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF D3-D10 mandatory (high febrile neutropenia risk)', 'notes': 'Post-Docetaxel mCRPC. Higher myelotoxicity than Docetaxel. 20mg/m² less toxic with similar efficacy (PROSELICA).', 'monitoring': '', 'additional_nursing': 'Resuscitation facilities available.'},
        {'tumour': 'Cholangiocarcinoma', 'name': 'Gemcitabine + Cisplatin (ABC-02)', 'drugs': [{'drug': 'Gemcitabine', 'dose': '1000 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Cisplatin', 'dose': '25 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}], 'freq': 'D1+D8 Q3W x up to 8 cycles', 'prehydr': '500mL NS pre-Cisplatin; 500mL NS post', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron 8mg IV + Dexamethasone (MEC-HEC)', 'gcsf': 'As needed', 'notes': 'ABC-02 regimen. Lower Cisplatin dose (25mg/m²) vs other regimens.', 'monitoring': 'Biliary stent patent before starting — check LFTs. Audiometry baseline. Renal monitoring.', 'additional_nursing': ''},
        {'tumour': 'Cholangiocarcinoma', 'name': 'Durvalumab + Gemcitabine + Cisplatin (TOPAZ-1)', 'drugs': [{'drug': 'Durvalumab', 'dose': '1500mg flat', 'diluent': '250mL NS', 'route': 'IV', 'duration': '60 min'}, {'drug': 'Gemcitabine', 'dose': '1000 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Cisplatin', 'dose': '25 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}], 'freq': 'D1+D8 Q3W x 8 cycles, then Durvalumab maintenance 1500mg Q4W', 'prehydr': 'Cisplatin hydration as above', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'As needed', 'notes': 'TOPAZ-1 approval. Biliary stent patency essential.', 'monitoring': 'irAE monitoring.', 'additional_nursing': 'Durvalumab: infusion reaction — premedication as needed.'},
        {'tumour': 'Endometrial', 'name': 'Pembrolizumab + Carboplatin + Paclitaxel (RUBY)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}, {'drug': 'Carboplatin', 'dose': 'AUC 5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q3W x 6 cycles, then Pembro maintenance Q3W x up to 2 years', 'prehydr': 'Paclitaxel premedication', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF support', 'notes': 'RUBY trial. dMMR/MSI-H subgroup benefits most.', 'monitoring': 'irAE monitoring.', 'additional_nursing': 'Paclitaxel HSR protocol.'},
        {'tumour': 'Endometrial', 'name': 'Carboplatin + Paclitaxel (1st line)', 'drugs': [{'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}, {'drug': 'Carboplatin', 'dose': 'AUC 5-6', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q3W x 6-8 cycles', 'prehydr': 'Paclitaxel premedication: Dexamethasone 12mg IV + Chlorphenamine 10mg IV + Ranitidine 50mg IV', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF support', 'notes': 'GOG-209 standard. Neuropathy accumulates.', 'monitoring': 'CA-125 / imaging monitoring.', 'additional_nursing': ''},
        {'tumour': 'Thyroid', 'name': 'Lenvatinib (advanced thyroid)', 'drugs': [{'drug': 'Lenvatinib', 'dose': '24mg OD (DTC) or 18mg OD (MTC)', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Daily; dose reduce to 14mg → 10mg → 8mg for toxicity', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'SELECT trial (DTC). Hypertension, proteinuria, hand-foot, diarrhoea, fatigue. Urine protein monthly. Food effect: take consistently with or without food.', 'monitoring': 'BP monitoring D1, weekly x 4, monthly. QTc monitoring.', 'additional_nursing': ''},
        {'tumour': 'Thyroid', 'name': 'Sorafenib (radioiodine-refractory DTC)', 'drugs': [{'drug': 'Sorafenib', 'dose': '400mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous (on empty stomach)'}], 'freq': 'Continuous; dose reduce to 400mg OD or 400mg every other day for G3 toxicity', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'DECISION trial. HFS most common (urea cream prophylaxis). Hypertension. Avoid high-fat meals (reduces absorption by 29%).', 'monitoring': 'QTc monitoring.', 'additional_nursing': ''},
        {'tumour': 'Lung (NSCLC)', 'name': 'Durvalumab maintenance (Stage III, post-CRT)', 'drugs': [{'drug': 'Durvalumab', 'dose': '10mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '60 min'}], 'freq': 'Q2W x up to 12 months (PACIFIC)', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'PACIFIC trial. Start within 1-42 days post-CRT. No progression after CRT. Pneumonitis risk (overlap with radiation pneumonitis).', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Lung (NSCLC)', 'name': 'Pemetrexed maintenance (non-squamous)', 'drugs': [{'drug': 'Pemetrexed', 'dose': '500 mg/m²', 'diluent': '100mL NS', 'route': 'IV', 'duration': '10 min'}], 'freq': 'Q3W until progression', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Dexamethasone 4mg BD D1-D3', 'gcsf': 'Not routine', 'notes': 'Folic acid 400mcg OD + B12 1000mcg IM Q9W supplementation mandatory.', 'monitoring': 'Renal function monitoring (hold if CrCl <45).', 'additional_nursing': ''},
        {'tumour': 'Breast', 'name': 'Trastuzumab + Pertuzumab + Docetaxel (THP, HER2+)', 'drugs': [{'drug': 'Pertuzumab', 'dose': '840mg loading, 420mg sub', 'diluent': '250mL NS', 'route': 'IV', 'duration': '60 min loading, 30-60 min'}, {'drug': 'Trastuzumab', 'dose': '8mg/kg loading, 6mg/kg sub', 'diluent': '250mL NS', 'route': 'IV', 'duration': '90→30 min'}, {'drug': 'Docetaxel', 'dose': '75mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '1 hr'}], 'freq': 'Q3W x 6 cycles, then T+P maintenance (CLEOPATRA)', 'prehydr': 'Dexamethasone 8mg BD D-1,D0,D1 (Docetaxel)', 'posthydr': 'None', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF D3-D10', 'notes': 'Pertuzumab: diarrhoea management. Left HER2+ metastatic or neoadjuvant first choice.', 'monitoring': 'ECHO before and Q3 cycles.', 'additional_nursing': ''},
        {'tumour': 'Breast', 'name': 'CDK4/6i + Letrozole (HR+ HER2-, 1st line mBC)', 'drugs': [{'drug': 'Ribociclib (or Palbociclib)', 'dose': 'Ribociclib 600mg OD D1-D21 / Palbociclib 125mg D1-D21', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D21 Q4W'}, {'drug': 'Letrozole', 'dose': '2.5mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Ribociclib/Palbociclib D1-D21 Q4W; Letrozole continuous', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'FBC D14 Cycle 1', 'notes': 'Fatigue, nausea common. VTE awareness.', 'monitoring': 'Neutropenia nadir D15 — FBC monitoring. QTc monitoring (Ribociclib — baseline, D14, C2D1). Palbociclib: no QTc concern.', 'additional_nursing': ''},
        {'tumour': 'Breast', 'name': 'Olaparib (BRCA-mutated, HER2-)', 'drugs': [{'drug': 'Olaparib', 'dose': '300mg BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Continuous; 250mg BD if interacting drugs', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn (nausea common — take with food)', 'gcsf': 'FBC monitoring', 'notes': 'gBRCA1/2 or sBRCA mutation. Anaemia, nausea, fatigue. MDS/AML risk (long-term). Avoid CYP3A4 inhibitors (itraconazole). Pneumonitis (rare).', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Ovarian', 'name': 'Bevacizumab + Carboplatin + Paclitaxel (ICON7)', 'drugs': [{'drug': 'Bevacizumab', 'dose': '7.5mg/kg', 'diluent': '100mL NS', 'route': 'IV', 'duration': '90→60→30 min'}, {'drug': 'Paclitaxel', 'dose': '175 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '3 hr'}, {'drug': 'Carboplatin', 'dose': 'AUC 5-6', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'Q3W x 6 cycles, then Bevacizumab maintenance Q3W x 12 cycles', 'prehydr': 'Paclitaxel premedication', 'posthydr': '500mL NS', 'antiemetic': 'Standard', 'gcsf': 'G-CSF support', 'notes': 'ICON7/GOG-0218. Bevacizumab from Cycle 1 in ICON7 (different to GOG). Wound healing: hold perioperatively.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Bladder / Urothelial', 'name': 'Carboplatin + Gemcitabine (cisplatin-ineligible)', 'drugs': [{'drug': 'Gemcitabine', 'dose': '1000 mg/m²', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30 min'}, {'drug': 'Carboplatin', 'dose': 'AUC 4.5-5', 'diluent': '250mL NS', 'route': 'IV', 'duration': '30-60 min'}], 'freq': 'D1+D8 Q3W x 4-6 cycles', 'prehydr': '500mL NS', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'As needed', 'notes': 'GCa regimen for cisplatin-ineligible (CrCl 30-60, ECOG 2, cardiac impairment). Less nephrotoxic. Maintenance Avelumab after stable/CR/PR.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Colorectal', 'name': 'Regorafenib (3rd line, mCRC)', 'drugs': [{'drug': 'Regorafenib', 'dose': '160mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D21 Q4W (low dose start: 80mg → 120mg → 160mg)'}], 'freq': 'D1-D21 Q4W; dose escalate from 80mg', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'CORRECT/CONCUR. Low dose start (80mg) then titrate reduces toxicity. HFS, fatigue, hypertension, hepatotoxicity (LFT weekly first 2 cycles). Take with low-fat breakfast.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Colorectal', 'name': 'TAS-102 (Trifluridine/Tipiracil, 3rd line)', 'drugs': [{'drug': 'TAS-102 (Lonsurf)', 'dose': '35 mg/m² BD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'D1-D5 + D8-D12 Q4W'}], 'freq': 'D1-D5 and D8-D12 per 28-day cycle', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn (low emetogenic)', 'gcsf': 'G-CSF if febrile neutropenia', 'notes': 'RECOURSE trial. Myelosuppression: FBC before D8 (hold if ANC <0.5 or Plt <50). Take within 1 hour after meals. GI tolerability better than 5-FU.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Head & Neck (HNSCC)', 'name': 'Pembrolizumab monotherapy (recurrent/metastatic, CPS≥1)', 'drugs': [{'drug': 'Pembrolizumab', 'dose': '200mg flat', 'diluent': '100mL NS', 'route': 'IV', 'duration': '30 min'}], 'freq': 'Q3W up to 35 cycles', 'prehydr': 'None', 'posthydr': 'Flush', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'KEYNOTE-048 (CPS≥1 or CPS≥20 for monotherapy). Thyroid Q3 cycles. Consider for PDL1 high patients.', 'monitoring': 'irAE monitoring.', 'additional_nursing': ''},
        {'tumour': 'Pancreatic', 'name': 'mFOLFIRINOX (modified, adjuvant)', 'drugs': [{'drug': 'Oxaliplatin', 'dose': '85 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': 'Irinotecan', 'dose': '150 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '90 min'}, {'drug': 'Leucovorin', 'dose': '400 mg/m²', 'diluent': '250mL D5W', 'route': 'IV', 'duration': '2 hr'}, {'drug': '5-FU infusion', 'dose': '2400 mg/m²', 'diluent': '500mL NS (pump)', 'route': 'IV infusion', 'duration': '46 hr pump'}], 'freq': 'Q2W x 12 cycles (6 months adjuvant)', 'prehydr': 'Atropine 0.25mg SC pre-Irinotecan', 'posthydr': 'Flush', 'antiemetic': '5HT3 + NK1 + Dexamethasone', 'gcsf': 'G-CSF D3-D8', 'notes': 'PRODIGE24 trial (adjuvant). No 5-FU bolus (modified). Start 3-12 weeks post-resection. ECOG 0-1 only.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Renal Cell (RCC)', 'name': 'Everolimus (2nd line, targeted)', 'drugs': [{'drug': 'Everolimus', 'dose': '10mg OD', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Daily; dose reduce to 5mg if G2+ toxicity', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'mTOR inhibitor. Pneumonitis (non-infectious) — steroid dose reduce. Stomatitis: dexamethasone mouthwash. Hyperglycaemia, hyperlipidaemia. PCP prophylaxis if on steroids.', 'monitoring': '', 'additional_nursing': ''},
        {'tumour': 'Multiple Myeloma', 'name': 'Bortezomib + Cyclophosphamide + Dexamethasone (VCd)', 'drugs': [{'drug': 'Bortezomib', 'dose': '1.3 mg/m²', 'diluent': '2mL NS SC', 'route': 'SC', 'duration': 'D1,D8,D15,D22'}, {'drug': 'Cyclophosphamide', 'dose': '500mg', 'diluent': 'Oral (or IV)', 'route': 'PO', 'duration': 'D1,D8,D15'}, {'drug': 'Dexamethasone', 'dose': '40mg', 'diluent': 'Oral/IV', 'route': 'PO', 'duration': 'D1,D8,D15,D22'}], 'freq': 'Q4W x 4-6 cycles (induction)', 'prehydr': 'N/A (SC Bortezomib)', 'posthydr': 'N/A', 'antiemetic': 'Ondansetron prn', 'gcsf': 'VTE prophylaxis; Acyclovir prophylaxis', 'notes': 'Induction pre-ASCT. SC Bortezomib preferred (less neuropathy). Hold Cyclophosphamide if Plt <75.', 'monitoring': 'Dexamethasone: gastric protection, glucose monitoring.', 'additional_nursing': ''},
        {'tumour': 'Sarcoma', 'name': 'Trabectedin (L-sarcoma, 2nd line)', 'drugs': [{'drug': 'Trabectedin', 'dose': '1.5 mg/m²', 'diluent': '500mL NS', 'route': 'IV central', 'duration': '24 hr continuous infusion (CENTRAL LINE ONLY)'}], 'freq': 'Q3W via central venous access', 'prehydr': 'Dexamethasone 20mg IV before infusion (hepatoprotection)', 'posthydr': 'None', 'antiemetic': '5HT3 + Dexamethasone', 'gcsf': 'G-CSF if neutropenia; not day of infusion', 'notes': 'Liposarcoma/Leiomyosarcoma. LFTs — transaminase elevation common (usually reversible). Weekly FBC.', 'monitoring': 'CK monitoring (rhabdomyolysis rare).', 'additional_nursing': 'Central line mandatory (vesicant).'},
        {'tumour': 'Hepatocellular (HCC)', 'name': 'Lenvatinib (1st line alternative to Sorafenib)', 'drugs': [{'drug': 'Lenvatinib', 'dose': '12mg OD (BW≥60kg) or 8mg OD (BW<60kg)', 'diluent': 'Oral', 'route': 'PO', 'duration': 'Continuous'}], 'freq': 'Daily; dose reduce to 8mg → 4mg for toxicity', 'prehydr': 'N/A', 'posthydr': 'N/A', 'antiemetic': 'Prn', 'gcsf': 'Not routine', 'notes': 'REFLECT non-inferiority vs Sorafenib. Proteinuria (urine dipstick monthly). Hypothyroidism. Fatigue. Avoid if main portal vein involvement (≥50%).', 'monitoring': 'BP monitoring weekly first month.', 'additional_nursing': ''},
        {'tumour': 'Lymphoma (DLBCL / NHL)', 'name': 'Bendamustine + Rituximab (B-R, indolent NHL)', 'drugs': [{'drug': 'Rituximab', 'dose': '375 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': 'Standard Rituximab infusion'}, {'drug': 'Bendamustine', 'dose': '90 mg/m²', 'diluent': '500mL NS', 'route': 'IV', 'duration': '30-60 min D1+D2'}], 'freq': 'Q4W x 6 cycles', 'prehydr': 'Rituximab premedication; 500mL NS before Bendamustine', 'posthydr': '500mL NS', 'antiemetic': 'Ondansetron + Dexamethasone', 'gcsf': 'G-CSF as needed', 'notes': 'STiL/BRIGHT trials. Less myelosuppression than R-CHOP. Nausea D1-D2 predictable. HBV reactivation with Rituximab.', 'monitoring': '', 'additional_nursing': 'Infusion reactions D1 (Bendamustine — slower rate).'},
    ],
}


@receiver(post_migrate)
def seed_all_master_tables(sender, **kwargs):
    if sender.name != "master":
        return
    all_seed_data = {**MASTER_SEED_DATA, **FOLLOWUP_SEED_DATA}
    for model_label, entries in all_seed_data.items():
        try:
            model = apps.get_model(model_label)
            for code, label in entries:
                model.objects.get_or_create(code=code, defaults={"label": label})
        except Exception:
            pass


# =============================================================================
# ABSTRACT BASE FOR ALL LOOKUP TABLES
# =============================================================================


class FollowupLookupBase(models.Model):
    """Abstract base for all follow-up lookup / reference tables."""

    code = models.CharField(max_length=100, unique=True)
    label = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        abstract = True
        ordering = ["sort_order", "label"]

    def __str__(self):
        return self.label


# =============================================================================
# FOLLOWUP LOOKUP TABLES
# =============================================================================


class MethodOfFollowup(FollowupLookupBase):
    """Method of follow-up options."""

    class Meta(FollowupLookupBase.Meta):
        db_table = "lookup_method_of_followup"
        verbose_name = "Method of Follow-up"
        verbose_name_plural = "Methods of Follow-up"


class VitalStatus(FollowupLookupBase):
    """Vital status options (Alive/Dead/Unknown)."""

    class Meta(FollowupLookupBase.Meta):
        db_table = "lookup_vital_status"
        verbose_name = "Vital Status"
        verbose_name_plural = "Vital Statuses"


class DiseaseStatus(FollowupLookupBase):
    """Disease status options."""
    
    category = models.CharField(max_length=50, blank=True, null=True)

    class Meta(FollowupLookupBase.Meta):
        db_table = "lookup_disease_status"
        verbose_name = "Disease Status"
        verbose_name_plural = "Disease Statuses"

class Treatment(FollowupLookupBase):
    """Treatment options."""
    class Meta(FollowupLookupBase.Meta):
        db_table = "lookup_treatment"
        verbose_name = "Treatment"
        verbose_name_plural = "Treatments"


class TreatmentType(FollowupLookupBase):
    """Treatment type options (Allopathic/Non-Allopathic/Both)."""

    class Meta(FollowupLookupBase.Meta):
        db_table = "lookup_treatment_type"
        verbose_name = "Treatment Type"
        verbose_name_plural = "Treatment Types"


class PlaceOfDeath(FollowupLookupBase):
    """Place of death options."""

    class Meta(FollowupLookupBase.Meta):
        db_table = "lookup_place_of_death"
        verbose_name = "Place of Death"
        verbose_name_plural = "Places of Death"


class SourceOfInformation(FollowupLookupBase):
    """Source of information on death."""

    class Meta(FollowupLookupBase.Meta):
        db_table = "lookup_source_of_information"
        verbose_name = "Source of Information"
        verbose_name_plural = "Sources of Information"


class CauseOfDeathInfo(FollowupLookupBase):
    """Cause of death information (MCCD categories)."""

    class Meta(FollowupLookupBase.Meta):
        db_table = "lookup_cause_of_death_info"
        verbose_name = "Cause of Death Information"
        verbose_name_plural = "Cause of Death Information"


class FollowupVisitType(FollowupLookupBase):
    class Meta(FollowupLookupBase.Meta):
        db_table = "mst_followup_visit"
        verbose_name = "Follow-up Visit Type"
        verbose_name_plural = "Follow-up Visit Types"


class FollowupResponseCriteria(FollowupLookupBase):
    class Meta(FollowupLookupBase.Meta):
        db_table = "mst_followup_response_criteria"
        verbose_name = "Follow-up Response Criteria"
        verbose_name_plural = "Follow-up Response Criteria"


class FollowupResponseAssessment(FollowupLookupBase):
    class Meta(FollowupLookupBase.Meta):
        db_table = "mst_followup_response_assessment"
        verbose_name = "Follow-up Response Assessment"
        verbose_name_plural = "Follow-up Response Assessments"


class FollowupBestOverallResponse(FollowupLookupBase):
    class Meta(FollowupLookupBase.Meta):
        db_table = "mst_followup_best_overall_response"
        verbose_name = "Follow-up Best Overall Response"
        verbose_name_plural = "Follow-up Best Overall Responses"


class FollowupDiseaseEventType(FollowupLookupBase):
    class Meta(FollowupLookupBase.Meta):
        db_table = "mst_followup_disease_event"
        verbose_name = "Follow-up Disease Event Type"
        verbose_name_plural = "Follow-up Disease Event Types"


class FollowupScanType(FollowupLookupBase):
    class Meta(FollowupLookupBase.Meta):
        db_table = "mst_followup_scan_type"
        verbose_name = "Follow-up Scan Type"
        verbose_name_plural = "Follow-up Scan Types"


class FollowupIraeToxicity(FollowupLookupBase):
    class Meta(FollowupLookupBase.Meta):
        db_table = "mst_followup_irae_toxicity"
        verbose_name = "Follow-up ICI-Related Toxicity"
        verbose_name_plural = "Follow-up ICI-Related Toxicities"


class FollowupChemoToxicity(FollowupLookupBase):
    class Meta(FollowupLookupBase.Meta):
        db_table = "mst_followup_chemo_toxicity"
        verbose_name = "Follow-up Chemo Toxicity"
        verbose_name_plural = "Follow-up Chemo Toxicities"


class FollowupNextPlan(FollowupLookupBase):
    class Meta(FollowupLookupBase.Meta):
        db_table = "mst_followup_next_plan"
        verbose_name = "Follow-up Next Plan"
        verbose_name_plural = "Follow-up Next Plans"

