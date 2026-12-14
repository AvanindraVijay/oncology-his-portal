document.addEventListener("DOMContentLoaded", function() {
    // Pre-fill submitted email so the user doesn't have to retype it
    const emailInput = document.querySelector('input[name="username"]');
    if (emailInput) {
        const prefill = emailInput.getAttribute("data-prefill");
        if (prefill && prefill.trim() !== "") {
            emailInput.value = prefill;
        }
    }

    // Password visibility toggles
    document.querySelectorAll('.pwd-toggle-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const targetId = this.getAttribute('data-target');
            const input = document.getElementById(targetId);
            const icon = this.querySelector('i');
            if (!input) return;

            if (input.type === 'password') {
                input.type = 'text';
                if (icon) {
                    icon.classList.remove('fa-eye');
                    icon.classList.add('fa-eye-slash');
                }
                this.setAttribute('aria-label', 'Hide password');
            } else {
                input.type = 'password';
                if (icon) {
                    icon.classList.remove('fa-eye-slash');
                    icon.classList.add('fa-eye');
                }
                this.setAttribute('aria-label', 'Show password');
            }
        });
    });
});
