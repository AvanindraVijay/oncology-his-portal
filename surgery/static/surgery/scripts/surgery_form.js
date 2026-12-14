document.addEventListener("DOMContentLoaded", function() {
    // Init flatpickr datepicker
    if (typeof flatpickr !== "undefined") {
        flatpickr(".date-picker", {
            dateFormat: "d/m/Y",
            allowInput: true,
            closeOnSelect: true 
        });
    }

    // Handle form validation matching the site design
    const form = document.getElementById("surgeryForm");
    form.addEventListener("submit", function(e) {
        let valid = true;
        
        // Clear existing invalid states and messages
        form.querySelectorAll(".is-invalid").forEach(el => el.classList.remove("is-invalid"));
        form.querySelectorAll(".ncrp-field-error").forEach(el => el.remove());
        
        // Validate all visible required inputs
        form.querySelectorAll("[required]").forEach(function(el) {
            // Skip if hidden
            if (el.offsetParent === null) return;
            
            // If it is a radio button group (like asa_grade), check if any is selected
            if (el.type === "radio") {
                const name = el.name;
                const checkedOption = form.querySelector(`input[name="${name}"]:checked`);
                if (!checkedOption) {
                    const grid = el.closest(".selection-grid");
                    if (grid && !grid.classList.contains("is-invalid-group")) {
                        grid.classList.add("is-invalid-group");
                        const err = document.createElement("div");
                        err.className = "ncrp-field-error";
                        err.textContent = "Please select an option.";
                        grid.parentNode.appendChild(err);
                        valid = false;
                    }
                }
            } else if (!el.value || el.value.trim() === "") {
                el.classList.add("is-invalid");
                
                const err = document.createElement("div");
                err.className = "ncrp-field-error";
                err.textContent = "This field is required.";
                
                if (el.parentNode.classList.contains("date-input-wrapper")) {
                    el.parentNode.parentNode.appendChild(err);
                } else {
                    el.parentNode.appendChild(err);
                }
                valid = false;
            }
        });
        
        if (!valid) {
            e.preventDefault();
            // Scroll to first invalid field
            const firstError = form.querySelector(".is-invalid, .is-invalid-group");
            if (firstError) {
                firstError.scrollIntoView({ behavior: "smooth", block: "center" });
            }
        }
    });
});
