import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ICMR_HIS_NEW.settings')
django.setup()

from tenants.models import Client, Domain

def setup():
    # Create public tenant if it doesn't exist
    if not Client.objects.filter(schema_name='public').exists():
        public_tenant = Client(schema_name='public', name='Public Tenant')
        public_tenant.save()

        public_domain = Domain()
        public_domain.domain = 'localhost'
        public_domain.tenant = public_tenant
        public_domain.is_primary = True
        public_domain.save()
        print("Created public tenant and domain 'localhost'")
    else:
        print("Public tenant already exists")

    # Create hospital1 tenant if it doesn't exist
    if not Client.objects.filter(schema_name='hospital1').exists():
        h1_tenant = Client(schema_name='hospital1', name='First Hospital')
        h1_tenant.save()

        h1_domain = Domain()
        h1_domain.domain = 'hospital1.localhost'
        h1_domain.tenant = h1_tenant
        h1_domain.is_primary = True
        h1_domain.save()
        print("Created hospital1 tenant and domain 'hospital1.localhost'")
    else:
        print("hospital1 tenant already exists")

if __name__ == '__main__':
    setup()
