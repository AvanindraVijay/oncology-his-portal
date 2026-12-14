from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CustomUser, AdminNotification
from core_from.models import PatientCoreForm
from .models import PatientAddedNotification


@receiver(post_save, sender=CustomUser)
def create_registration_notification(sender, instance, created, **kwargs):
    """
    When a new user (doctor, resident, receptionist) registers,
    create a notification for all admins.
    """
    
    # Only for NEW users (created=True)
    if not created:
        return
    
    # Skip if it's a superuser or already approved
    if instance.is_superuser or instance.is_approved:
        return
    
    # Skip if no role assigned (safeguard)
    if not instance.role:
        return
    
    # Skip if role is admin (shouldn't happen but just in case)
    if instance.role.code == 'admin':
        return
    
    # Create notification with user details
    AdminNotification.objects.create(
        user=instance,
        user_name=instance.username,
        user_email=instance.email,
        user_role=instance.role.label,  # 'Doctor', 'Resident', 'Receptionist'
    )




@receiver(post_save, sender=PatientCoreForm)
def create_patient_added_notification(sender, instance, created, **kwargs):
    """
    When a new patient is added, create notifications for all users
    (doctors, residents, receptionists) EXCEPT the one who added it.
    """
    
    # Only for NEW patients
    if not created:
        return
    
    # Skip if patient was added by a system (no user)
    if not hasattr(instance, 'created_by') or not instance.created_by:
        return
    
    # Get the user who added the patient (we need to track this in the view)
    from accounts.models import CustomUser
    
    # Get all non-superuser, non-admin users (doctors, residents, receptionists)
    all_users = CustomUser.objects.filter(
        is_approved=True
    ).exclude(id=instance.created_by.id)  # Exclude the user who added it
    
    # Determine a fallback patient name if full_name is None/empty
    patient_name = instance.full_name
    if not patient_name:
        if instance.hbcr_no:
            patient_name = f"Patient {instance.hbcr_no}"
        else:
            patient_name = "Unnamed Patient"

    # Create notification for each user
    for user in all_users:
        PatientAddedNotification.objects.create(
            patient=instance,
            added_by=instance.created_by,
            recipient=user,
            patient_name=patient_name,
            patient_hbcr_no=instance.hbcr_no or 'N/A',
            added_by_name=instance.created_by.username,
            added_by_role=instance.created_by.role.label if instance.created_by.role else 'User',
        )