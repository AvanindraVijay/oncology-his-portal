import os
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django_tenants.utils import schema_context
from tenants.models import Client, Domain


class Command(BaseCommand):
    help = "Bootstrap shared/tenant schemas, Render domains, and optional initial admin user."

    def handle(self, *args, **options):
        # 1. Migrate shared schema first so Client/Domain tables exist
        call_command("migrate_schemas", shared=True, interactive=False)

        # 2. Ensure public and hospital1 tenants exist
        public_tenant, _ = Client.objects.get_or_create(
            schema_name="public",
            defaults={"name": "Public Tenant"},
        )
        Domain.objects.get_or_create(
            domain="public.localhost",
            defaults={"tenant": public_tenant, "is_primary": True},
        )

        hospital_tenant, _ = Client.objects.get_or_create(
            schema_name="hospital1",
            defaults={"name": "OncoCare Hospital"},
        )

        Domain.objects.update_or_create(
            domain="hospital1.localhost",
            defaults={"tenant": hospital_tenant, "is_primary": True},
        )
        for local_host in ("localhost", "127.0.0.1"):
            Domain.objects.update_or_create(
                domain=local_host,
                defaults={"tenant": hospital_tenant, "is_primary": False},
            )

        render_host = os.environ.get("RENDER_EXTERNAL_HOSTNAME", "").strip()
        if render_host:
            Domain.objects.update_or_create(
                domain=render_host,
                defaults={"tenant": hospital_tenant, "is_primary": True},
            )
            Domain.objects.filter(tenant=hospital_tenant).exclude(domain=render_host).update(is_primary=False)
            self.stdout.write(self.style.SUCCESS(f"Registered Render domain '{render_host}' -> hospital1"))

        # 3. Migrate all tenant schemas (triggers post_migrate RBAC seed)
        call_command("migrate_schemas", tenant=True, interactive=False)

        # 4. Optionally create an initial superuser from environment variables
        admin_email = os.environ.get("DJANGO_ADMIN_EMAIL", "").strip()
        admin_password = os.environ.get("DJANGO_ADMIN_PASSWORD", "").strip()
        if admin_email and admin_password:
            from accounts.models import CustomUser, Role

            with schema_context("hospital1"):
                if not CustomUser.objects.filter(email__iexact=admin_email).exists():
                    admin_role = Role.objects.filter(code="admin").first()
                    user = CustomUser(
                        email=admin_email,
                        username=os.environ.get("DJANGO_ADMIN_USERNAME", "Admin User"),
                        first_name="Admin",
                        last_name="User",
                        role=admin_role,
                        is_superuser=True,
                        is_staff=True,
                        is_active=True,
                        is_approved=True,
                    )
                    user.set_password(admin_password)
                    user.save()
                    self.stdout.write(self.style.SUCCESS(f"Created initial admin user: {admin_email}"))
