from django.contrib.auth.models import AbstractUser
from django.db import models

class Role(models.Model):
    code = models.CharField(max_length=20, unique=True)   # 'doctor', 'resident', 'receptionist'
    label = models.CharField(max_length=50)               # 'Doctor', 'Resident', 'Receptionist'
    requires_approval = models.BooleanField(default=True)

    def __str__(self):
        return self.label

class Department(models.Model):
    name = models.CharField(max_length=100)               # 'Medicine', 'Surgery', 'Radiology'
    roles = models.ManyToManyField(Role, related_name='departments')
    # ↑ This is the dependency: each dept knows which roles it belongs to

    def __str__(self):
        return self.name

class CustomUser(AbstractUser):

    # email will be login ID
    email = models.EmailField(unique=True)

    # username will only be display name (NOT login)
    username = models.CharField(max_length=150)
    
    # mobile number for contact
    mobile_number = models.CharField(max_length=15, blank=True, null=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    # ---------------- ROLE ----------------
    DOCTOR = "doctor"
    RESIDENT = "resident"
    RECEPTIONIST = "receptionist"

    ROLE_CHOICES = [
        (DOCTOR, "Doctor"),
        (RESIDENT, "Resident"),
        (RECEPTIONIST, "Receptionist"),
    ]

    role = models.ForeignKey('Role', 
        on_delete=models.SET_NULL, 
        null=True, blank=True, 
        related_name='users'
    )


    department = models.ForeignKey('Department', 
        on_delete=models.SET_NULL, 
        null=True, blank=True, 
        related_name='users'
    )

    supervisor = models.ForeignKey('self', 
        on_delete=models.SET_NULL, 
        null=True, blank=True, 
        related_name='subordinates',
        help_text="For residents, select the supervising doctor.",
        limit_choices_to={'role__code': 'doctor'}
    )

    profile_image = models.ImageField(upload_to='profile_image/', null=True, blank=True)

    is_approved = models.BooleanField(default=False)

    approved_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='approved_users',
        help_text="Admin/superuser who approved this account.",
    )
    approved_at = models.DateTimeField(null=True, blank=True)

    password_reset_requested = models.BooleanField(default=False)
    password_reset_approved = models.BooleanField(default=False)

    @property
    def needs_approval(self):
        """
        Logic:
        1. Superusers -> Never blocked
        2. Dynamic Roles -> Depend on role.requires_approval
        """
        if self.is_superuser:
            return False

        if self.role:
            return self.role.requires_approval and not self.is_approved

        return False
    
    @property
    def role_code(self):
        """Returns the role code string, e.g. 'doctor', 'admin'. Safe if role is None."""
        return self.role.code if self.role else ''

    @property
    def avatar_url(self):
        """Returns the profile image URL if it exists, otherwise returns a default avatar based on role."""
        if self.profile_image and hasattr(self.profile_image, 'url'):
            return self.profile_image.url
        
        if self.role:
            code = self.role.code.lower()
            if code == 'doctor':
                return '/static/images/avatars/doctor.jpg'
            elif code == 'resident':
                return '/static/images/avatars/resident.jpeg'
            elif code == 'receptionist':
                return '/static/images/avatars/receptionist.jpeg'
        
        return '/static/images/avatars/doctor.jpg'

    def save(self, *args, **kwargs):
        # Clear department if role is receptionist
        if self.role and self.role.code == self.RECEPTIONIST:
            self.department = None
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.username} ({self.role} - {self.department})"

######################################ADMIN NOTIFICATIONS MODEL######################################
class AdminNotification(models.Model):
    """
    Stores notifications for admins when new users register.
    Admins will see these in their notification center.
    """
    # The notification is about this user
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='registration_notifications')
    
    # Store user details at time of notification (in case user is deleted later)
    user_name = models.CharField(max_length=150)
    user_email = models.EmailField()
    user_role = models.CharField(max_length=50)  # 'Doctor', 'Resident', 'Receptionist'
    
    # Notification status
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"New {self.user_role} registration: {self.user_name}"
    
    def mark_as_read(self):
        """Mark this notification as read"""
        from django.utils import timezone
        self.is_read = True
        self.read_at = timezone.now()
        self.save()

#########################PATIENTS-NOTIFICATIONS-MODEL#########################
class PatientAddedNotification(models.Model):
    """
    Stores notifications for all users when a new patient is added.
    Doctors, residents, and receptionists all see patient-added notifications.
    """
    # The notification is about this patient
    patient = models.ForeignKey('core_from.PatientCoreForm', on_delete=models.CASCADE, related_name='added_notifications')
    
    # Who added the patient
    added_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='patient_notifications_created')

    # Who this notification is for (the recipient)
    recipient = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='patient_notifications_received', null=True, blank=True)
    
    # Store patient details at time of notification
    patient_name = models.CharField(max_length=150, null=True, blank=True)
    patient_hbcr_no = models.CharField(max_length=50)
    added_by_name = models.CharField(max_length=150)
    added_by_role = models.CharField(max_length=50)
    
    # Notification status
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.added_by_name} added patient: {self.patient_name}"
    
    def mark_as_read(self):
        """Mark this notification as read"""
        from django.utils import timezone
        self.is_read = True
        self.read_at = timezone.now()
        self.save()

class UserSettings(models.Model):
    THEME_CHOICES = (
        ('light', 'Light Mode'),
        ('dark', 'Dark Mode'),
    )

    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='usersettings')
    theme = models.CharField(max_length=20, choices=THEME_CHOICES, default='light')
    language = models.CharField(max_length=20, default='en')
    date_format = models.CharField(max_length=20, default='DD/MM/YYYY')
    time_format = models.CharField(max_length=10, default='12h')
    default_view = models.CharField(max_length=100, blank=True, null=True)
    e_signature = models.ImageField(upload_to='signatures/', null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} Settings"

class QuickTemplate(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='quick_templates')
    title = models.CharField(max_length=100)
    content = models.TextField()

    def __str__(self):
        return f"{self.user.username} - {self.title}"

class ProfileChangeRequest(models.Model):
    TYPE_CHOICES = [
        ('profile', 'Profile Change'),
        ('password', 'Password Reset'),
        ('mobile', 'Mobile Number'),
        ('email', 'Email Address'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='profile_change_requests')
    
    # Requested fields
    first_name = models.CharField(max_length=150, blank=True, null=True)
    last_name = models.CharField(max_length=150, blank=True, null=True)
    mobile_number = models.CharField(max_length=15, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    new_password_hash = models.CharField(max_length=128, blank=True, null=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    request_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='profile')
    rejection_reason = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_profile_requests')

    def __str__(self):
        return f"Profile Request by {self.user.username} ({self.status})"
