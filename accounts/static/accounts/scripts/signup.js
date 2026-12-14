document.addEventListener("DOMContentLoaded", function() {
    const roleField = document.getElementById("id_role");
    const deptSelect = document.getElementById("id_department");
    if (roleField && deptSelect) {
        const deptWrapper = deptSelect.closest("p"); // or .col-6

        roleField.addEventListener("change", function () {
            const roleId = this.value;
            if (!roleId) {
                if (deptWrapper) deptWrapper.style.display = "none";
                return;
            }

            fetch(`/accounts/api/departments-for-role/${roleId}/`)
                .then(r => r.json())
                .then(data => {
                    deptSelect.innerHTML = '<option value="">-- Select Department --</option>';
                    if (data.length === 0) {
                        if (deptWrapper) deptWrapper.style.display = "none";   // Receptionist
                    } else {
                        data.forEach(d => {
                            deptSelect.innerHTML += `<option value="${d.id}">${d.name}</option>`;
                        });
                        if (deptWrapper) deptWrapper.style.display = "block";
                    }
                });
        });

        // Trigger on load
        roleField.dispatchEvent(new Event("change"));
    }

    // Profile image dynamic preview / replace / cancel logic
    const fileInput = document.getElementById('id_profile_image');
    const btnChoose = document.getElementById('btn-choose-avatar');
    const btnCancel = document.getElementById('btn-cancel-avatar');
    const avatarImg = document.getElementById('avatar-img');
    const avatarPlaceholder = document.getElementById('avatar-placeholder');

    if (btnChoose && fileInput) {
        btnChoose.addEventListener('click', function() {
            fileInput.click();
        });

        fileInput.addEventListener('change', function() {
            const file = this.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    if (avatarImg) {
                        avatarImg.src = e.target.result;
                        avatarImg.style.display = 'block';
                    }
                    if (avatarPlaceholder) {
                        avatarPlaceholder.style.display = 'none';
                    }
                    
                    // Show remove button and update choose button to replace
                    if (btnCancel) btnCancel.style.display = 'inline-flex';
                    btnChoose.innerHTML = '<i class="fa-solid fa-rotate"></i> Replace Photo';
                }
                reader.readAsDataURL(file);
            }
        });
    }

    if (btnCancel && fileInput) {
        btnCancel.addEventListener('click', function() {
            // Reset file input
            fileInput.value = '';
            if (avatarImg) {
                avatarImg.src = '';
                avatarImg.style.display = 'none';
            }
            if (avatarPlaceholder) {
                avatarPlaceholder.style.display = 'flex';
            }
            
            // Hide remove button and reset choose button text
            btnCancel.style.display = 'none';
            if (btnChoose) btnChoose.innerHTML = '<i class="fa-solid fa-camera"></i> Choose Photo';
        });
    }

    // Dynamic Validation for First Name, Last Name, Mobile Number, Email, and Password on Blur (leaving the field)
    const firstNameInput = document.getElementById("id_first_name");
    const lastNameInput = document.getElementById("id_last_name");
    const mobileNumberInput = document.getElementById("id_mobile_number");
    const emailInput = document.getElementById("id_email");
    const passwordInput = document.getElementById("id_password");
    const confirmPasswordInput = document.getElementById("id_confirm_password");

    const firstNameFeedback = document.getElementById("first_name-feedback");
    const lastNameFeedback = document.getElementById("last_name-feedback");
    const mobileNumberFeedback = document.getElementById("mobile_number-feedback");
    const emailFeedback = document.getElementById("email-feedback");
    const passwordFeedback = document.getElementById("password-feedback");
    const confirmPasswordFeedback = document.getElementById("confirm-password-feedback");

    if (emailInput) {
        emailInput.dataset.isValid = "false";
    }

    function validateFirstName(forceShowError = false) {
        const value = firstNameInput ? firstNameInput.value.trim() : "";
        if (!value) {
            if (forceShowError) showFeedback(firstNameInput, firstNameFeedback, "First name is required.", false);
            else {
                if (firstNameInput) firstNameInput.classList.remove("is-invalid");
                if (firstNameFeedback) firstNameFeedback.style.display = "none";
            }
            return false;
        }

        const nameRegex = /^[a-zA-Z]+$/;
        if (!nameRegex.test(value)) {
            showFeedback(firstNameInput, firstNameFeedback, "First name must contain only letters.", false);
            return false;
        }

        showFeedback(firstNameInput, firstNameFeedback, "", true);
        return true;
    }

    function validateLastName(forceShowError = false) {
        const value = lastNameInput ? lastNameInput.value.trim() : "";
        if (!value) {
            if (forceShowError) showFeedback(lastNameInput, lastNameFeedback, "Last name is required.", false);
            else {
                if (lastNameInput) lastNameInput.classList.remove("is-invalid");
                if (lastNameFeedback) lastNameFeedback.style.display = "none";
            }
            return false;
        }

        const nameRegex = /^[a-zA-Z]+$/;
        if (!nameRegex.test(value)) {
            showFeedback(lastNameInput, lastNameFeedback, "Last name must contain only letters.", false);
            return false;
        }

        showFeedback(lastNameInput, lastNameFeedback, "", true);
        return true;
    }

    function validateMobileNumber(forceShowError = false) {
        const value = mobileNumberInput ? mobileNumberInput.value.trim() : "";
        if (!value) {
            if (forceShowError) showFeedback(mobileNumberInput, mobileNumberFeedback, "Mobile number is required.", false);
            else {
                if (mobileNumberInput) mobileNumberInput.classList.remove("is-invalid");
                if (mobileNumberFeedback) mobileNumberFeedback.style.display = "none";
            }
            return false;
        }

        const mobileRegex = /^\d{10,15}$/;
        if (!mobileRegex.test(value)) {
            showFeedback(mobileNumberInput, mobileNumberFeedback, "Enter a valid mobile number (10 to 15 digits).", false);
            return false;
        }

        showFeedback(mobileNumberInput, mobileNumberFeedback, "", true);
        return true;
    }

    function validateEmail(forceShowError = false) {
        const value = emailInput ? emailInput.value.trim().toLowerCase() : "";
        if (!value) {
            if (forceShowError) {
                showFeedback(emailInput, emailFeedback, "Email is required.", false);
            } else {
                if (emailInput) {
                    emailInput.classList.remove("is-invalid");
                    emailInput.dataset.isValid = "false";
                }
                if (emailFeedback) emailFeedback.style.display = "none";
            }
            return false;
        }

        const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
        if (!emailRegex.test(value)) {
            showFeedback(emailInput, emailFeedback, "Please enter a valid email format.", false);
            emailInput.dataset.isValid = "false";
            return false;
        }

        // Fetch immediately on blur without debouncing
        fetch(`/accounts/api/check-email/?email=${encodeURIComponent(value)}`)
            .then(r => r.json())
            .then(data => {
                // Check if input value hasn't changed since request started
                if (emailInput.value.trim().toLowerCase() !== value) return;
                
                if (data.available) {
                    showFeedback(emailInput, emailFeedback, "", true);
                    emailInput.dataset.isValid = "true";
                } else {
                    showFeedback(emailInput, emailFeedback, data.message, false);
                    emailInput.dataset.isValid = "false";
                }
            })
            .catch(() => {
                if (emailInput.value.trim().toLowerCase() !== value) return;
                showFeedback(emailInput, emailFeedback, "Error checking email availability.", false);
                emailInput.dataset.isValid = "false";
            });
        
        return true;
    }

    function validatePassword(forceShowError = false) {
        const value = passwordInput ? passwordInput.value : "";
        if (!value) {
            if (forceShowError) {
                showFeedback(passwordInput, passwordFeedback, "Password is required.", false);
            } else {
                if (passwordInput) passwordInput.classList.remove("is-invalid");
                if (passwordFeedback) passwordFeedback.style.display = "none";
            }
            return false;
        }

        if (value.length < 8) {
            showFeedback(passwordInput, passwordFeedback, "Password must be at least 8 characters long.", false);
            return false;
        }
        if (value.length > 32) {
            showFeedback(passwordInput, passwordFeedback, "Password cannot exceed 32 characters.", false);
            return false;
        }
        if (!/[A-Z]/.test(value)) {
            showFeedback(passwordInput, passwordFeedback, "Password must contain at least one uppercase letter.", false);
            return false;
        }
        if (!/[a-z]/.test(value)) {
            showFeedback(passwordInput, passwordFeedback, "Password must contain at least one lowercase letter.", false);
            return false;
        }
        if (!/[0-9]/.test(value)) {
            showFeedback(passwordInput, passwordFeedback, "Password must contain at least one digit.", false);
            return false;
        }
        if (!/[!@#$%^&*()_+\-=\[\]{};\':\",./<>?]/.test(value)) {
            showFeedback(passwordInput, passwordFeedback, "Password must contain at least one special character.", false);
            return false;
        }

        showFeedback(passwordInput, passwordFeedback, "", true);
        
        // Also re-validate mismatch if confirm password field has value
        if (confirmPasswordInput && confirmPasswordInput.value) {
            validateConfirmPassword();
        }

        return true;
    }

    function validateConfirmPassword(forceShowError = false) {
        const passValue = passwordInput ? passwordInput.value : "";
        const confirmValue = confirmPasswordInput ? confirmPasswordInput.value : "";

        if (!confirmValue) {
            if (forceShowError) {
                showFeedback(confirmPasswordInput, confirmPasswordFeedback, "Please confirm your password.", false);
            } else {
                if (confirmPasswordInput) confirmPasswordInput.classList.remove("is-invalid");
                if (confirmPasswordFeedback) confirmPasswordFeedback.style.display = "none";
            }
            return false;
        }

        if (passValue !== confirmValue) {
            showFeedback(confirmPasswordInput, confirmPasswordFeedback, "Passwords do not match.", false);
            return false;
        }

        showFeedback(confirmPasswordInput, confirmPasswordFeedback, "", true);
        return true;
    }

    function showFeedback(inputElement, feedbackElement, message, isValid) {
        if (!inputElement || !feedbackElement) return;
        
        if (isValid) {
            inputElement.classList.remove("is-invalid");
            feedbackElement.innerHTML = "";
            feedbackElement.style.display = "none";
        } else {
            inputElement.classList.add("is-invalid");
            feedbackElement.innerHTML = message;
            feedbackElement.className = "validation-feedback invalid";
            feedbackElement.style.display = "flex";
        }
    }

    if (firstNameInput) {
        firstNameInput.addEventListener("blur", function() { validateFirstName(false); });
    }
    if (lastNameInput) {
        lastNameInput.addEventListener("blur", function() { validateLastName(false); });
    }
    if (mobileNumberInput) {
        mobileNumberInput.addEventListener("blur", function() { validateMobileNumber(false); });
    }
    if (emailInput) {
        emailInput.addEventListener("blur", function() { validateEmail(false); });
    }
    if (passwordInput) {
        passwordInput.addEventListener("blur", function() { validatePassword(false); });
    }
    if (confirmPasswordInput) {
        confirmPasswordInput.addEventListener("blur", function() { validateConfirmPassword(false); });
    }

    // Show/Hide Password Toggle
    const togglePassword = document.getElementById("toggle-password");
    const toggleConfirmPassword = document.getElementById("toggle-confirm-password");

    if (togglePassword && passwordInput) {
        togglePassword.addEventListener("click", function() {
            const type = passwordInput.getAttribute("type") === "password" ? "text" : "password";
            passwordInput.setAttribute("type", type);
            this.querySelector("i").className = type === "password" ? "fa-solid fa-eye" : "fa-solid fa-eye-slash";
        });
    }

    if (toggleConfirmPassword && confirmPasswordInput) {
        toggleConfirmPassword.addEventListener("click", function() {
            const type = confirmPasswordInput.getAttribute("type") === "password" ? "text" : "password";
            confirmPasswordInput.setAttribute("type", type);
            this.querySelector("i").className = type === "password" ? "fa-solid fa-eye" : "fa-solid fa-eye-slash";
        });
    }

    // Prevent submission if fields are invalid
    const formElement = document.querySelector("form.django-form");
    if (formElement) {
        formElement.addEventListener("submit", function(e) {
            const isFirstNameValid = validateFirstName(true);
            const isLastNameValid = validateLastName(true);
            const isMobileNumberValid = validateMobileNumber(true);
            const isPasswordValid = validatePassword(true);
            const isConfirmPasswordValid = validateConfirmPassword(true);
            
            // Trigger format error display if empty
            const isEmailFormatValid = validateEmail(true);
            const isEmailValid = emailInput ? (emailInput.dataset.isValid === "true") : false;
            
            if (!isFirstNameValid) {
                e.preventDefault();
                if (firstNameInput) firstNameInput.focus();
                return;
            }
            if (!isLastNameValid) {
                e.preventDefault();
                if (lastNameInput) lastNameInput.focus();
                return;
            }
            if (!isMobileNumberValid) {
                e.preventDefault();
                if (mobileNumberInput) mobileNumberInput.focus();
                return;
            }
            if (!isEmailFormatValid || !isEmailValid) {
                e.preventDefault();
                if (emailInput) emailInput.focus();
                return;
            }
            if (!isPasswordValid) {
                e.preventDefault();
                if (passwordInput) passwordInput.focus();
                return;
            }
            if (!isConfirmPasswordValid) {
                e.preventDefault();
                if (confirmPasswordInput) confirmPasswordInput.focus();
                return;
            }
        });
    }
});
