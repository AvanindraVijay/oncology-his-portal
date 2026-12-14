from django.core.management.base import BaseCommand
from day_care.models import Unit, Route


class Command(BaseCommand):
    help = 'Seed initial Unit and Route master data for Day Care module'

    def handle(self, *args, **options):
        # Define unit data - Based on actual dropdown options
        units_data = [
            {'name': 'Vial', 'code': 'VIAL', 'description': 'Standard vial container'},
            {'name': 'Ampoule', 'code': 'AMP', 'description': 'Sealed glass ampoule'},
            {'name': 'Infusion Bag', 'code': 'INF_BAG', 'description': 'IV infusion bag'},
            {'name': 'Tablet', 'code': 'TAB', 'description': 'Oral tablet'},
            {'name': 'Capsule', 'code': 'CAP', 'description': 'Capsule medication'},
            {'name': 'Syringe', 'code': 'SYR', 'description': 'Pre-filled syringe'},
            {'name': 'Unit', 'code': 'UNIT', 'description': 'International units'},
            {'name': 'mL', 'code': 'ML', 'description': 'Milliliters'},
            {'name': 'mg', 'code': 'MG', 'description': 'Milligrams'},
            {'name': 'Other', 'code': 'OTHER', 'description': 'Other unit type'},
        ]

        # Define route data - Based on actual dropdown options
        routes_data = [
            {'name': 'IV', 'code': 'IV', 'description': 'Intravenous'},
            {'name': 'IV Infusion', 'code': 'IV_INF', 'description': 'Intravenous infusion'},
            {'name': 'IV Push', 'code': 'IV_PUSH', 'description': 'Intravenous push injection'},
            {'name': 'SC', 'code': 'SC', 'description': 'Subcutaneous'},
            {'name': 'IM', 'code': 'IM', 'description': 'Intramuscular'},
            {'name': 'PO', 'code': 'PO', 'description': 'Oral (Per Os)'},
            {'name': 'SL', 'code': 'SL', 'description': 'Sublingual'},
            {'name': 'Topical', 'code': 'TOPI', 'description': 'Applied topically to skin'},
            {'name': 'Intrathecal', 'code': 'IT', 'description': 'Into the spinal canal'},
            {'name': 'Other', 'code': 'OTHER', 'description': 'Other route'},
        ]

        # Create units
        created_units = 0
        for unit_data in units_data:
            unit, created = Unit.objects.get_or_create(
                name=unit_data['name'],
                defaults={'code': unit_data['code'], 'is_active': True}
            )
            if created:
                created_units += 1
                self.stdout.write(self.style.SUCCESS(f'✓ Created Unit: {unit_data["name"]}'))
            else:
                self.stdout.write(f'- Unit already exists: {unit_data["name"]}')

        # Create routes
        created_routes = 0
        for route_data in routes_data:
            route, created = Route.objects.get_or_create(
                name=route_data['name'],
                defaults={'code': route_data['code'], 'is_active': True}
            )
            if created:
                created_routes += 1
                self.stdout.write(self.style.SUCCESS(f'✓ Created Route: {route_data["name"]}'))
            else:
                self.stdout.write(f'- Route already exists: {route_data["name"]}')

        self.stdout.write(self.style.SUCCESS(f'\n✓ Seeding complete!'))
        self.stdout.write(f'  Units created: {created_units}/{len(units_data)}')
        self.stdout.write(f'  Routes created: {created_routes}/{len(routes_data)}')
