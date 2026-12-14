from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from accounts.models import Role, AdminNotification, PatientAddedNotification
from core_from.models import PatientCoreForm

class NotificationTestCase(TestCase):
    def setUp(self):
        User = get_user_model()
        
        # Ensure Roles exist
        self.admin_role, _ = Role.objects.get_or_create(code='admin', defaults={'label': 'Admin'})
        self.doctor_role, _ = Role.objects.get_or_create(code='doctor', defaults={'label': 'Doctor'})
        self.resident_role, _ = Role.objects.get_or_create(code='resident', defaults={'label': 'Resident'})
        
        # Create an admin user
        self.admin = User.objects.create_superuser(
            email='admin@test.com',
            username='admin_test',
            password='password123',
            role=self.admin_role,
            is_approved=True
        )
        
        # Create a doctor user
        self.doctor = User.objects.create_user(
            email='doctor@test.com',
            username='doctor_test',
            password='password123',
            role=self.doctor_role,
            is_approved=True
        )

    def test_admin_notification_on_user_registration(self):
        User = get_user_model()
        # Verify no admin notification initially
        self.assertEqual(AdminNotification.objects.count(), 0)

        # Register a new resident (unapproved)
        resident = User.objects.create_user(
            email='resident@test.com',
            username='resident_test',
            password='password123',
            role=self.resident_role,
            is_approved=False
        )

        # Verify notification is created
        self.assertEqual(AdminNotification.objects.count(), 1)
        notification = AdminNotification.objects.first()
        self.assertEqual(notification.user, resident)
        self.assertFalse(notification.is_read)

        # Fetch notifications as admin via API and check counts
        self.client.login(email='admin@test.com', password='password123')
        response = self.client.get(reverse('accounts:get_notifications'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['pending_count'], 1)
        self.assertEqual(len(data['notifications']), 1)

        # Mark read via API
        response = self.client.get(reverse('accounts:mark_notification_read', args=[notification.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(AdminNotification.objects.get(id=notification.id).is_read)

        # Fetch notifications again, count should be 0
        response = self.client.get(reverse('accounts:get_notifications'))
        self.assertEqual(response.json()['pending_count'], 0)

    def test_auto_mark_admin_notification_read_on_approval(self):
        User = get_user_model()
        # Register a new resident
        resident = User.objects.create_user(
            email='resident2@test.com',
            username='resident_test2',
            password='password123',
            role=self.resident_role,
            is_approved=False
        )

        # Verify notification is created and unread
        notification = AdminNotification.objects.get(user=resident)
        self.assertFalse(notification.is_read)

        # Log in as admin and approve the user
        self.client.login(email='admin@test.com', password='password123')
        response = self.client.get(reverse('accounts:approve_user', args=[resident.id]))
        self.assertEqual(response.status_code, 302) # Redirects

        # Notification should now be marked as read
        notification.refresh_from_db()
        self.assertTrue(notification.is_read)

    def test_patient_added_notification(self):
        # Log in as another user (resident) to check notifications
        resident_user = get_user_model().objects.create_user(
            email='resident3@test.com',
            username='resident_test3',
            password='password123',
            role=self.resident_role,
            is_approved=True
        )

        # Create a patient created by the doctor
        patient = PatientCoreForm.objects.create(
            full_name="Jane Doe",
            created_by=self.doctor,
            submitted_by=self.doctor
        )

        # The signal should create a notification for resident3
        notifs = PatientAddedNotification.objects.filter(recipient=resident_user)
        self.assertEqual(notifs.count(), 1)
        notif = notifs.first()
        self.assertEqual(notif.patient, patient)
        self.assertFalse(notif.is_read)

        # Log in as resident3
        self.client.login(email='resident3@test.com', password='password123')

        # Get patient notifications API
        response = self.client.get(reverse('accounts:get_patient_notifications'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['pending_count'], 1)

        # Mark read via API
        response = self.client.get(reverse('accounts:mark_patient_notification_read', args=[notif.id]))
        self.assertEqual(response.status_code, 200)
        notif.refresh_from_db()
        self.assertTrue(notif.is_read)

        # Security check: another user cannot mark this patient notification as read
        other_user = get_user_model().objects.create_user(
            email='resident4@test.com',
            username='resident_test4',
            password='password123',
            role=self.resident_role,
            is_approved=True
        )
        self.client.login(email='resident4@test.com', password='password123')
        response = self.client.get(reverse('accounts:mark_patient_notification_read', args=[notif.id]))
        self.assertEqual(response.status_code, 404) # Not found because not matching recipient

    def test_patient_added_notification_with_empty_name(self):
        # Log in as another user (resident) to check notifications
        resident_user = get_user_model().objects.create_user(
            email='resident_empty_name@test.com',
            username='resident_empty_name',
            password='password123',
            role=self.resident_role,
            is_approved=True
        )

        # Create a patient with no name set
        patient = PatientCoreForm.objects.create(
            created_by=self.doctor,
            submitted_by=self.doctor,
            hbcr_no='26-99999'
        )

        # The signal should create a notification for resident_user with fallback patient name
        notifs = PatientAddedNotification.objects.filter(recipient=resident_user)
        self.assertEqual(notifs.count(), 1)
        notif = notifs.first()
        self.assertEqual(notif.patient, patient)
        self.assertEqual(notif.patient_name, "Patient 26-99999")

class SignUpValidationTestCase(TestCase):
    def setUp(self):
        self.role, _ = Role.objects.get_or_create(code='doctor', defaults={'label': 'Doctor'})
        # Create a user to test email availability
        get_user_model().objects.create_user(
            email='existing@test.com',
            username='existing_user',
            password='password123',
            role=self.role
        )

    def test_email_availability_api(self):
        # Email already exists
        response = self.client.get(reverse('accounts:check_email') + '?email=existing@test.com')
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()['available'])
        self.assertIn('already registered', response.json()['message'])

        # Email is invalid format
        response = self.client.get(reverse('accounts:check_email') + '?email=invalid-email')
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()['available'])

        # Valid and available email ending in .org (standard validation)
        response = self.client.get(reverse('accounts:check_email') + '?email=valid@test.org')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['available'])

        # Valid and available email ending in .com
        response = self.client.get(reverse('accounts:check_email') + '?email=newuser@test.com')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['available'])

        # Valid and available email ending in .in
        response = self.client.get(reverse('accounts:check_email') + '?email=newuser@test.in')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['available'])
