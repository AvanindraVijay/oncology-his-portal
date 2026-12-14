from django import forms 
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from .models import CustomUser
import re
from django.core.validators import RegexValidator
from .models import Role, Department

# Get the User model dynamically
User = get_user_model()

# ############################################################
# # SIGNUP-FORM-REGISTRATION-LOGIC
# ############################################################

class SignUpForm(forms.ModelForm):

    first_name = forms.CharField(
        help_text="Only letters allowed.",
        widget=forms.TextInput(attrs={'placeholder': 'E.g. John'}),
        min_length=2,
        max_length=50,
    )

    last_name = forms.CharField(
        help_text="Only letters allowed.",
        widget=forms.TextInput(attrs={'placeholder': 'E.g. Doe'}),
        min_length=2,
        max_length=50,
    )

    mobile_number = forms.CharField(
        help_text="Enter a valid 10-digit mobile number.",
        widget=forms.TextInput(attrs={'placeholder': 'E.g. 9876543210'}),
        min_length=10,
        max_length=15,
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'E.g. P@ssword123'}),
        help_text="8-32 characters. Must include uppercase, lowercase, digit, and a special character.",
        min_length=8,
        max_length=32,
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Repeat password'}),
        label="Confirm Password"
    )

    role = forms.ModelChoiceField(
        queryset=Role.objects.all(),
        empty_label="-- Select Role --",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_role'})
    )

    department = forms.ModelChoiceField(
        queryset=Department.objects.none(),
        required=False,
        empty_label="-- Select Department --",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_department'})
    )
    
    profile_image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control', 'id': 'id_profile_image'})
    )

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'mobile_number', 'email', 'password', 'role', 'department', 'profile_image']

    # ---------------- VALIDATIONS ----------------

    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')
        if first_name:
            first_name = first_name.strip()
            if not re.match(r'^[a-zA-Z]+$', first_name):
                raise ValidationError("First name must contain only letters.")
        return first_name

    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')
        if last_name:
            last_name = last_name.strip()
            if not re.match(r'^[a-zA-Z]+$', last_name):
                raise ValidationError("Last name must contain only letters.")
        return last_name

    def clean_mobile_number(self):
        mobile_number = self.cleaned_data.get('mobile_number')
        if mobile_number:
            mobile_number = mobile_number.strip()
            if not re.match(r'^\d{10,15}$', mobile_number):
                raise ValidationError("Enter a valid mobile number (10 to 15 digits).")
        return mobile_number

    def clean_email(self):
        email = self.cleaned_data.get('email').lower()

        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            raise ValidationError("Please enter a valid email address.")

        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError("Email already registered.")

        return email

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if password:
            if len(password) < 8:
                raise ValidationError("Password must be at least 8 characters long.")
            if len(password) > 32:
                raise ValidationError("Password cannot exceed 32 characters.")
            if not re.search(r'[A-Z]', password):
                raise ValidationError("Password must contain at least one uppercase letter.")
            if not re.search(r'[a-z]', password):
                raise ValidationError("Password must contain at least one lowercase letter.")
            if not re.search(r'[0-9]', password):
                raise ValidationError("Password must contain at least one digit.")
            if not re.search(r'[!@#$%^&*()_+\-=\[\]{};\':\",./<>?]', password):
                raise ValidationError("Password must contain at least one special character.")
        return password

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from rbac.models import RoleMaster

        active_role_codes = RoleMaster.objects.filter(status=True).values_list(
            "role", flat=True
        )
        self.fields["role"].queryset = Role.objects.filter(
            code__in=active_role_codes
        ).exclude(code__iexact="admin").order_by("label")

        if 'role' in self.data:
            try:
                role_id = int(self.data.get('role'))
                self.fields['department'].queryset = Department.objects.filter(roles__id=role_id)
            except (ValueError, TypeError):
                pass
        elif self.instance.pk and self.instance.role:
            self.fields['department'].queryset = self.instance.role.departments.all()


    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        role = cleaned_data.get("role")
        department = cleaned_data.get("department")

        if password and confirm_password and password != confirm_password:
            self.add_error("confirm_password", "Passwords do not match.")

        # Department is optional for every role. If selected, it must be one
        # of the departments connected to that role.
        if role and department and not department.roles.filter(pk=role.pk).exists():
            self.add_error(
                "department", "Select a department connected to the chosen role."
            )

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)

        user.username = f"{self.cleaned_data['first_name']} {self.cleaned_data['last_name']}"
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.mobile_number = self.cleaned_data['mobile_number']
        user.set_password(self.cleaned_data["password"])
        user.role = self.cleaned_data["role"]
        user.department = self.cleaned_data.get("department")
        
        if "profile_image" in self.cleaned_data:
            user.profile_image = self.cleaned_data["profile_image"]

        user.is_approved = False

        if commit:
            user.save()

        return user


# ############################################################
# # ADMIN-USER-MANAGEMENT-FORMS
# ############################################################

class UserEditForm(forms.ModelForm):
    """
    Used by Administrators to modify existing user details,
    adjust roles, and toggle approval or staff status.
    """
    class Meta:
        model = CustomUser
        fields = ["first_name", "last_name", "email", "role", "department"]

from captcha.fields import CaptchaField
from django.forms import TextInput

class CaptchaForm(forms.Form):
    captcha = CaptchaField(
        error_messages={'invalid': 'Invalid Captcha.'}
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['captcha'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter characters',
            'style': 'flex: 1;'
        })


# ############################################################
# # ADMIN-CREATE-STAFF-FORM (used by tenant admin to create staff)
# ############################################################

class AdminCreateStaffForm(forms.ModelForm):
    """
    Used by tenant admins (and superusers) to directly create staff accounts
    (doctor, resident, receptionist) with immediate approval.
    Does NOT expose the 'admin' role — that's reserved for the superuser flow.
    """

    first_name = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'E.g. John', 'class': 'form-control'}),
        min_length=2,
        max_length=50,
    )
    last_name = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'E.g. Doe', 'class': 'form-control'}),
        min_length=2,
        max_length=50,
    )
    mobile_number = forms.CharField(
        widget=forms.TextInput(attrs={'placeholder': 'E.g. 9876543210', 'class': 'form-control'}),
        min_length=10,
        max_length=15,
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'placeholder': 'E.g. john@hospital.com', 'class': 'form-control'}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Min 8 chars', 'class': 'form-control'}),
        min_length=8,
        max_length=32,
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Repeat password', 'class': 'form-control'}),
        label="Confirm Password",
    )
    role = forms.ModelChoiceField(
        queryset=Role.objects.none(),
        empty_label="-- Select Role --",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_staff_role'}),
    )
    department = forms.ModelChoiceField(
        queryset=Department.objects.none(),
        required=False,
        empty_label="-- Select Department (optional) --",
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_staff_department'}),
    )
    profile_image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'mobile_number', 'email', 'password',
                  'role', 'department', 'profile_image']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show staff roles — never 'admin'
        from rbac.models import RoleMaster
        active_codes = RoleMaster.objects.filter(status=True).values_list('role', flat=True)
        self.fields['role'].queryset = (
            Role.objects.filter(code__in=active_codes)
            .exclude(code__iexact='admin')
            .order_by('label')
        )
        if 'role' in self.data:
            try:
                role_id = int(self.data.get('role'))
                self.fields['department'].queryset = Department.objects.filter(roles__id=role_id)
            except (ValueError, TypeError):
                pass
        elif self.instance.pk and self.instance.role:
            self.fields['department'].queryset = self.instance.role.departments.all()

    # -------- Validations --------
    def clean_first_name(self):
        v = self.cleaned_data.get('first_name', '').strip()
        if not re.match(r'^[a-zA-Z]+$', v):
            raise ValidationError("First name must contain only letters.")
        return v

    def clean_last_name(self):
        v = self.cleaned_data.get('last_name', '').strip()
        if not re.match(r'^[a-zA-Z]+$', v):
            raise ValidationError("Last name must contain only letters.")
        return v

    def clean_mobile_number(self):
        v = self.cleaned_data.get('mobile_number', '').strip()
        if not re.match(r'^\d{10,15}$', v):
            raise ValidationError("Enter a valid mobile number (10–15 digits).")
        return v

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            raise ValidationError("Please enter a valid email address.")
        if CustomUser.objects.filter(email=email).exists():
            raise ValidationError("Email already registered.")
        return email

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if password:
            if len(password) < 8:
                raise ValidationError("Password must be at least 8 characters.")
            if not re.search(r'[A-Z]', password):
                raise ValidationError("Must contain at least one uppercase letter.")
            if not re.search(r'[a-z]', password):
                raise ValidationError("Must contain at least one lowercase letter.")
            if not re.search(r'[0-9]', password):
                raise ValidationError("Must contain at least one digit.")
            if not re.search(r'[!@#$%^&*()_+\-=\[\]{};\':",./\<>?]', password):
                raise ValidationError("Must contain at least one special character.")
        return password

    def clean(self):
        cleaned = super().clean()
        pw = cleaned.get('password')
        cpw = cleaned.get('confirm_password')
        if pw and cpw and pw != cpw:
            self.add_error('confirm_password', "Passwords do not match.")
        role = cleaned.get('role')
        dept = cleaned.get('department')
        if role and dept and not dept.roles.filter(pk=role.pk).exists():
            self.add_error('department', "Select a department connected to the chosen role.")
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.username = f"{user.first_name} {user.last_name}"
        user.mobile_number = self.cleaned_data['mobile_number']
        user.set_password(self.cleaned_data['password'])
        user.role = self.cleaned_data['role']
        user.department = self.cleaned_data.get('department')
        if self.cleaned_data.get('profile_image'):
            user.profile_image = self.cleaned_data['profile_image']
        # Admin-created accounts are approved immediately
        user.is_approved = True
        user.is_superuser = False  # Safety: never grant superuser through this form
        if commit:
            user.save()
        return user
