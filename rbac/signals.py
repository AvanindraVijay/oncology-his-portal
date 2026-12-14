from django.db.models.signals import post_migrate, post_save
from django.dispatch import receiver

from accounts.models import CustomUser, Role
from .models import RoleMaster, UserRoleMapping, ensure_default_rbac_data


@receiver(post_migrate)
def initialize_rbac_after_migrate(sender, app_config, **kwargs):
    if app_config.label == "rbac":
        # Skip if we are in the public schema — tenant-app tables (accounts_role, etc.)
        # only exist inside tenant schemas, not in public.
        from django.db import connection
        from django_tenants.utils import get_public_schema_name
        if connection.schema_name == get_public_schema_name():
            return
        ensure_default_rbac_data()


@receiver(post_save, sender=CustomUser)
def sync_user_role_mapping(sender, instance, **kwargs):

    if not instance.role_id:
        UserRoleMapping.objects.filter(user=instance).delete()
        return

    role, _ = RoleMaster.objects.get_or_create(
        role=instance.role.code,
        defaults={"status": True},
    )
    UserRoleMapping.objects.update_or_create(
        user=instance,
        defaults={"role": role},
    )


@receiver(post_save, sender=RoleMaster)
def sync_signup_role(sender, instance, **kwargs):
    Role.objects.update_or_create(
        code=instance.role,
        defaults={"label": instance.role.replace("-", " ").title()},
    )
