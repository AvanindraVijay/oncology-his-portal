from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from django.views.decorators.csrf import csrf_protect
from django.http import JsonResponse
# Local imports - Ensure these exist in your forms.py and models.py
from .forms import SignUpForm, UserEditForm, AdminCreateStaffForm
from .models import CustomUser, PatientAddedNotification, AdminNotification, Role, Department
from .utils import generate_math_captcha, validate_math_captcha

User = get_user_model()

# ############################################################
# # PERMISSION-HELPERS-AND-DECORATORS
# ############################################################


def is_admin(user):
    """Check if user has admin role or is superuser"""
    return user.is_authenticated and (
        (user.role and user.role.code == "admin") or user.is_superuser
    )


# ############################################################
# # USER-AUTHENTICATION-FLOW
# ############################################################

def departments_for_role(request, role_id):
    """Returns departments valid for a given role (used by JS on signup/edit forms)"""
    from .models import Department
    depts = Department.objects.filter(roles__id=role_id).values('id', 'name')
    return JsonResponse(list(depts), safe=False)

def check_email_availability(request):
    """AJAX endpoint to check email availability and validity"""
    import re
    email = request.GET.get('email', '').strip().lower()
    if not email:
        return JsonResponse({'available': False, 'message': 'Email is required.'})

    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        return JsonResponse({'available': False, 'message': 'Invalid email address format.'})

    if CustomUser.objects.filter(email=email).exists():
        return JsonResponse({'available': False, 'message': 'Email is already registered.'})

    return JsonResponse({'available': True, 'message': 'Email is available.'})

from .forms import CaptchaForm

def forgot_password_view(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        mobile_number = request.POST.get("mobile_number", "").strip()
        
        captcha_form = CaptchaForm(request.POST)
        if not captcha_form.is_valid():
            return render(request, "accounts/forgot_password.html", {
                "error_msg": "Invalid Captcha. Please try again.",
                "submitted_email": email,
                "submitted_mobile": mobile_number,
                "captcha_form": CaptchaForm(),
            })
            
        try:
            user = CustomUser.objects.get(email__iexact=email, mobile_number=mobile_number)
            if user.password_reset_approved:
                request.session['reset_user_id'] = user.id
                return redirect('accounts:set_new_password')
            elif user.password_reset_requested:
                return render(request, "accounts/forgot_password.html", {
                    "error_msg": "Your password reset request is still pending admin approval.",
                    "submitted_email": email,
                    "submitted_mobile": mobile_number,
                    "captcha_form": CaptchaForm(),
                })
            else:
                user.password_reset_requested = True
                user.save()
                from accounts.models import ProfileChangeRequest
                ProfileChangeRequest.objects.create(
                    user=user,
                    new_password_hash='RESET_REQUESTED'
                )
                messages.success(request, "Password reset request submitted successfully. Please wait for an admin to approve it.")
        except CustomUser.DoesNotExist:
            return render(request, "accounts/forgot_password.html", {
                "error_msg": "No account found matching this email and mobile number combination.",
                "submitted_email": email,
                "submitted_mobile": mobile_number,
                "captcha_form": CaptchaForm(),
            })
            
    return render(request, "accounts/forgot_password.html", {"captcha_form": CaptchaForm()})

def signup_view(request):

    if request.method == "POST":
        form = SignUpForm(request.POST, request.FILES)

        if form.is_valid():
            user = form.save()  # IMPORTANT: no commit=False

            messages.info(
                request,
                "Registration successful! Your account is pending admin approval.",
            )
            return redirect("accounts:login")

    else:
        form = SignUpForm()

    return render(request, "accounts/signup.html", {"form": form})


@csrf_protect
def login_view(request):
    """Handle user login with role-based redirection and approval check"""
    next_url = request.GET.get("next") or request.POST.get("next")

    if request.method == "POST":
        email = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        captcha_form = CaptchaForm(request.POST)
        if not captcha_form.is_valid():
            return render(request, "accounts/login.html", {
                "next": next_url,
                "login_error": "invalid_captcha",
                "submitted_email": email,
                "captcha_form": CaptchaForm(),
            })

        # 🔒 SECURITY: Flush session on POST to prevent session fixation attacks
        if 'django_language' in request.session:
            lang = request.session['django_language']
            request.session.flush()  # Clear all session data
            request.session['django_language'] = lang
        else:
            request.session.flush()  # Clear all session data

        # --- Step 1: Check if email or mobile exists ---
        from django.db.models import Q
        user_exists = User.objects.filter(Q(email__iexact=email) | Q(mobile_number=email)).exists()

        if not user_exists:
            return render(request, "accounts/login.html", {
                "next": next_url,
                "login_error": "email_not_found",
                "submitted_email": email,
                "captcha_form": CaptchaForm(),
            })

        # --- Step 2: Authenticate (email/mobile exists, check password) ---
        user = authenticate(request, email=email.lower(), password=password)

        if user is None:
            # Email found but password wrong
            return render(request, "accounts/login.html", {
                "next": next_url,
                "login_error": "wrong_password",
                "submitted_email": email,
                "captcha_form": CaptchaForm(),
            })

        # --- Step 3: Check approval status ---
        if not user.is_approved and not user.is_superuser and not (user.role and user.role.code == "admin"):
            return render(request, "accounts/login.html", {
                "next": next_url,
                "login_error": "pending_approval",
                "submitted_email": email,
                "captcha_form": CaptchaForm(),
            })

        # --- Step 4: Successful login ---
        login(request, user)

        # 🔒 SECURITY: Set explicit session expiry and security flags
        request.session.set_expiry(3600)  # 1 hour timeout
        request.session['login_timestamp'] = timezone.now().isoformat()

        # Redirect logic
        # 1. Handle "Next" redirects (e.g. from @login_required)
        if next_url and next_url not in ["None", "", None]:
            return redirect(next_url)

        # 2. Get the role code (string)
        user_role = user.role.code if user.role else ""

        # 3. Strict Role-Based Redirection
        if user.is_superuser or user_role == "admin":
            return redirect("dashboard:admin_home")
        elif user_role == "doctor":
            return redirect("dashboard:doctor_dashboard")
        elif user_role == "resident":
            return redirect("dashboard:resident_home")
        elif user_role == "receptionist":
            return redirect("dashboard:receptionist_dashboard")

    if request.user.is_authenticated:
        if request.user.is_superuser or (request.user.role and request.user.role.code == "admin"):
            return redirect("dashboard:admin_home")
        elif request.user.role and request.user.role.code == "doctor":
            return redirect("dashboard:doctor_dashboard")
        elif request.user.role and request.user.role.code == "resident":
            return redirect("dashboard:resident_home")
        elif request.user.role and request.user.role.code == "receptionist":
            return redirect("dashboard:receptionist_dashboard")
        else:
            return redirect("dashboard:admin_home")

    return render(request, "accounts/login.html", {"next": next_url, "captcha_form": CaptchaForm()})


def logout_view(request):
    """Handle user logout with proper session cleanup"""
    # 🔒 SECURITY: Completely clear session data
    logout(request)
    request.session.flush()  # Force session deletion
    
    messages.success(request, "You have been logged out successfully")
    response = redirect("accounts:login")
    
    # 🔒 SECURITY: Set cache control headers on logout page
    response['Cache-Control'] = 'no-cache, no-store, max-age=0, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    
    return response


# ############################################################
# # ADMIN-USER-MANAGEMENT-LISTING
# ############################################################


@user_passes_test(is_admin)
def user_management_list(request):
    """Display all users (Admin only)"""
    users = CustomUser.objects.all()
    return render(request, "accounts/user_list.html", {"users": users})


# ADMIN-USER-MODIFICATION-AND-DELETION


@user_passes_test(is_admin)
def edit_user_access(request, user_id):
    user_to_edit = get_object_or_404(CustomUser, id=user_id)

    if request.method == "POST":
        user_to_edit.first_name = request.POST.get("first_name", user_to_edit.first_name)
        user_to_edit.last_name = request.POST.get("last_name", user_to_edit.last_name)
        user_to_edit.username = f"{user_to_edit.first_name} {user_to_edit.last_name}"
        user_to_edit.email = request.POST.get("email")
        user_to_edit.mobile_number = request.POST.get("mobile_number", user_to_edit.mobile_number)
        
        role_id = request.POST.get("role")
        dept_id = request.POST.get("department")
        
        if role_id:
            try:
                user_to_edit.role = Role.objects.get(id=int(role_id))
            except (Role.DoesNotExist, ValueError):
                user_to_edit.role = None
        else:
            user_to_edit.role = None

        if dept_id and dept_id.strip() and dept_id != 'None':
            try:
                user_to_edit.department = Department.objects.get(id=int(dept_id))
            except (Department.DoesNotExist, ValueError):
                user_to_edit.department = None
        else:
            user_to_edit.department = None

        user_to_edit.is_approved = request.POST.get("is_approved") == "True"
        user_to_edit.is_active = request.POST.get("is_active") == "True"
        # Security: only the Django superuser can grant superuser status
        if request.user.is_superuser:
            user_to_edit.is_superuser = request.POST.get("is_superuser") == "True"

        user_to_edit.save()

        messages.success(request, f"Metadata for {user_to_edit.username} updated.")
        return redirect("dashboard:admin_home")

    roles = Role.objects.all()
    departments = Department.objects.all()
    form = UserEditForm(instance=user_to_edit)
    return render(
        request,
        "accounts/user_edit.html",
        {
            "form": form,
            "edit_user": user_to_edit,
            "roles": roles,
            "departments": departments,
        }
    )



@user_passes_test(is_admin)
def delete_user(request, user_id):
    """Delete a user account (Admin only)"""
    target_user = get_object_or_404(CustomUser, id=user_id)

    if request.user.id == target_user.id:
        messages.error(request, "You cannot delete your own account!")
        return redirect("dashboard:admin_home")

    username = target_user.username
    target_user.delete()
    messages.success(request, f"User {username} has been deleted successfully")

    return redirect("dashboard:admin_home")


# ADMIN-APPROVAL-CONTROLS


@user_passes_test(is_admin)
def approve_user(request, user_id):
    """Approve a pending user (Admin only)"""
    user_to_approve = get_object_or_404(CustomUser, id=user_id)

    if user_to_approve.role and user_to_approve.role.code == "admin":
        messages.warning(request, "Admin users don't require approval.")
        return redirect("dashboard:admin_home")

    user_to_approve.is_approved = True
    user_to_approve.approved_by = request.user
    user_to_approve.approved_at = timezone.now()
    user_to_approve.save()

    # Mark associated registration notifications as read
    AdminNotification.objects.filter(user=user_to_approve, is_read=False).update(
        is_read=True,
        read_at=timezone.now()
    )

    messages.success(request, f"User '{user_to_approve.username}' approved!")
    return redirect("dashboard:admin_home")


@user_passes_test(is_admin)
def revoke_approval(request, user_id):
    """Revoke user approval (Admin only)"""
    user_to_revoke = get_object_or_404(CustomUser, id=user_id)

    if user_to_revoke.role and user_to_revoke.role.code == "admin":
        messages.warning(request, "Cannot revoke admin access via this view.")
        return redirect("dashboard:admin_home")

    user_to_revoke.is_approved = False
    user_to_revoke.approved_by = None
    user_to_revoke.approved_at = None
    user_to_revoke.save()

    messages.success(request, f"Access revoked for '{user_to_revoke.username}'.")
    return redirect("dashboard:admin_home")


@login_required
def get_admin_notifications_api(request):
    """
    Fetch unread notifications for the logged-in admin.
    Returns JSON with pending notifications.
    """
    # Only admins can fetch notifications
    if not (request.user.is_superuser or (request.user.role and request.user.role.code == 'admin')):
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    # Get unread notifications
    unread = AdminNotification.objects.filter(
        is_read=False).order_by('-created_at')[:5]
    
    data = {
        'pending_count': AdminNotification.objects.filter(
            is_read=False
        ).count(),
        'notifications': [
            {
                'id': notif.id,
                'message': f"New {notif.user_role} Registration\n{notif.user_name} has registered and is awaiting approval.\nEmail: {notif.user_email}",
                'user_name': notif.user_name,
                'user_email': notif.user_email,
                'user_role': notif.user_role,
                'user_id': notif.user.id,
                'created_at': notif.created_at.isoformat(),
            }
            for notif in unread[:5]  # Show last 5
        ]
    }
    return JsonResponse(data)

@login_required
def mark_notification_read(request, notification_id):
    """Mark a notification as read"""
    if not (request.user.is_superuser or (request.user.role and request.user.role.code == 'admin')):
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        notif = AdminNotification.objects.get(id=notification_id)
        notif.mark_as_read()
        notif.is_read = True
        return JsonResponse({'status': 'success'})
    except AdminNotification.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)
    

@login_required
def get_patient_notifications_api(request):
    """
    Fetch unread patient-added notifications for the logged-in user.
    Only doctors, residents, and receptionists see these.
    """
    # Only non-admins see patient notifications
    if request.user.is_superuser or (request.user.role and request.user.role.code == 'admin'):
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    from accounts.models import PatientAddedNotification
    
    # Get unread notifications
    unread = PatientAddedNotification.objects.filter(
        recipient=request.user,
        is_read=False
    ).order_by('-created_at')[:5]

    data = {
        'pending_count': PatientAddedNotification.objects.filter(
            recipient=request.user,
            is_read=False
        ).count(),
        'notifications': [
            {
                'id': notif.id,
                'patient_id': notif.patient.id,
                'patient_name': notif.patient_name,
                'patient_hbcr_no': notif.patient_hbcr_no,
                'added_by_name': notif.added_by_name,
                'added_by_role': notif.added_by_role,
                'created_at': notif.created_at.isoformat(),
                'message': f"{notif.added_by_name}({notif.added_by_role}) added a new patient : {notif.patient_name} Reg No: {notif.patient_hbcr_no}",
            }
            for notif in unread
        ]
    }
    return JsonResponse(data)

@login_required
def mark_patient_notification_read(request, notification_id):
    """Mark a patient notification as read"""
    from accounts.models import PatientAddedNotification
    
    if request.user.is_superuser or (request.user.role and request.user.role.code == 'admin'):
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        notif = PatientAddedNotification.objects.get(id=notification_id, recipient=request.user)
        notif.mark_as_read()
        return JsonResponse({'status': 'success'})
    except PatientAddedNotification.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

# ############################################################
# # TENANT-ADMIN: CREATE STAFF PROFILE
# ############################################################

@user_passes_test(is_admin)
def create_staff_view(request):
    """
    Allows a tenant admin (or superuser) to directly create a doctor/resident/
    receptionist account that is immediately approved.
    The account is created in the current tenant's schema automatically by
    django-tenants — no extra scoping needed.
    """
    if request.method == "POST":
        form = AdminCreateStaffForm(request.POST, request.FILES)
        if form.is_valid():
            staff = form.save(commit=False)
            staff.approved_by = request.user
            staff.approved_at = timezone.now()
            staff.save()
            messages.success(
                request,
                f"Staff account for {staff.username} ({staff.role}) created and approved successfully."
            )
            return redirect("dashboard:admin_home")
    else:
        form = AdminCreateStaffForm()

    return render(request, "accounts/create_staff.html", {"form": form})


@user_passes_test(is_admin)
def approve_password_reset(request, user_id):
    """Approve a password reset request and generate a temporary password"""
    target_user = get_object_or_404(CustomUser, id=user_id)
    
    if target_user.password_reset_requested:
        target_user.password_reset_requested = False
        target_user.password_reset_approved = True
        target_user.save()
        
        messages.success(request, f"Password reset approved for {target_user.email}. The user can now reset their password.")
    
    return redirect("dashboard:admin_home")

def set_new_password_view(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        return redirect('accounts:forgot_password')
        
    try:
        user = CustomUser.objects.get(id=user_id, password_reset_approved=True)
    except CustomUser.DoesNotExist:
        return redirect('accounts:forgot_password')
        
    if request.method == "POST":
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")
        
        if new_password and new_password == confirm_password:
            user.set_password(new_password)
            user.password_reset_approved = False
            user.save()
            
            # Clear session
            del request.session['reset_user_id']
            
            messages.success(request, "Your password has been successfully reset. You can now login.")
            return redirect('accounts:login')
        else:
            return render(request, "accounts/set_new_password.html", {
                "error_msg": "Passwords do not match or are empty. Please try again."
            })
            
    return render(request, "accounts/set_new_password.html")

from django.http import JsonResponse
from .models import Role, CustomUser
import re

def departments_for_role(request, role_id):
    try:
        role = Role.objects.get(pk=role_id)
        departments = list(role.departments.values('id', 'name'))
        return JsonResponse(departments, safe=False)
    except Role.DoesNotExist:
        return JsonResponse([], safe=False)

def check_email_availability(request):
    email = request.GET.get('email', '').strip().lower()
    if not email:
        return JsonResponse({'available': False, 'message': 'Email is required.'})
    
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_regex, email):
        return JsonResponse({'available': False, 'message': 'Please enter a valid email format.'})

    exists = CustomUser.objects.filter(email=email).exists()
    if exists:
        return JsonResponse({'available': False, 'message': 'Email already registered.'})
    else:
        return JsonResponse({'available': True, 'message': ''})

def get_admin_notifications_api(request):
    return JsonResponse([], safe=False)

def mark_notification_read(request, notification_id):
    return JsonResponse({'status': 'ok'})

def get_patient_notifications_api(request):
    return JsonResponse([], safe=False)

def mark_patient_notification_read(request, notification_id):
    return JsonResponse({'status': 'ok'})