from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db.utils import ProgrammingError
from dashboard.models import PatientCoreForm
from chemo_chart.models import ChemoChartDrug, ChemoChartMaster
from master.models import ChemoLoadProtocol


class Command(BaseCommand):
    help = "Seed chemo chart data into the database"

    def handle(self, *args, **kwargs):
        try:
            User = get_user_model()

            user, _ = User.objects.get_or_create(
                username="testuser", defaults={"email": "test@example.com"}
            )
            user.set_password("testpass123")
            user.save()

            patient, _ = PatientCoreForm.objects.get_or_create(
                submitted_by=user,
                first_name="Test",
                last_name="Patient",
            )

            protocol, _ = ChemoLoadProtocol.objects.update_or_create(
                code="paclitaxel_pertuzumab",
                defaults={
                    "label": "Paclitaxel + Pertuzumab",
                    "tumour_label": "Breast",
                    "frequency": "Q3W",
                    "pre_hydration": "500mL NS over 1 hr before treatment",
                    "post_hydration": "500mL NS over 1 hr after treatment",
                    "antiemetic_protocol": "Ondansetron 8mg IV + Dexamethasone 8mg IV",
                    "gcsf": "Consider G-CSF if ANC <1.0",
                    "monitoring": "Monitor CBC before each cycle",
                    "additional_nursing": "Observe for infusion reactions",
                    "drug_schedule": [
                        {"drug": "Paclitaxel", "dose": "80mg/m²", "diluent": "500mL NS", "route": "IV", "duration": "3 hr"},
                        {"drug": "Pertuzumab", "dose": "840mg loading", "diluent": "250mL NS", "route": "IV", "duration": "60 min"},
                    ],
                },
            )

            chart, _ = ChemoChartMaster.objects.get_or_create(
                patient=patient,
                protocol_tumour=protocol.tumour_label,
                protocol_name=protocol,
                defaults={
                    "administration_date": "2025-01-01",
                    "pre_hydration": protocol.pre_hydration,
                    "post_hydration": protocol.post_hydration,
                    "antiemetic_protocol": protocol.antiemetic_protocol,
                    "gcsf": protocol.gcsf,
                    "monitoring": protocol.monitoring,
                    "additional_nursing": protocol.additional_nursing,
                },
            )

            drug, created = ChemoChartDrug.objects.get_or_create(
                chemo_chart=chart,
                row_index=0,
                defaults={
                    "name": "Drug A",
                    "dose_m2": "100mg/m2",
                    "calculated_dose": "150mg",
                    "diluent": "NS 250mL",
                    "admin": "IV",
                    "freq": "30 mins",
                },
            )

            self.stdout.write(
                self.style.SUCCESS(f'{"Created" if created else "Already exists"}: {drug}')
            )
        except ProgrammingError:
            self.stderr.write(self.style.ERROR(
                "Database tables are missing. Run `python manage.py migrate` first, then retry `python manage.py seed_chemo`."
            ))
            raise SystemExit(1)
