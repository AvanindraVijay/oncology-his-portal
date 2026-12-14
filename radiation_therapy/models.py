from django.db import models
from django.conf import settings
from core_from.models import PatientCoreForm  # adjust import path if needed


PROTOCOL_CHOICES = [
    ('definitive', 'Definitive'),
    ('palliative',  'Palliative'),
    ('neo_adj',     'Neo Adj'),
    ('adj',         'Adj'),
    ('re_rt',       'Re-RT'),
]

BRACHYTHERAPY_TYPE_CHOICES = [
    ('intracavitary', 'Intracavitary'),
    ('intra_luminal', 'Intra Luminal'),
    ('interstitial',  'Interstitial'),
    ('surface_mould', 'Surface Mould'),
    ('vault',         'Vault'),
]

CONCURRENT_CHEMO_CHOICES = [
    ('yes', 'Yes'), 
    ('no', 'No')
]


class RadiationTherapy(models.Model):
    """
    Master record for a single course of Radiation Therapy for a patient.
    One patient can have many RT records (ForeignKey).
    """

    # ── Linkage ──────────────────────────────────────────────────────────────
    patient = models.ForeignKey(
        PatientCoreForm,
        on_delete=models.CASCADE,
        related_name='radiation_therapy_records',
    )
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='rt_submissions',
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    # ── Section 1 : Core Therapy Parameters ──────────────────────────────────
    rt_number   = models.CharField(max_length=100, verbose_name="RT Number")
    protocol    = models.CharField(max_length=20, choices=PROTOCOL_CHOICES, verbose_name="Protocol")

    # Concurrent chemo: blank string or "No" → no chemo; anything else → chemo name
    concurrent_chemo = models.CharField(
        max_length=255, blank=True, 
        choices = CONCURRENT_CHEMO_CHOICES,
        verbose_name="Concurrent Chemo Protocol",
        help_text="Leave blank if no concurrent chemo."
    )

    energy    = models.CharField(max_length=100, verbose_name="Energy (e.g. 6 MV, Cobalt-60)")
    technique = models.CharField(max_length=100, verbose_name="Technique (e.g. 3DCRT, IMRT, VMAT)")

    # ── Section 2 : Treatment Dates & Dose Schedule ──────────────────────────
    treatment_start_date = models.DateField(verbose_name="Treatment Start Date")
    treatment_end_date   = models.DateField(verbose_name="Treatment End Date")

    total_dose     = models.CharField(max_length=50, verbose_name="Total Dose (Gy)")
    fractions      = models.PositiveIntegerField(verbose_name="Number of Fractions")
    fraction_size  = models.CharField(max_length=50, verbose_name="Fraction Size (Gy)")
    immobilization_used = models.CharField(
        max_length=255,
        verbose_name="Immobilization Used",
        help_text="e.g. Thermoplastic Mask, Vac-Lok, Breast Board",
    )

    # ── Section 3 : Prescription Details — Target Volumes ────────────────────
    # Fixed rows from the template (GTV / CTV / PTV).
    # OARs are stored in the related RTOrganAtRisk model below.
    prescription_gtv = models.CharField(max_length=50, blank=True, default='', verbose_name="GTV Prescribed Dose")
    prescription_ctv = models.CharField(max_length=50, blank=True, default='', verbose_name="CTV Prescribed Dose")
    prescription_ptv = models.CharField(max_length=50, blank=True, default='', verbose_name="PTV Prescribed Dose")

    # ── Section 5 : Brachytherapy ─────────────────────────────────────────────
    brachytherapy_type = models.CharField(
        max_length=20,
        choices=BRACHYTHERAPY_TYPE_CHOICES,
        blank=True, default='',
        verbose_name="Type of Brachytherapy",
        help_text="Leave blank if no brachytherapy planned/given.",
    )

    # ── Section 6 : Follow Up ─────────────────────────────────────────────────
    follow_up_date  = models.DateField(verbose_name="Follow Up Date")
    follow_up_notes = models.TextField(
        verbose_name="Follow Up Notes",
        help_text="Clinical response, toxicity resolution, imaging findings, etc.",
    )

    class Meta:
        ordering = ['-submitted_at']
        verbose_name         = "Radiation Therapy Record"
        verbose_name_plural  = "Radiation Therapy Records"

    def __str__(self):
        return f"RT#{self.rt_number} — {self.patient} ({self.get_protocol_display()})"

    @property
    def has_concurrent_chemo(self):
        return bool(self.concurrent_chemo and self.concurrent_chemo.strip())

    @property
    def has_brachytherapy(self):
        return bool(self.brachytherapy_type)


# ─────────────────────────────────────────────────────────────────────────────
class RTOrganAtRisk(models.Model):
    """
    One row in the prescription table for each dynamic OAR entry.
    The fixed rows (GTV/CTV/PTV) live on RadiationTherapy itself.
    """
    radiation_therapy = models.ForeignKey(
        RadiationTherapy,
        on_delete=models.CASCADE,
        related_name='oar_entries',
    )
    oar_name = models.CharField(max_length=150, verbose_name="Organ at Risk (OAR)")
    oar_dose = models.CharField(max_length=100, verbose_name="Prescribed Dose Constraint")

    class Meta:
        verbose_name        = "OAR Prescription Entry"
        verbose_name_plural = "OAR Prescription Entries"

    def __str__(self):
        return f"{self.oar_name}: {self.oar_dose}"


# ─────────────────────────────────────────────────────────────────────────────
class RTWeeklyToxicity(models.Model):
    """
    One row per week (1–8) of toxicity assessment per RT course.
    """
    WEEK_CHOICES = [(i, f"Week {i}") for i in range(1, 9)]

    radiation_therapy = models.ForeignKey(
        RadiationTherapy,
        on_delete=models.CASCADE,
        related_name='weekly_toxicities',
    )
    week_number = models.PositiveSmallIntegerField(
        choices=WEEK_CHOICES,
        verbose_name="Week Number",
    )
    toxicity_notes = models.TextField(
        blank=True, default='',
        verbose_name="Toxicity Notes",
        help_text="RTOG/CTCAE criteria — skin, mucosa, blood counts, dysphagia, etc.",
    )

    class Meta:
        ordering            = ['week_number']
        unique_together     = ('radiation_therapy', 'week_number')
        verbose_name        = "Weekly Toxicity Assessment"
        verbose_name_plural = "Weekly Toxicity Assessments"

    def __str__(self):
        return f"Week {self.week_number} toxicity — RT#{self.radiation_therapy.rt_number}"


# ─────────────────────────────────────────────────────────────────────────────
class RTBrachytherapyFraction(models.Model):
    """
    One row per brachytherapy fraction entry in the dynamic fractions table.
    """
    radiation_therapy = models.ForeignKey(
        RadiationTherapy,
        on_delete=models.CASCADE,
        related_name='brachytherapy_fractions',
    )
    fraction_date         = models.DateField(verbose_name="Fraction Date")
    fraction_number       = models.PositiveSmallIntegerField(verbose_name="Fraction Number")
    fraction_dose         = models.CharField(max_length=50,  verbose_name="ICBT/Fraction Dose (Gy)")
    prescription_details  = models.CharField(
        max_length=255,
        verbose_name="Prescription Details",
        help_text="e.g. Point A: 7 Gy, HR-CTV D90, Bladder < 4.5 Gy",
    )

    class Meta:
        ordering            = ['fraction_number']
        verbose_name        = "Brachytherapy Fraction"
        verbose_name_plural = "Brachytherapy Fractions"

    def __str__(self):
        return f"Fraction {self.fraction_number} ({self.fraction_date}) — {self.fraction_dose}"