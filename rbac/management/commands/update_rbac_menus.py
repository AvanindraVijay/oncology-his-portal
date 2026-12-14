from django.core.management.base import BaseCommand
from django.db import connection
from tenants.models import Client
from rbac.models import ensure_default_rbac_data, ScreenMaster, SubModuleMaster

class Command(BaseCommand):
    help = 'Update RBAC Menus and clean up old ones'

    def handle(self, *args, **kwargs):
        for tenant in Client.objects.exclude(schema_name='public').order_by('schema_name'):
            connection.set_tenant(tenant)

            # Delete old screens that were replaced
            ScreenMaster.objects.filter(screen_name='Dashboard', module__module='Main Menu').delete()
            
            # We need to delete the invalid Day Care screen that had no submodule
            ScreenMaster.objects.filter(screen_name='day_care:drug_administration', module__module='Treatments').delete()
            ScreenMaster.objects.filter(screen_name='Day Care', module__module='Treatments', sub_module__isnull=True).delete()
            
            # Delete old standalone dashboards if they exist in Discovered Screens or No Submodule
            ScreenMaster.objects.filter(screen_name__in=['Doctor Dashboard', 'Receptionist Dashboard', 'Resident Home'], sub_module__isnull=True).delete()

            # Run ensure_default_rbac_data
            ensure_default_rbac_data()

        connection.set_schema('public')
        self.stdout.write(self.style.SUCCESS('Successfully updated RBAC Menus'))
