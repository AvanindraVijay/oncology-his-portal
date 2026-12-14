document.addEventListener("DOMContentLoaded", function() {
    
    // 1. Initialise Flatpickr Datepickers
    function initDatePickers(scope) {
        const selector = scope ? scope.querySelectorAll(".date-picker") : document.querySelectorAll(".date-picker");
        if (typeof flatpickr !== "undefined") {
            flatpickr(selector, {
                dateFormat: "d/m/Y",
                allowInput: true,
                closeOnSelect: true 
            });
        }
    }
    initDatePickers();

    // 2. Prepopulate Week toxicities
    const toxicityElement = document.getElementById("toxicity-data");
    const toxicityData = toxicityElement ? JSON.parse(toxicityElement.textContent || "{}") : {};

    for (let w = 1; w <= 8; w++) {
        const txtArea = document.querySelector(`textarea[name="toxicity_week_${w}"]`);
        if (txtArea && toxicityData[`week_${w}`] !== undefined) {
            txtArea.value = toxicityData[`week_${w}`];
        }
    }

    // 3. Weekly Toxicity Tab switching
    const tabs = document.querySelectorAll(".toxicity-tab-btn");
    tabs.forEach(tab => {
        tab.addEventListener("click", function() {
            // Remove active classes
            tabs.forEach(t => t.classList.remove("active"));
            document.querySelectorAll(".toxicity-pane").forEach(p => p.classList.remove("active"));
            
            // Add active
            this.classList.add("active");
            const weekNum = this.getAttribute("data-week");
            document.getElementById(`toxicity_pane_week_${weekNum}`).classList.add("active");
        });
    });

    // 4. Dynamic Chemo toggling
    window.toggleChemoProtocol = function(show) {
        const wrapper = document.getElementById("chemo_protocol_wrapper");
        const input = document.getElementById("concurrent_chemo");
        if (show) {
            wrapper.style.display = "block";
            input.required = true;
        } else {
            wrapper.style.display = "none";
            input.required = false;
            input.value = "";
        }
    };

    // 5. Dynamic Brachytherapy toggling
    window.toggleBrachyTable = function(val) {
        const wrapper = document.getElementById("brachytherapy_fraction_wrapper");
        if (val && val !== "") {
            wrapper.style.display = "block";
        } else {
            wrapper.style.display = "none";
            // Clear brachy inputs
            wrapper.querySelectorAll("input").forEach(i => i.value = "");
        }
    };

    // 6. Add dynamic OAR Rows
    const addOarBtn = document.getElementById("add_oar_btn");
    if (addOarBtn) {
        const prescriptionTableBody = document.querySelector("#prescription_table tbody");
        addOarBtn.addEventListener("click", function() {
            const newRow = document.createElement("tr");
            newRow.className = "oar-row";
            newRow.innerHTML = `
                <td>
                    <input type="text" name="oar_name" class="form-control form-control-sm font-semibold" placeholder="e.g. Spinal Cord, Heart, Kidney" required>
                </td>
                <td>
                    <input type="text" name="oar_dose" class="form-control form-control-sm" placeholder="e.g. Max 45 Gy" required>
                </td>
                <td class="text-center">
                    <button type="button" class="btn btn-sm btn-outline-danger border-0 rounded-circle" onclick="removeRow(this)">
                        <i class="fa-solid fa-trash-can"></i>
                    </button>
                </td>
            `;
            prescriptionTableBody.appendChild(newRow);
        });
    }

    // 7. Add dynamic Brachytherapy Fraction Rows
    const addBrachyBtn = document.getElementById("add_brachy_btn");
    if (addBrachyBtn) {
        const brachyTableBody = document.querySelector("#brachytherapy_table tbody");
        addBrachyBtn.addEventListener("click", function() {
            const newRow = document.createElement("tr");
            newRow.className = "brachy-row";
            
            // Get total current rows to assign correct fraction number
            const fractionCount = brachyTableBody.querySelectorAll(".brachy-row").length + 1;
            
            newRow.innerHTML = `
                <td>
                    <div class="date-input-wrapper">
                        <input type="text" name="brachy_date[]" class="form-control form-control-sm date-picker" placeholder="DD/MM/YYYY" required>
                        <i class="fa-regular fa-calendar date-icon" style="top: 8px; right: 10px; font-size: 0.8rem;"></i>
                    </div>
                </td>
                <td>
                    <input type="number" name="brachy_fraction[]" class="form-control form-control-sm" placeholder="e.g. ${fractionCount}" value="${fractionCount}" required>
                </td>
                <td>
                    <input type="text" name="brachy_dose[]" class="form-control form-control-sm" placeholder="e.g. 7.0 Gy" required>
                </td>
                <td>
                    <input type="text" name="brachy_prescription[]" class="form-control form-control-sm" placeholder="e.g. Point A, HR-CTV D90" required>
                </td>
                <td class="text-center">
                    <button type="button" class="btn btn-sm btn-outline-danger border-0 rounded-circle" onclick="removeRow(this)">
                        <i class="fa-solid fa-trash-can"></i>
                    </button>
                </td>
            `;
            brachyTableBody.appendChild(newRow);
            initDatePickers(newRow);
        });
    }

    // 8. Row removing logic
    window.removeRow = function(btn) {
        const row = btn.closest("tr");
        if (row) {
            row.remove();
        }
    };

    // 9. Client side exact Form Validation matching the site's design error tokens
    const form = document.getElementById("radiationTherapyForm");
    if (form) {
        form.addEventListener("submit", function(e) {
            let valid = true;
            
            // Clear existing invalid states and messages
            form.querySelectorAll(".is-invalid, .is-invalid-group").forEach(el => el.classList.remove("is-invalid", "is-invalid-group"));
            form.querySelectorAll(".ncrp-field-error").forEach(el => el.remove());
            
            // Validate all visible required inputs
            form.querySelectorAll("[required]").forEach(function(el) {
                // If the element is hidden (e.g. inside a hidden container), skip it
                if (el.offsetParent === null) return;
                
                if (!el.value || el.value.trim() === "") {
                    el.classList.add("is-invalid");
                    
                    // Create field error element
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
            
            // Special Validation: Check if treatment end date is after start date
            const startDateEl = form.querySelector("[name='treatment_start_date']");
            const endDateEl = form.querySelector("[name='treatment_end_date']");
            
            if (startDateEl && endDateEl && startDateEl.value && endDateEl.value) {
                // Parse DD/MM/YYYY dates
                const parseDate = (str) => {
                    const parts = str.split('/');
                    return new Date(parts[2], parts[1] - 1, parts[0]);
                };
                
                const start = parseDate(startDateEl.value);
                const end = parseDate(endDateEl.value);
                
                if (end < start) {
                    endDateEl.classList.add("is-invalid");
                    const err = document.createElement("div");
                    err.className = "ncrp-field-error";
                    err.textContent = "End date cannot be prior to start date.";
                    endDateEl.parentNode.parentNode.appendChild(err);
                    valid = false;
                }
            }
            
            if (!valid) {
                e.preventDefault();
                // Scroll to first invalid field
                const firstError = form.querySelector(".is-invalid");
                if (firstError) {
                    firstError.scrollIntoView({ behavior: "smooth", block: "center" });
                }
            }
        });
    }
});
