

document.addEventListener("DOMContentLoaded", function () {

    /* ══════════════════════════════════════════
       STATE
    ══════════════════════════════════════════ */
    const sections      = document.querySelectorAll(".form-section");
    const wizardItems   = document.querySelectorAll(".wizard-item");
    const prevBtn       = document.getElementById("prevBtn");
    const nextBtn       = document.getElementById("nextBtn");
    const submitBtn     = document.getElementById("submitBtn");
    const progressBar   = document.getElementById("progressBar");
    const stepIndicator = document.getElementById("stepIndicator");
    let currentTab = 0;

    /* ── Track "others-specify" fields that have been shown
       so their warnings survive backward navigation ── */
    const _othersShown = new Set();

    /* ── FIX 4: Track diagnosis sub-panel detail divs that are open
       so their warnings survive forward/backward navigation ── */
    const _subMethodsShown = new Map(); // id → label

    /* ── Track whether referral details panel is active ── */
    let _referralActive = false;

    /* ── UID format validators — shared between blur handlers and validateSection ── */
    const UID_VALIDATORS = {
        "aadhaar":   { test: function(v){ return /^\d{12}$/.test(v.replace(/\s/g,"")); }, msg: "Aadhaar must be exactly 12 digits." },
        "abha":      { test: function(v){ return /^\d{14}$/.test(v.replace(/\s/g,"")); }, msg: "ABHA ID must be exactly 14 digits." },
        "voter":     { test: function(v){ return /^[A-Z]{3}\d{7}$/.test(v); },           msg: "Voter ID must be 3 letters + 7 digits (e.g. ABC1234567)." },
        "passport":  { test: function(v){ return /^[A-Z]\d{7}$/.test(v); },              msg: "Passport must be 1 letter + 7 digits (e.g. A1234567)." },
        "abpmjay":   { test: function(v){ return /^[A-Z]{2}\d{9}$/.test(v); },           msg: "AB-PMJAY ID must be 2 letters + 9 digits (e.g. AB123456789)." },
        "beneficiary_health_scheme_name": { test: function(v){ return v.length >= 3; }, msg: "Beneficiary number must be at least 3 characters." },
        "others":    { test: function(v){ return v.length >= 2; },                        msg: "Please enter the identifier number (at least 2 characters)." }
    };

    /* ══════════════════════════════════════════
       FIELD-SPECIFIC ERROR MESSAGES
    ══════════════════════════════════════════ */
    const FIELD_ERRORS = {
        ri_name:                    "Institution name is required.",
        hbcr_no:                    "Patient Registry Number is required (format: YY-XXXXX).",
        department_name:            "Department name is required.",
        hospital_reg:               "Hospital Registration Number is required.",
        date_reg:                   "Date of reporting at RI is required.",
        date_of_first_diagnosis:    "Date of first diagnosis is required.",
        fname:                      "Patient first name is required.",
        dob:                        "Date of birth is required.",
        age:                        "Age is required.",
        mobile_no_1:                "Patient mobile number is required.",
        permanent_village_town_city:"Village/Town/City is required for permanent address.",
        permanent_district:         "District is required for permanent address.",
        permanent_pin_code:         "Pin code is required for permanent address.",
        permanent_state_ut:         "State/UT is required for permanent address.",
        height_cm:                  "Height (cm) is required.",
        weight_kg:                  "Weight (kg) is required.",
        longest_duration_of_symptoms: "Duration of symptoms (in months) is required.",
        icdo3_primary_site:         "ICD-O-3 Primary Site (Topography) code is required.",
        icdo3_primary_histology:    "ICD-O-3 Primary Histology (Morphology) code is required.",
        clinical_extent_of_disease_before_cancer_directed_treatment: "Clinical extent of disease is required.",
        staging_system:             "Staging system is required.",
        tnm_t:                      "TNM — T value is required (enter 888 if not applicable).",
        tnm_n:                      "TNM — N value is required (enter 888 if not applicable).",
        tnm_m:                      "TNM — M value is required (enter 888 if not applicable).",
        composite_stage:            "Composite stage is required (enter 8888 if not applicable).",
        name_of_person_completing_form: "Name of person completing the form is required.",
        date_of_completion_of_this_form: "Date of completion is required.",
        referral_facility_name:     "Referral facility name is required.",
        referral_city:              "Referral city is required.",
        referral_district:          "Referral district is required.",
        referral_pincode:           "Referral pincode is required.",
        cancer_type:                "Please select a cancer type.",
        relative_degree:            "Please select the degree of relative.",
        primary_tumor_site:         "Primary site of tumour is required.",
        age_at_diagnosis:           "Age at diagnosis is required.",
        date_of_diagnosis:          "Date of diagnosis is required.",
    };

    function getFieldError(el) {
        const name = el.name || "";
        return FIELD_ERRORS[name] || el.dataset.errorMsg || "This field is required.";
    }

    /* ══════════════════════════════════════════
       VALIDATION HELPERS
    ══════════════════════════════════════════ */
    function markInvalid(el) {
        el.classList.add("is-invalid");
        el.classList.remove("is-warning");
        el.style.removeProperty("border");
    }
    function markValid(el) {
        el.classList.remove("is-invalid");
        el.classList.remove("is-warning");
        clearFieldError(el);
        clearFieldWarning(el);
    }
    function markGroupInvalid(el) {
        if (el.classList.contains("optional-field")) return;
        el.classList.add("is-invalid-group");
    }
    function markGroupValid(el) {
        el.classList.remove("is-invalid-group");
        el.style.removeProperty("border");
        el.style.removeProperty("padding");
        clearAllGroupErrors(el);
    }

    function showFieldError(el, msg) {
        clearFieldError(el);
        clearFieldWarning(el);
        const err = document.createElement("div");
        err.className = "ncrp-field-error";
        err.textContent = msg || getFieldError(el);
        if (el.nextSibling) el.parentNode.insertBefore(err, el.nextSibling);
        else el.parentNode.appendChild(err);
    }
    function clearFieldError(el) {
        let next = el.nextSibling;
        while (next && next.nodeType === Node.TEXT_NODE) next = next.nextSibling;
        if (next && next.classList && next.classList.contains("ncrp-field-error")) next.remove();
    }

    function showFieldWarning(el, msg) {
        clearFieldWarning(el);
        clearFieldError(el);
        el.classList.add("is-warning");
        el.classList.remove("is-invalid");
        const warn = document.createElement("div");
        warn.className = "ncrp-field-warning";
        warn.textContent = msg || "Please fill this field.";
        if (el.nextSibling) el.parentNode.insertBefore(warn, el.nextSibling);
        else el.parentNode.appendChild(warn);
    }
    function clearFieldWarning(el) {
        el.classList.remove("is-warning");
        let next = el.nextSibling;
        while (next && next.nodeType === Node.TEXT_NODE) next = next.nextSibling;
        if (next && next.classList && next.classList.contains("ncrp-field-warning")) next.remove();
    }

    window.validateMobile = function (el) {
        el.dispatchEvent(new Event("input", { bubbles: false }));
    };

    function showGroupError(el, msg, tag) {
        const key = tag || el.id || el.className.split(" ")[0] || "grp";
        clearGroupError(el, key);
        const err = document.createElement("div");
        err.className = "ncrp-field-error";
        err.setAttribute("data-gerr", key);
        err.textContent = msg;
        el.parentNode.appendChild(err);
    }
    function clearGroupError(el, tag) {
        const key = tag || el.id || el.className.split(" ")[0] || "grp";
        [el, el.parentNode].forEach(function (scope) {
            if (!scope) return;
            scope.querySelectorAll("[data-gerr='" + key + "']").forEach(function (e) { e.remove(); });
        });
    }
    function clearAllGroupErrors(el) {
        [el, el.parentNode].forEach(function (scope) {
            if (!scope) return;
            scope.querySelectorAll("[data-gerr]").forEach(function (e) {
                if (scope === el || e.parentNode === el.parentNode) e.remove();
            });
        });
    }

    /* ══════════════════════════════════════════
       UID VALIDATION HELPERS
    ══════════════════════════════════════════ */
    function uidMarkGroupError(show) {
        const errDiv = document.getElementById("uid_group_error");
        if (!errDiv) return;
        errDiv.classList.toggle("visible", show);
    }
    function uidMarkWrapperInvalid(code) {
        const wrap = document.getElementById("uid_wrap_" + code);
        if (wrap) wrap.classList.add("uid-invalid");
    }
    function uidMarkWrapperValid(code) {
        const wrap = document.getElementById("uid_wrap_" + code);
        if (wrap) wrap.classList.remove("uid-invalid");
    }
    function uidClearAllWrapperErrors() {
        document.querySelectorAll(".uid-checkbox-wrapper").forEach(function (w) {
            w.classList.remove("uid-invalid");
        });
        uidMarkGroupError(false);
    }

    /* ══════════════════════════════════════════
       MASK HELPERS
    ══════════════════════════════════════════ */
    function digitsOnly(el, maxLen) {
        el.setAttribute("inputmode", "numeric"); el.setAttribute("maxlength", maxLen);
        el.addEventListener("input", function () { this.value = this.value.replace(/\D/g, "").slice(0, maxLen); });
        el.addEventListener("keypress", function (e) { if (!/\d/.test(e.key) && !["Backspace", "Delete", "Tab", "ArrowLeft", "ArrowRight"].includes(e.key)) e.preventDefault(); });
    }
    function lettersOnly(el, maxLen) {
        if (maxLen) el.setAttribute("maxlength", maxLen);
        el.addEventListener("input", function () { this.value = this.value.replace(/[^A-Za-z\s\-'.]/g, "").slice(0, maxLen || 9999); });
        el.addEventListener("keypress", function (e) { if (!/[A-Za-z\s\-'.]/.test(e.key) && !["Backspace", "Delete", "Tab", "ArrowLeft", "ArrowRight"].includes(e.key)) e.preventDefault(); });
    }
    function alphaNumeric(el, maxLen) {
        if (maxLen) el.setAttribute("maxlength", maxLen);
        el.addEventListener("input", function () { this.value = this.value.replace(/[^A-Za-z0-9\s\-\/]/g, "").slice(0, maxLen || 9999); });
    }
    function autoUpper(el) {
        el.addEventListener("input", function () { const p = this.selectionStart; this.value = this.value.toUpperCase(); try { this.setSelectionRange(p, p); } catch (e) { } });
    }
    function blurValidate(el, regex, msg) {
        el.addEventListener("blur", function () { if (this.value.length > 0 && !regex.test(this.value)) { markInvalid(this); showFieldError(this, msg); } else markValid(this); });
        el.addEventListener("input", function () { if (this.value.length === 0 || regex.test(this.value)) markValid(this); });
    }
    function applyPinMask(el) {
        digitsOnly(el, 6);
        el.setAttribute("placeholder", "6-digit PIN");
        blurValidate(el, /^\d{6}$/, "PIN code must be exactly 6 digits.");
    }
    function applyMobileMask(el) {
        digitsOnly(el, 10);
        el.addEventListener("input", function () {
            const v = this.value;
            if (v.length === 0) { markValid(this); return; }
            if (/^[12345]/.test(v)) {
                markInvalid(this); clearFieldWarning(this);
                showFieldError(this, "Mobile numbers must start with 6, 7, 8, or 9 — please check the number.");
            } else if (v.length < 10) {
                clearFieldError(this);
                showFieldWarning(this, "Incomplete number — please enter all 10 digits.");
                this.classList.remove("is-invalid");
            } else if (v.length === 10 && /^[6-9]\d{9}$/.test(v)) {
                markValid(this);
            }
        });
        el.addEventListener("blur", function () {
            const v = this.value;
            if (v.length === 0) { markValid(this); return; }
            if (!/^[6-9]\d{9}$/.test(v)) {
                markInvalid(this);
                clearFieldWarning(this);
                showFieldError(this, v.length < 10
                    ? "Incomplete number — must be exactly 10 digits."
                    : "Invalid mobile number — must start with 6–9.");
            } else { markValid(this); }
        });
    }
    function applyDurationMask(el) {
        el.setAttribute("inputmode", "numeric"); el.setAttribute("min", "0"); el.setAttribute("max", "999");
        el.addEventListener("input", function () { this.value = this.value.replace(/\D/g, "").slice(0, 3); });
    }
    function applyAgeMask(el) {
        el.setAttribute("inputmode", "numeric"); el.setAttribute("min", "0"); el.setAttribute("max", "120");
        el.addEventListener("input", function () { let v = this.value.replace(/\D/g, "").slice(0, 3); if (v && parseInt(v) > 120) v = "120"; this.value = v; });
    }
    function applyCentreCodeMask(el) {
        el.setAttribute("maxlength", 10);
        el.addEventListener("input", function () { this.value = this.value.toUpperCase().replace(/[^A-Z0-9\-]/g, "").slice(0, 10); });
    }
    function applySlideNoMask(el) {
        el.setAttribute("maxlength", 20);
        el.addEventListener("input", function () { this.value = this.value.toUpperCase().replace(/[^A-Z0-9\-\/]/g, "").slice(0, 20); });
    }
    function applyICDO3Mask(el) {
        el.setAttribute("maxlength", 10);
        el.addEventListener("input", function () { this.value = this.value.toUpperCase().replace(/[^A-Z0-9\/\.]/g, "").slice(0, 10); });
    }
    function applyICD10Mask(el) {
        el.setAttribute("maxlength", 8); el.setAttribute("placeholder", "e.g. C50.9");
        el.addEventListener("input", function () { this.value = this.value.toUpperCase().replace(/[^A-Z0-9\.]/g, "").slice(0, 8); });
    }
    function applyTNMMask(el) {
        el.setAttribute("maxlength", 6);
        el.addEventListener("input", function () { this.value = this.value.toUpperCase().replace(/[^A-Z0-9x\.]/g, "").slice(0, 6); });
    }
    function applyHeightMask(el) {
        el.setAttribute("inputmode", "numeric"); el.setAttribute("min", "30"); el.setAttribute("max", "250");
        el.addEventListener("input", function () { this.value = this.value.replace(/\D/g, "").slice(0, 3); });
    }
    function applyWeightMask(el) {
        el.setAttribute("inputmode", "decimal"); el.setAttribute("min", "1"); el.setAttribute("max", "300");
        el.addEventListener("input", function () {
            let v = this.value.replace(/[^\d.]/g, "");
            const p = v.split(".");
            if (p.length > 2) v = p[0] + "." + p.slice(1).join("");
            if (p[0]) p[0] = p[0].slice(0, 3);
            if (p[1]) p[1] = p[1].slice(0, 1);
            this.value = p.length === 2 ? p[0] + "." + p[1] : p[0];
        });
    }
    function applyHBCRMask(el) {
        el.setAttribute("placeholder", "YY-XXXXX"); el.setAttribute("maxlength", 8);
        el.addEventListener("input", function () {
            let raw = this.value.replace(/[^A-Za-z0-9\-]/g, "");
            if (raw.length >= 2 && raw[2] !== "-") {
                const yr = raw.slice(0, 2).replace(/\D/g, "");
                const rest = raw.slice(2).replace(/-/g, "");
                raw = yr + (rest.length ? "-" + rest : "");
            }
            this.value = raw.slice(0, 8);
        });
        blurValidate(el, /^\d{2}-[A-Za-z0-9]{1,5}$/, "HBCR format must be YY-XXXXX (e.g. 24-AB001).");
    }

    /* ── FIX 2 / FIX D: Aadhaar — warning while typing, HARD ERROR on blur if < 12 digits ── */
    function applyAadhaarMask(el) {
        el.setAttribute("placeholder", "XXXX XXXX XXXX");
        el.setAttribute("maxlength", 14);
        el.setAttribute("inputmode", "numeric");

        el.addEventListener("input", function () {
            const d = this.value.replace(/\D/g, "").slice(0, 12);
            const b = d.match(/.{1,4}/g);
            this.value = b ? b.join(" ") : d;
            clearFieldError(this);
            const digits = this.value.replace(/\s/g, "");
            if (digits.length === 0) {
                markValid(this);
            } else if (digits.length < 12) {
                // Amber warning while still typing — not yet a block
                showFieldWarning(this, "Aadhaar: " + digits.length + " of 12 digits entered.");
                this.classList.remove("is-invalid");
            } else if (digits.length === 12) {
                markValid(this);
            }
        });

        el.addEventListener("keypress", function (e) {
            if (!/\d/.test(e.key) && !["Backspace", "Delete", "Tab", "ArrowLeft", "ArrowRight"].includes(e.key)) e.preventDefault();
        });

        // ── Hard error on blur if still incomplete
        el.addEventListener("blur", function () {
            const d = this.value.replace(/\s/g, "");
            if (d.length > 0 && d.length !== 12) {
                clearFieldWarning(this);
                markInvalid(this);
                showFieldError(this, "Aadhaar must be exactly 12 digits (you entered " + d.length + ").");
            } else if (d.length === 12) {
                markValid(this);
            }
        });
    }

    function applyABHAMask(el) {
        el.setAttribute("placeholder", "XX XXXX XXXX XXXX"); el.setAttribute("maxlength", 17); el.setAttribute("inputmode", "numeric");
        el.addEventListener("input", function () {
            const d = this.value.replace(/\D/g, "").slice(0, 14);
            let f = d.substring(0, 2);
            if (d.length > 2) f += " " + d.substring(2, 6);
            if (d.length > 6) f += " " + d.substring(6, 10);
            if (d.length > 10) f += " " + d.substring(10, 14);
            this.value = f.trim();

            clearFieldError(this);
            const digits = this.value.replace(/\s/g, "");
            if (digits.length > 0 && digits.length < 14) {
                showFieldWarning(this, "ABHA ID: " + digits.length + " of 14 digits entered.");
                this.classList.remove("is-invalid");
            } else if (digits.length === 14) {
                markValid(this);
            }
        });
        el.addEventListener("keypress", function (e) {
            if (!/\d/.test(e.key) && !["Backspace", "Delete", "Tab", "ArrowLeft", "ArrowRight"].includes(e.key)) e.preventDefault();
        });
        el.addEventListener("blur", function () {
            const d = this.value.replace(/\s/g, "");
            if (d.length > 0 && !/^\d{14}$/.test(d)) {
                clearFieldWarning(this);
                markInvalid(this);
                showFieldError(this, "ABHA ID must be exactly 14 digits (you entered " + d.length + ").");
            } else if (d.length === 14) { markValid(this); }
        });
    }

    function applyPassportMask(el) {
        el.setAttribute("placeholder", "A1234567"); el.setAttribute("maxlength", 8);
        el.addEventListener("input", function () {
            let val = this.value.toUpperCase().replace(/[^A-Z0-9]/g, "");
            let out = "";
            for (let i = 0; i < val.length && out.length < 8; i++) {
                if (i === 0) { if (/[A-Z]/.test(val[i])) out += val[i]; }
                else { if (/[0-9]/.test(val[i])) out += val[i]; }
            }
            this.value = out;
        });
        blurValidate(el, /^[A-Z]\d{7}$/, "Passport must be 1 letter + 7 digits (e.g. A1234567).");
    }

    function applyVoterMask(el) {
        el.setAttribute("placeholder", "ABC1234567"); el.setAttribute("maxlength", 10);
        el.addEventListener("input", function () {
            let val = this.value.toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 10);
            let out = "";
            for (let i = 0; i < val.length; i++) out += i < 3 ? val[i].replace(/[^A-Z]/, "") : val[i].replace(/[^0-9]/, "");
            this.value = out;
        });
        blurValidate(el, /^[A-Z]{3}\d{7}$/, "Voter ID must be 3 letters + 7 digits.");
    }

    function applyBeneficiaryMask(el) {
        el.setAttribute("maxlength", 50);
        el.addEventListener("input", function () { this.value = this.value.replace(/[^a-zA-Z0-9 \-\/]/g, ""); });
        blurValidate(el, /^.{3,}$/, "Beneficiary number must be at least 3 characters.");
    }

    function applyABPMJAYMask(el) {
        el.setAttribute("placeholder", "AB123456789"); el.setAttribute("maxlength", 11);
        el.addEventListener("input", function () {
            let val = this.value.toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 11);
            let out = "";
            for (let i = 0; i < val.length; i++) out += i < 2 ? val[i].replace(/[^A-Z]/, "") : val[i].replace(/[^0-9]/, "");
            this.value = out;
        });
        blurValidate(el, /^[A-Z]{2}\d{9}$/, "AB-PMJAY ID must be 2 letters + 9 digits.");
    }

    function applyOthersMask(nameEl, numberEl) {
        if (nameEl) { nameEl.setAttribute("placeholder", "Identifier Type"); nameEl.setAttribute("maxlength", 50); blurValidate(nameEl, /^.{2,}$/, "Identifier type must be at least 2 characters."); }
        if (numberEl) { numberEl.setAttribute("placeholder", "Identifier Number"); numberEl.setAttribute("maxlength", 30); blurValidate(numberEl, /^.{2,}$/, "Identifier number must be at least 2 characters."); }
    }

    /* ══════════════════════════════════════════
       APPLY ALL MASKS
    ══════════════════════════════════════════ */
    function f(name) { return document.querySelector("[name='" + name + "']"); }

    if (f("ri_name")) lettersOnly(f("ri_name"), 120);
    if (f("centre_code")) applyCentreCodeMask(f("centre_code"));
    if (f("hbcr_no")) applyHBCRMask(f("hbcr_no"));
    if (f("department_name")) lettersOnly(f("department_name"), 80);
    if (f("unit_number")) alphaNumeric(f("unit_number"), 10);
    if (f("hospital_reg")) alphaNumeric(f("hospital_reg"), 30);
    ["fname", "mname", "lname"].forEach(function (n) { if (f(n)) lettersOnly(f(n), 50); });

    /* ── DOB → auto-calculate age — FIX 1: clears field on future date ── */
    const dobEl = document.getElementById("dob");
    const ageEl = document.getElementById("age");
    if (dobEl && ageEl) {
        function parseDDMMYYYY(str) {
            const p = str.split("/");
            if (p.length !== 3) return null;
            return new Date(parseInt(p[2]), parseInt(p[1]) - 1, parseInt(p[0]));
        }
        dobEl.addEventListener("change", function () {
            const raw = this.value.trim();
            if (!raw) { ageEl.value = ""; return; }
            const dob = parseDDMMYYYY(raw);
            const today = new Date(); today.setHours(0, 0, 0, 0);
            if (!dob || isNaN(dob.getTime())) {
                // Show transient error then clear — field becomes empty (required), not invalid-format
                markInvalid(this);
                showFieldError(dobEl, "Invalid date of birth format — date has been cleared.");
                this.value = "";
                ageEl.value = "";
                // Remove is-invalid after a short delay so the message is readable but navigation isn't blocked
                setTimeout(function () { clearFieldError(dobEl); dobEl.classList.remove("is-invalid"); }, 1000);
                return;
            }
            if (dob > today) {
                // Show transient error then clear — field becomes empty (required), navigation not 
                markInvalid(this);
                showFieldError(dobEl, "Date of birth cannot be in the future — date has been cleared.");
                this.value = "";
                ageEl.value = "";
                setTimeout(function () { clearFieldError(dobEl); dobEl.classList.remove("is-invalid"); }, 1000);
                return;
            }
            let age = today.getFullYear() - dob.getFullYear();
            const m = today.getMonth() - dob.getMonth();
            if (m < 0 || (m === 0 && today.getDate() < dob.getDate())) age--;
            ageEl.value = age;
            markValid(dobEl);
            markValid(ageEl);
        });
        ageEl.addEventListener("input", function () {
            if (this.value.trim() !== "") { markValid(ageEl); markValid(dobEl); }
        });
        dobEl.addEventListener("input", function () {
            if (this.value.trim() === "") ageEl.value = "";
        });
    }

    /* ── FIX C: Date of first diagnosis — block future dates, clear field ── */
    const diagDateEl = document.querySelector("[name='date_of_first_diagnosis']");
    if (diagDateEl) {
        diagDateEl.addEventListener("change", function () {
            const raw = this.value.trim();
            if (!raw) { markValid(this); return; }
            const parts = raw.split("/");
            if (parts.length !== 3) { markInvalid(this); showFieldError(this, "Invalid date format."); this.value = ""; return; }
            const d = new Date(parseInt(parts[2]), parseInt(parts[1]) - 1, parseInt(parts[0]));
            const today = new Date(); today.setHours(0, 0, 0, 0);
            if (isNaN(d.getTime())) { markInvalid(this); showFieldError(this, "Invalid date of first diagnosis."); this.value = ""; return; }
            if (d > today) {
                markInvalid(this);
                showFieldError(this, "Date of first diagnosis cannot be in the future.");
                setTimeout(function () { clearFieldError(diagDateEl); diagDateEl.classList.remove("is-invalid"); }, 1000);
                this.value = "";
            } else {
                markValid(this);
            }
        });
    }

    /* ── Date of death: future date validation ── */
    const deathInput = document.querySelector("input[name='date_of_death']");
    if (deathInput) {
        deathInput.addEventListener("change", function () {
            const selected = this._flatpickr?.selectedDates[0];
            if (!selected) return;
            const today = new Date(); today.setHours(0, 0, 0, 0); selected.setHours(0, 0, 0, 0);
            if (selected > today) { markInvalid(this); showFieldError(this, "Date of death cannot be in the future."); }
            else { markValid(this); }
        });
    }

    if (f("aadhaar_no")) applyAadhaarMask(f("aadhaar_no"));
    if (f("abha_health_id_no")) applyABHAMask(f("abha_health_id_no"));
    if (f("voter_id_no")) applyVoterMask(f("voter_id_no"));
    if (f("passport_number_no")) applyPassportMask(f("passport_number_no"));
    if (f("beneficiary_health_scheme_name_no")) applyBeneficiaryMask(f("beneficiary_health_scheme_name_no"));
    if (f("ab_pmjay_id_no")) applyABPMJAYMask(f("ab_pmjay_id_no"));
    applyOthersMask(f("other_id_name"), f("other_id_no"));

    if (f("name_of_relative")) lettersOnly(f("name_of_relative"), 80);
    if (f("house_no")) alphaNumeric(f("house_no"), 20);
    if (f("road_street_name")) alphaNumeric(f("road_street_name"), 100);
    if (f("area_locality_panchayat")) alphaNumeric(f("area_locality_panchayat"), 100);
    if (f("ward_corporation")) alphaNumeric(f("ward_corporation"), 60);
    if (f("village_city_town")) lettersOnly(f("village_city_town"), 80);
    if (f("sub_unit_district")) lettersOnly(f("sub_unit_district"), 80);
    if (f("district")) lettersOnly(f("district"), 60);

    document.querySelectorAll("[name='pin_code'],[name='permanent_pin_code'],[name='other_pin_code'],[name='referral_pincode']").forEach(applyPinMask);
    document.querySelectorAll("[name='mobile_no_1'],[name='mobile_no_2']").forEach(applyMobileMask);

    const emailEl2 = f("email");
    if (emailEl2) {
        emailEl2.setAttribute("placeholder", "example@domain.com"); emailEl2.setAttribute("maxlength", 100);
        emailEl2.addEventListener("input", function () { this.value = this.value.replace(/\s/g, ""); });
        blurValidate(emailEl2, /^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$/, "Enter a valid email address.");
    }
    if (f("duration_of_stay_years")) applyDurationMask(f("duration_of_stay_years"));
    if (f("permanent_village_town_city")) lettersOnly(f("permanent_village_town_city"), 80);
    if (f("permanent_district")) lettersOnly(f("permanent_district"), 60);
    if (f("other_village_town_city")) lettersOnly(f("other_village_town_city"), 80);
    if (f("other_district")) lettersOnly(f("other_district"), 60);
    if (f("referral_facility_name")) alphaNumeric(f("referral_facility_name"), 100);
    if (f("referral_city")) lettersOnly(f("referral_city"), 60);
    if (f("referral_district")) lettersOnly(f("referral_district"), 60);

    document.querySelectorAll("input[name$='_duration_months']").forEach(applyDurationMask);
    if (f("height_cm")) applyHeightMask(f("height_cm"));
    if (f("weight_kg")) applyWeightMask(f("weight_kg"));
    if (f("age_at_diagnosis")) applyAgeMask(f("age_at_diagnosis"));
    if (f("longest_duration_of_symptoms")) applyDurationMask(f("longest_duration_of_symptoms"));
    if (f("pathology_slide_no")) applySlideNoMask(f("pathology_slide_no"));
    if (f("icd10_tumor_site_code")) applyICD10Mask(f("icd10_tumor_site_code"));

    /* ── Fix 4: Duration in months — soft warning (recommendation) when "yes" selected ──
       For every habits/comorbidity radio group, when user picks "yes", show a warning
       on the corresponding duration input. "never/no/unknown" clears it.
       Duration is NEVER a hard required block — always a recommendation only. ── */
    (function () {
        // Collect all radio names that have a _duration_months sibling
        const durationInputs = document.querySelectorAll("input[name$='_duration_months']");
        durationInputs.forEach(function (durEl) {
            // Derive the base name: remove the _duration_months suffix
            const baseName = durEl.name.replace(/_duration_months$/, "");
            // Find all radios with this base name (yes / never or no / unknown)
            const radios = document.querySelectorAll("input[name='" + baseName + "']");
            radios.forEach(function (radio) {
                radio.addEventListener("change", function () {
                    if (this.value === "yes" && this.checked) {
                        // "yes" is now active — show recommendation warning if duration empty
                        if (durEl.value.trim() === "") {
                            showFieldWarning(durEl, "Duration (months) is recommended when habit/condition is present.");
                        }
                        // Auto-clear warning once user enters duration
                        durEl.addEventListener("input", function clearDurWarn() {
                            if (durEl.value.trim() !== "") {
                                clearFieldWarning(durEl);
                                markValid(durEl);
                                durEl.removeEventListener("input", clearDurWarn);
                            }
                        });
                    } else {
                        // "never", "no", "unknown" selected — OR "yes" was de-selected by re-click
                        // Clear duration field and any warning regardless
                        durEl.value = "";
                        clearFieldWarning(durEl);
                        markValid(durEl);
                    }
                });
            });
            // Duration field itself must never be required — remove if somehow set
            durEl.removeAttribute("required");
        });
    })();

    /* ── ICD-O-3 AUTO-FILL ── */
    function initICDO3AutoFill() {
        const primarySiteSelect      = f("icdo3_primary_site");
        const primaryHistSelect      = f("icdo3_primary_histology");
        const secondarySiteSelect    = f("icdo3_secondary_site");
        const metastasisMorphSelect  = f("icdo3_metastasis_morphology");
        const topographyDesc         = f("topography_description");
        const morphologyDesc         = f("tumor_morphology_description");
        const secondarySiteDesc      = f("secondary_site_description");
        const metastasisMorphDesc    = f("morphology_of_metastasis_description");
        const icd10Field             = f("icd10_tumor_site_code");

        function updateICD10() {
            for (const [sel] of [[primarySiteSelect, topographyDesc], [secondarySiteSelect, secondarySiteDesc]]) {
                if (sel && sel.value) {
                    const opt = sel.options[sel.selectedIndex];
                    if (opt.dataset.icd10 && opt.dataset.icd10.trim()) { if (icd10Field) icd10Field.value = opt.dataset.icd10; return; }
                }
            }
            for (const [sel] of [[primaryHistSelect, morphologyDesc], [metastasisMorphSelect, metastasisMorphDesc]]) {
                if (sel && sel.value) {
                    const opt = sel.options[sel.selectedIndex];
                    if (opt.dataset.icd10 && opt.dataset.icd10.trim()) { if (icd10Field) icd10Field.value = opt.dataset.icd10; return; }
                }
            }
            if (icd10Field) icd10Field.value = "";
        }

        const pairs = [
            [primarySiteSelect, topographyDesc],
            [primaryHistSelect, morphologyDesc],
            [secondarySiteSelect, secondarySiteDesc],
            [metastasisMorphSelect, metastasisMorphDesc]
        ];
        pairs.forEach(function ([sel, descEl]) {
            if (!sel) return;
            sel.addEventListener("change", function () {
                if (this.value && descEl) descEl.value = this.options[this.selectedIndex].dataset.description || "";
                else if (descEl) descEl.value = "";
                updateICD10();
            });
        });
    }
    initICDO3AutoFill();

    /* ── TNM masks ── */
    ["tnm_t", "tnm_n", "tnm_m"].forEach(function (n) {
        const el = f(n); if (!el) return;
        el.removeAttribute("required");
        el.style.cssText += ";-webkit-appearance:none;appearance:none;";
        applyTNMMask(el);
        el.addEventListener("input", function () { if (this.value.trim() !== "") { markValid(this); clearFieldError(this); } });
    });
    if (f("composite_stage")) { alphaNumeric(f("composite_stage"), 10); f("composite_stage").setAttribute("placeholder", "Stage or 8888 if N/A"); }
    if (f("name_of_person_completing_form")) { lettersOnly(f("name_of_person_completing_form"), 80); autoUpper(f("name_of_person_completing_form")); }
    document.querySelectorAll("input[name^='micro_specify_'],input[name^='xray_specify_'],input[name^='others_specify_']").forEach(function (el) { alphaNumeric(el, 200); });

    /* ══════════════════════════════════════════
       LIVE ERROR-CLEAR LISTENERS
    ══════════════════════════════════════════ */
    const SELF_VALIDATED = [
        "mobile_no_1", "mobile_no_2",
        "pin_code", "permanent_pin_code", "other_pin_code", "referral_pincode",
        "aadhaar_no", "abha_health_id_no", "voter_id_no",
        "passport_number_no", "ab_pmjay_id_no",
        "beneficiary_health_scheme_name_no",
        "other_id_name", "other_id_no"
    ];

    // Duration-in-months fields are always optional recommendations — skip them in generic validation
    function isDurationField(el) {
        return el.name && el.name.endsWith("_duration_months");
    }

    document.querySelectorAll("input, select, textarea").forEach(function (el) {
        ["input", "change"].forEach(function (evt) {
            el.addEventListener(evt, function () {
                if (SELF_VALIDATED.includes(el.name)) return;
                if (el.value && el.value.trim() !== "") { markValid(el); clearFieldError(el); clearFieldWarning(el); }
                if (el.type === "radio" || el.type === "checkbox") {
                    const grid = el.closest(".selection-grid");
                    if (grid) { markGroupValid(grid); clearAllGroupErrors(grid); }
                    if (el.name === "case_reg_through") { const row = document.getElementById("field6_grid"); if (row) { markGroupValid(row); clearAllGroupErrors(row); } }
                    if (el.name === "type_of_referral") { const row = document.getElementById("field7_row"); if (row) markGroupValid(row); }
                    if (el.name === "sex") { const row = document.getElementById("field12_row"); if (row) markGroupValid(row); }
                    if (el.name === "id_type") {
                        const checked = document.querySelectorAll("input[name='id_type']:checked");
                        if (checked.length > 0) uidMarkGroupError(false);
                    }
                    if (el.name === "microscopic_method_type") { const panel = document.getElementById("micro_opts"); if (panel && panel.querySelector("input[name='microscopic_method_type']:checked")) { markGroupValid(panel); clearGroupError(panel, "micro_opts"); } }
                    if (el.name === "xray_method_type") { const panel = document.getElementById("xray_opts"); if (panel && panel.querySelector("input[name='xray_method_type']:checked")) { markGroupValid(panel); clearGroupError(panel, "xray_opts"); } }
                    if (el.name === "diag_others_method_type") { const panel = document.getElementById("diag_others_section"); if (panel && panel.querySelector("input[name='diag_others_method_type']:checked")) { markGroupValid(panel); clearGroupError(panel, "diag_others_section"); } }
                }
            });
        });
    });

    document.querySelectorAll(".uid-checkbox-wrapper input[type='text']").forEach(function (el) {
        el.addEventListener("input", function () {
            const wrapper    = el.closest(".uid-checkbox-wrapper");
            const uidRow     = document.getElementById("uid_checkboxes_row");
            const cbVal      = wrapper ? wrapper.id.replace("uid_wrap_", "") : "";
            const rule       = UID_VALIDATORS[cbVal];
            const val        = el.value.trim();
            if (val === "") {
                // Empty while typing — clear errors, show format hint warning
                markValid(el);
                clearFieldError(el);
                if (wrapper) wrapper.classList.remove("uid-invalid");
            } else if (rule && !rule.test(val)) {
                // Still typing and format not yet satisfied — amber warning, not hard block
                el.classList.remove("is-invalid");
                clearFieldError(el);
                showFieldWarning(el, rule.msg);
                // Don't mark wrapper invalid while still typing
            } else {
                // Format satisfied
                markValid(el);
                clearFieldError(el);
                clearFieldWarning(el);
                if (wrapper) wrapper.classList.remove("uid-invalid");
            }
            const checked = uidRow ? uidRow.querySelectorAll("input[name='id_type']:checked") : [];
            let allValid = true;
            checked.forEach(function (cb) {
                if (cb.value === "unknown") return;
                const div = document.getElementById(cb.value + "_div");
                if (!div || div.style.display === "none") return;
                div.querySelectorAll("input[type='text']").forEach(function (inp) {
                    if (inp.classList.contains("is-invalid")) allValid = false;
                });
            });
            if (checked.length > 0 && allValid) { if (uidRow) markGroupValid(uidRow); uidMarkGroupError(false); }
        });
    });

    document.querySelectorAll('input[type="number"]').forEach(function (el) {
        ["input", "change"].forEach(function (evt) {
            el.addEventListener(evt, function () { if (this.value !== "" && this.checkValidity()) markValid(this); });
        });
    });

    /* ── FIX 3: Name of relative — warning only, never hard required ── */
    const relTypeEl = document.querySelector("[name='name_of_relative_type']");
    if (relTypeEl) {
        relTypeEl.addEventListener("change", function () {
            const nameInput = document.querySelector("[name='name_of_relative']");
            if (!nameInput) return;

            // Never make it a hard required field
            nameInput.removeAttribute("required");

            // Handle the "others" specify input for relative type
            toggleSelectOther(this, "name_of_relative_others");

            if (this.value !== "") {
                // Soft warning if name is empty
                if (nameInput.value.trim() === "") {
                    showFieldWarning(nameInput, "Name of person is recommended when a relative type is selected.");
                }
                // Auto-clear warning once user starts typing
                const clearWarnHandler = function () {
                    if (nameInput.value.trim() !== "") {
                        clearFieldWarning(nameInput);
                        markValid(nameInput);
                        nameInput.removeEventListener("input", clearWarnHandler);
                    }
                };
                nameInput.addEventListener("input", clearWarnHandler);
            } else {
                // Relative type cleared — reset name field
                nameInput.value = "";
                markValid(nameInput);
                clearFieldError(nameInput);
                clearFieldWarning(nameInput);
            }
        });
    }

    document.querySelectorAll("#micro_opts input, #xray_opts input, #diag_others_section input").forEach(function (el) {
        el.addEventListener("input", function () {
            if (el.value.trim() !== "") { markValid(el); clearFieldError(el); clearFieldWarning(el); }
        });
    });

    /* ══════════════════════════════════════════
       FIX F: Sub-panel warning helper — date, details AND upload
    ══════════════════════════════════════════ */
    function showSubMethodWarnings(detailDiv, optionLabel) {
        if (!detailDiv) return;
        const dateEl  = detailDiv.querySelector("input.date-picker, input[name*='date']");
        const textEl  = detailDiv.querySelector("input[type='text']:not([name*='date']):not(.date-picker)");
        const fileEl  = detailDiv.querySelector("input[type='file']");

        if (dateEl && !dateEl.value.trim()) {
            showFieldWarning(dateEl, "Date of procedure is recommended for " + optionLabel + ".");
        } else if (dateEl && dateEl.value.trim()) { markValid(dateEl); }

        if (textEl && !textEl.value.trim()) {
            showFieldWarning(textEl, "Details are recommended for " + optionLabel + ".");
        } else if (textEl && textEl.value.trim()) { markValid(textEl); }

        // FIX F: upload warning
        if (fileEl && !fileEl.value) {
            showFieldWarning(fileEl, "Uploading a report for " + optionLabel + " is recommended.");
        } else if (fileEl && fileEl.value) { markValid(fileEl); }
    }

    /* ══════════════════════════════════════════
       SECTION VALIDATOR
    ══════════════════════════════════════════ */
    function validateSection(section) {
        let valid = true;

        section.querySelectorAll("input:not([type='radio']):not([type='checkbox']):not([type='file']), select, textarea").forEach(function (el) {
            if (!el.offsetParent) return;
            // Skip self-validated fields and duration-months (always optional)
            if (SELF_VALIDATED.includes(el.name)) return;
            if (isDurationField(el)) return;
            const val = (el.value || "").toString().trim();

            if (val === "") {
                // If blur-validator already marked this invalid, preserve that error and block
                if (el.classList.contains("is-invalid")) {
                    const existingErr = el.nextSibling;
                    const hasMsg = existingErr && existingErr.classList && existingErr.classList.contains("ncrp-field-error");
                    if (!hasMsg) showFieldError(el, getFieldError(el));
                    valid = false;
                }
                return;
            }

            if (!el.checkValidity()) { markInvalid(el); showFieldError(el, getFieldError(el)); valid = false; }
            else { markValid(el); clearFieldError(el); }
        });

        /* ── Phone re-validate on Next press ── */
        section.querySelectorAll("[name='mobile_no_1'], [name='mobile_no_2']").forEach(function (el) {
            if (!el.offsetParent) return;
            const v = el.value.trim();
            if (v === "") return;
            if (!/^[6-9]\d{9}$/.test(v)) {
                markInvalid(el);
                showFieldError(el, "Mobile must be 10 digits starting with 6–9.");
                valid = false;
            } else { markValid(el); }
        });

        /* ── PIN re-validate on Next press ── */
        section.querySelectorAll("[name$='pin_code'], [name='referral_pincode']").forEach(function (el) {
            if (!el.offsetParent) return;
            const v = el.value.trim();
            if (v === "") return;
            if (!/^\d{6}$/.test(v)) {
                markInvalid(el);
                showFieldError(el, "PIN code must be exactly 6 digits.");
                valid = false;
            } else { markValid(el); }
        });

        /* ── UID group check: validate each selected UID against its own format ── */
        const uidRow = section.querySelector("#uid_checkboxes_row");
        if (uidRow) {
            const checkedBoxes = uidRow.querySelectorAll("input[name='id_type']:checked");

            checkedBoxes.forEach(function (cb) {
                if (cb.value === "unknown") return;
                const div = document.getElementById(cb.value + "_div");
                if (!div || div.style.display === "none") return;

                    div.querySelectorAll("input[type='text']").forEach(function (inp) {
                        if (!inp.offsetParent) return;
                        const val = inp.value.trim();

                        // Empty is always OK — user selected the checkbox but didn't fill; not a block
                        if (val === "") {
                            markValid(inp);
                            uidMarkWrapperValid(cb.value);
                            return;
                        }   

                    // Validate against UID-specific format rule
                    const rule = UID_VALIDATORS[cb.value];
                    if (rule && !rule.test(val)) {
                        markInvalid(inp);
                        clearFieldWarning(inp);
                        showFieldError(inp, rule.msg);
                        uidMarkWrapperInvalid(cb.value);
                        valid = false;
                    } else {
                        markValid(inp);
                        uidMarkWrapperValid(cb.value);
                    }
                });
            });

            if (checkedBoxes.length === 0 || valid) uidMarkGroupError(false);
        }

        /* ── Diagnosis sub-panel format check ── */
        validateDiagPanelFormatOnly("micro_opts");
        validateDiagPanelFormatOnly("xray_opts");
        validateDiagPanelFormatOnly("diag_others_section");

        /* ── TNM format ── */
        ["tnm_t", "tnm_n", "tnm_m"].forEach(function (name) {
            const el = section.querySelector("[name='" + name + "']");
            if (!el) return;
            if (el.value.trim() === "") { markValid(el); clearFieldError(el); return; }
            if (!el.checkValidity()) { markInvalid(el); showFieldError(el, "Invalid TNM format."); valid = false; }
            else { markValid(el); clearFieldError(el); }
        });

        /* ── FIX A: Re-apply "others specify" warnings ── */
        _othersShown.forEach(function (id) {
            const el = document.getElementById(id);
            if (!el || !section.contains(el)) return;
            if (el.style.display !== "none" && el.value.trim() === "") {
                showFieldWarning(el, "Please fill in the details.");
            }
        });

        /* ── Re-apply referral detail warnings if panel is active ── */
        if (_referralActive) {
            const details = document.getElementById("referral_details");
            if (details && details.style.display !== "none" && section.contains(details)) {
                details.querySelectorAll("input").forEach(function (inp) {
                    if (inp.value.trim() === "" && !inp.classList.contains("is-invalid")) {
                        const labelEl = inp.closest(".col-md-4, .col-md-3, .col-md-2")?.querySelector("label");
                        const fieldName = labelEl ? labelEl.textContent.trim() : inp.name.replace(/_/g, " ");
                        showFieldWarning(inp, fieldName + " is recommended for referred patients.");
                    }
                });
            }
        }

        return valid;
    }

    function validateDiagPanelFormatOnly(panelId) {
        const panel = document.getElementById(panelId);
        if (!panel || panel.style.display === "none") return true;
        let panelValid = true;
        panel.querySelectorAll("input[type='text']").forEach(function (inp) {
            if (inp.offsetParent === null) return;
            const val = inp.value.trim();
            if (val === "") { markValid(inp); clearFieldError(inp); return; }
            if (!inp.checkValidity()) { markInvalid(inp); showFieldError(inp, "Invalid format."); panelValid = false; }
            else { markValid(inp); clearFieldError(inp); }
        });
        return panelValid;
    }

    function scrollToFirstInvalid(section) {
        const first = section.querySelector(".is-invalid") || section.querySelector(".is-invalid-group") || section.querySelector(".uid-invalid");
        if (first) first.scrollIntoView({ behavior: "smooth", block: "center" });
    }

    /* ══════════════════════════════════════════
       WIZARD NAVIGATION
    ══════════════════════════════════════════ */
    function showTab(n) {
        sections.forEach(function (s) { s.style.display = "none"; s.classList.remove("active"); });
        sections[n].style.display = "block";
        sections[n].classList.add("active");

        prevBtn.style.display    = n === 0 ? "none" : "inline-block";
        nextBtn.style.display    = n === sections.length - 1 ? "none" : "inline-block";
        submitBtn.style.display  = n === sections.length - 1 ? "inline-block" : "none";

        wizardItems.forEach(function (item, i) {
            item.classList.remove("active", "completed");
            if (i < n) item.classList.add("completed");
            if (i === n) item.classList.add("active");
        });
        if (progressBar)   progressBar.style.width = ((n + 1) / sections.length * 100) + "%";
        if (stepIndicator) stepIndicator.innerText = "Step " + (n + 1) + " of " + sections.length;

        window.scrollTo({ top: 0, behavior: "smooth" });

        /* ── FIX A: Re-apply "others specify" warnings on navigation ── */
        _othersShown.forEach(function (id) {
            const el = document.getElementById(id);
            if (!el || !sections[n].contains(el)) return;
            if (el.style.display !== "none" && el.value.trim() === "") {
                showFieldWarning(el, "Please fill in the details.");
            }
        });

        /* ── FIX 4: Re-apply diagnosis sub-panel warnings on navigation ── */
        _subMethodsShown.forEach(function (label, id) {
            const el = document.getElementById(id);
            if (!el || el.style.display === "none") return;
            if (!sections[n].contains(el)) return;
            showSubMethodWarnings(el, label);
        });

        /* ── Re-apply referral warnings on navigation ── */
        if (_referralActive) {
            const details = document.getElementById("referral_details");
            if (details && details.style.display !== "none" && sections[n].contains(details)) {
                details.querySelectorAll("input").forEach(function (inp) {
                    if (inp.value.trim() === "" && !inp.classList.contains("is-invalid")) {
                        const labelEl = inp.closest(".col-md-4, .col-md-3, .col-md-2")?.querySelector("label");
                        const fieldName = labelEl ? labelEl.textContent.trim() : inp.name.replace(/_/g, " ");
                        showFieldWarning(inp, fieldName + " is recommended for referred patients.");
                    }
                });
            }
        }
    }

    window.nextPrev = function (n) {
        if (n === 1) {
            const ok = validateSection(sections[currentTab]);
            if (!ok) { scrollToFirstInvalid(sections[currentTab]); return false; }
        }
        sections[currentTab].classList.remove("active");
        sections[currentTab].style.display = "none";
        currentTab += n;
        if (currentTab >= sections.length) { document.getElementById("ncrpForm").submit(); return false; }
        showTab(currentTab);
    };

    /* ══════════════════════════════════════════
       UI TOGGLE HANDLERS
    ══════════════════════════════════════════ */
    document.querySelectorAll('input[type="radio"]').forEach(function (radio) {
        radio.addEventListener("click", function () {
            if (this.previousValue === "true") {
                this.checked = false;
                this.previousValue = "false";
                this.dispatchEvent(new Event("change", { bubbles: true }));
            } else {
                document.querySelectorAll('input[name="' + this.name + '"]').forEach(function (r) { r.previousValue = "false"; });
                this.checked = true;
                this.previousValue = "true";
            }
        });
    });

    /* ── FIX A: toggleOther — track in _othersShown ── */
    window.toggleOther = function (radio, targetId) {
        const box = document.getElementById(targetId); if (!box) return;
        const selected = document.querySelector('input[name="' + radio.name + '"]:checked');
        if (selected && selected.value === "other") {
            box.style.display = "block";
            box.setAttribute("required", "required");
            box.focus();
            _othersShown.add(targetId);
            if (box.value.trim() === "") {
                showFieldWarning(box, "Please specify — this field is required.");
            }
        } else {
            box.style.display = "none";
            box.removeAttribute("required");
            box.value = "";
            markValid(box); clearFieldError(box);
            _othersShown.delete(targetId);
        }
    };

    /* ── FIX A: toggleSelectOther — track in _othersShown ── */
    window.toggleSelectOther = function (select, inputId) {
        const input = document.getElementById(inputId); if (!input) return;
        if (select.value === "other") {
            input.style.display = "block";
            input.required = true;
            input.focus();
            _othersShown.add(inputId);
            if (input.value.trim() === "") {
                showFieldWarning(input, "Please specify — this field is required.");
            }
        } else {
            input.style.display = "none";
            input.required = false;
            input.value = "";
            markValid(input); clearFieldError(input);
            _othersShown.delete(inputId);
        }
    };

    /* ── FIX B: toggleReferral — immediate warning on facility fields ── */
    window.toggleReferral = function () {
        const details = document.getElementById("referral_details");
        const inputs  = details.querySelectorAll("input");
        const sel     = document.querySelector('input[name="type_of_referral"]:checked');
        if (sel && (sel.value === "other_hospital_health_facility" || sel.value === "screen_detected")) {
            details.style.display = "block";
            _referralActive = true;
            inputs.forEach(function (inp) {
                if (inp.value.trim() === "") {
                    const labelEl = inp.closest(".col-md-4, .col-md-3, .col-md-2")?.querySelector("label");
                    const fieldName = labelEl ? labelEl.textContent.trim() : inp.name.replace(/_/g, " ");
                    showFieldWarning(inp, fieldName + " is recommended for referred patients.");
                }
            });
        } else {
            details.style.display = "none";
            _referralActive = false;
            inputs.forEach(function (inp) {
                inp.value = "";
                markValid(inp); clearFieldError(inp); clearFieldWarning(inp);
            });
        }
    };

    window.toggleComorbiditiesOthers = function (radio) {
        const box = document.getElementById("comorbidities_others_specify");
        if (!box) return;
        if (radio.value === "yes" && radio.checked) {
            box.style.display = "block";
            box.focus();
            _othersShown.add("comorbidities_others_specify");  // track so warning persists
            if (box.value.trim() === "") {
                showFieldWarning(box, "Please specify the other co-morbidity.");
            }
            // Auto-clear warning once user types
            box.addEventListener("input", function clearComorWarn() {
                if (box.value.trim() !== "") {
                    clearFieldWarning(box);
                    markValid(box);
                    box.removeEventListener("input", clearComorWarn);
                }
            });
        } else {
            box.style.display = "none";
            box.value = "";
            markValid(box);
            clearFieldError(box);
            clearFieldWarning(box);
            _othersShown.delete("comorbidities_others_specify");  // untrack
        }
    };

    window.toggleTx = function (show, id) {
        const el = document.getElementById(id);
        if (el) el.style.display = show ? "block" : "none";
    };

    /* ── FIX 2 / FIX D: UID reveal — warning on reveal, hard error on bad blur ── */
    var UID_FORMAT_WARNINGS = {
        "aadhaar":   "Format: XXXX XXXX XXXX — 12 digits required.",
        "abha":      "Format: XX XXXX XXXX XXXX — 14 digits required.",
        "passport":  "Format: A1234567 — 1 letter + 7 digits.",
        "voter":     "Format: ABC1234567 — 3 letters + 7 digits.",
        "abpmjay":   "Format: AB123456789 — 2 letters + 9 digits.",
        "others":    "Please enter the identifier type and number."
    };

    window.toggleIdInput = function (checkbox, divId) {
        const div = document.getElementById(divId); if (!div) return;
        div.style.display = checkbox.checked ? "block" : "none";

        if (checkbox.checked) {
            div.querySelectorAll("input").forEach(function (i) {
                if (i.value.trim() === "") {
                    // Show amber warning on reveal
                    const msg = UID_FORMAT_WARNINGS[checkbox.value] || "Please fill in this field.";
                    showFieldWarning(i, msg);
                }
                // Escalate to hard error on blur if still invalid
                // Hard error on blur if filled but wrong format
                i.addEventListener("blur", function handleUIDBlur() {
                    const val = i.value.trim();
                    if (val === "") {
                        // Empty is fine — clear any warning and leave
                        clearFieldWarning(i);
                        markValid(i);
                        uidMarkWrapperValid(checkbox.value);
                        return;
                    }
                    const rule = UID_VALIDATORS[checkbox.value];
                    if (rule && !rule.test(val)) {
                        clearFieldWarning(i);
                        markInvalid(i);
                        showFieldError(i, rule.msg);
                        uidMarkWrapperInvalid(checkbox.value);
                    } else {
                        markValid(i);
                        clearFieldError(i);
                        clearFieldWarning(i);
                        uidMarkWrapperValid(checkbox.value);
                    }
                });
            });
        } else {
            div.querySelectorAll("input").forEach(function (i) {
                i.value = "";
                markValid(i); clearFieldError(i); clearFieldWarning(i);
            });
            uidMarkWrapperValid(checkbox.value);
        }

        const anyChecked = document.querySelector("input[name='id_type']:checked");
        if (anyChecked) uidMarkGroupError(false);
    };

    window.handleFamilyClick = function (radio) {
        const details = document.getElementById("family_details");
        const inputs  = details.querySelectorAll("input, select");
        if (radio.value === "yes" && radio.checked) {
            details.style.display = "block";
            inputs.forEach(function (el) { if (el.offsetParent !== null) el.setAttribute("required", "required"); });
        } else {
            details.style.display = "none";
            inputs.forEach(function (el) {
                el.removeAttribute("required"); el.value = "";
                markValid(el); clearFieldError(el);
            });
            const othersBox = document.getElementById("relative_degree_others");
            if (othersBox) {
                othersBox.style.display = "none"; othersBox.value = "";
                othersBox.removeAttribute("required");
                markValid(othersBox); clearFieldError(othersBox);
            }
        }
    };

    window.toggleSubDiag = function (checkbox, id) {
        const el = document.getElementById(id);
        if (el) el.style.display = checkbox.checked ? "block" : "none";
        updateLaterMicroscopic();
    };

    /* ── FIX 4: toggleSubMethod — track in _subMethodsShown, warnings persist ── */
    window.toggleSubMethod = function (checkbox, id) {
        const el = document.getElementById(id); if (!el) return;
        const label = checkbox.closest(".sub-diag-item")
            ?.querySelector(".sub-diag-label")?.textContent?.trim() || checkbox.value;

        el.style.display = checkbox.checked ? "block" : "none";

        if (checkbox.checked) {
            _subMethodsShown.set(id, label);   // ← track with label
            showSubMethodWarnings(el, label);
        } else {
            _subMethodsShown.delete(id);        // ← untrack
            el.querySelectorAll("input[type='text'], input.date-picker").forEach(function (i) {
                i.value = ""; markValid(i); clearFieldError(i); clearFieldWarning(i);
            });
            el.querySelectorAll("input[type='file']").forEach(function (i) {
                i.value = ""; markValid(i); clearFieldError(i); clearFieldWarning(i);
            });
        }
    };

    window.handleDiagnosisChange = function (checkbox) {
        if (checkbox.value === "microscopic")   toggleSubDiag(checkbox, "micro_opts");
        if (checkbox.value === "x_ray_imaging") toggleSubDiag(checkbox, "xray_opts");
        if (checkbox.value === "others")        toggleSubDiag(checkbox, "diag_others_section");
        const diagGrid = document.getElementById("diagnosis_method_grid");
        if (diagGrid && diagGrid.querySelector("input:checked")) { markGroupValid(diagGrid); clearGroupError(diagGrid, "diagGrid"); }
        updateLaterMicroscopic();
    };

    function updateLaterMicroscopic() {
        const micro = document.querySelector('input[name="method_of_diagnosis"][value="microscopic"]');
        const any   = document.querySelector('input[name="method_of_diagnosis"]:checked');
        const later = document.getElementById("later_micro_confirmation");
        if (later) later.style.display = (any && !(micro && micro.checked)) ? "block" : "none";
    }

    window.toggleLaterality = function (radio) {
        const div    = document.getElementById("laterality_paired_div");
        const inputs = div.querySelectorAll('input[type="radio"]');
        if (radio.dataset.paired === "true") {
            div.style.display = "block";
            inputs.forEach(function (i) { i.setAttribute("required", "required"); });
        } else {
            div.style.display = "none";
            inputs.forEach(function (i) { i.removeAttribute("required"); i.checked = false; });
        }
    };

    window.toggleDeathDate = function (select) {
        const container = document.getElementById("death_date_container");
        const input     = document.getElementById("date_of_death_input");
        if (!container || !input) return;
        if (select.value === "death") {
            container.style.display = "block";
            input.setAttribute("data-required", "true");
        } else {
            container.style.display = "none";
            input.removeAttribute("data-required");
            input.value = "";
        }
    };

    window.toggleAllDetails = function (select, detailId) {
        const div = document.getElementById(detailId);
        if (select.value !== "" && select.value !== null) {
            div.style.display = "block";
            const textBox = div.querySelector(".other-specify-input");
            if (textBox) { textBox.style.display = "block"; textBox.focus(); }
        } else {
            div.style.display = "none";
        }
    };

    /* ══════════════════════════════════════════
       INIT
    ══════════════════════════════════════════ */
    if (typeof flatpickr !== "undefined") {
        flatpickr(".date-picker", { dateFormat: "d/m/Y", allowInput: true, closeOnSelect: true });
    }

    if (typeof bootstrap !== 'undefined') {
        document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(function (el) {
            new bootstrap.Tooltip(el);
        });
    }

    window.addEventListener("load", function () {
        const nameInput = document.getElementById("person_name");
        if (nameInput) nameInput.value = nameInput.value.toUpperCase();

        function fillTodayIfEmpty(id) {
            const el = document.getElementById(id); if (!el || el.value) return;
            const d = new Date();
            const dd = String(d.getDate()).padStart(2, "0");
            const mm = String(d.getMonth() + 1).padStart(2, "0");
            el.value = dd + "/" + mm + "/" + d.getFullYear();
        }
        fillTodayIfEmpty("date_reg");
        fillTodayIfEmpty("completion_date");

        // Trigger change events on load to initialize any conditional sub-panels for pre-filled edit forms
        document.querySelectorAll('input[type="radio"]:checked, input[type="checkbox"]:checked, select').forEach(function(el) {
            el.dispatchEvent(new Event("change", { bubbles: true }));
        });
    });

    showTab(0);

    /* ── TNM input-group layout + file warning display fix ── */
    (function () {
        const style = document.createElement("style");
        style.textContent = [
            ".input-group { flex-wrap: wrap; }",
            "[name='tnm_t'] ~ .ncrp-field-error, [name='tnm_n'] ~ .ncrp-field-error, [name='tnm_m'] ~ .ncrp-field-error { width: 100%; margin-top: 2px; }",
            "[name='tnm_t']:required, [name='tnm_n']:required, [name='tnm_m']:required { box-shadow: none !important; outline: none !important; }",
            "input[type='file'] + .ncrp-field-warning { display: flex; }",
            "input[type='file'] + .ncrp-field-error   { display: flex; }"
        ].join("\n");
        document.head.appendChild(style);
    })();

    if (document.getElementById("appoint_doctor_select")) {
        showAppointDoctorCard();
    }

});


window.showAppointDoctorCard = function () {
    var sel    = document.getElementById("appoint_doctor_select");
    var card   = document.getElementById("appoint_doctor_profile_card");
    var empty  = document.getElementById("appoint_doc_empty_state");
    var errDiv = document.getElementById("appoint_doctor_error");
    if (!sel) return;

    var opt = sel.options[sel.selectedIndex];

    if (!sel.value || !opt || !opt.value) {
        if (card)  card.style.display  = "none";
        if (empty) empty.style.display = "flex";
        if (errDiv) errDiv.style.display = "none";
        return;
    }

    var rawName = (opt.dataset.name || "").trim();
    var role    = (opt.dataset.role || "").trim();
    var dept    = (opt.dataset.dept || "").trim();

    if (!rawName) rawName = opt.text.split("—")[0].trim();

    var displayName = /^dr\.?\s/i.test(rawName) ? rawName : "Dr. " + rawName;
    var nameParts   = rawName.replace(/^dr\.?\s*/i, "").trim().split(/\s+/);
    var initials    = nameParts.slice(0, 2).map(function (p) { return p.charAt(0).toUpperCase(); }).join("");

    var imageUrl = (opt.dataset.image || "").trim();
    var avatarEl = document.getElementById("appoint_doc_avatar");
    if (avatarEl) {
        if (imageUrl) {
            avatarEl.innerHTML = '<img src="' + imageUrl + '" alt="Doctor" style="width:100%;height:100%;object-fit:cover;">';
        } else {
            avatarEl.textContent = initials || "DR";
        }
    }

    var setText = function (id, val) { var el = document.getElementById(id); if (el) el.textContent = val; };
    setText("appoint_doc_name",        displayName);
    setText("appoint_doc_role",        role || "Physician");
    setText("appoint_doc_dept",        dept || "");
    setText("appoint_doc_dept_detail", dept || "—");
    setText("appoint_doc_role_detail", role || "—");

    if (errDiv) errDiv.style.display = "none";
    sel.classList.remove("is-invalid");
    if (empty) empty.style.display = "none";
    if (card)  card.style.display  = "block";
};

window.clearAppointDoctorCard = function () {
    var sel   = document.getElementById("appoint_doctor_select");
    var card  = document.getElementById("appoint_doctor_profile_card");
    var empty = document.getElementById("appoint_doc_empty_state");
    if (sel)   sel.value = "";
    if (card)  card.style.display  = "none";
    if (empty) empty.style.display = "flex";
};

window.toggleTxRow = function(cb) {
    const row = cb.closest("tr");
    if (!row) return;

    if (cb.checked) {
        row.classList.remove("tx-row-disabled");
        row.querySelectorAll("input, select").forEach(function(el) {
            if (el === cb) return; // don't disable the checkbox itself
            el.disabled = false;
        });
        // Re-initialise flatpickr on any date inputs that were disabled
        if (typeof flatpickr !== "undefined") {
            row.querySelectorAll(".date-picker").forEach(function(el) {
                if (!el._flatpickr) flatpickr(el, { dateFormat: "d/m/Y", allowInput: true, closeOnSelect: true });
            });
        }
    } else {
        row.classList.add("tx-row-disabled");
        row.querySelectorAll("input, select").forEach(function(el) {
            if (el === cb) return;
            el.disabled = true;
            el.value = "";
            // clear any validation state
            el.classList.remove("is-invalid", "is-warning");
        });
    }
};

window.addOtherTreatmentRow = function(type) {
    const nameInput = document.querySelector(`input[name="${type}_other_treatment_name"]`);
    if (!nameInput) return;
    const tableBody = nameInput.closest("tbody");
    if (!tableBody) return;

    const intentionOpts = document.querySelector(`select[name="others_${type}_intention"]`);
    const roleOpts      = document.querySelector(`select[name="others_${type}_role"]`);

    // Build intention options HTML from the existing select
    function cloneSelectHTML(sel) {
        if (!sel) return '<option value="">Select</option>';
        return Array.from(sel.options).map(o =>
            `<option value="${o.value}">${o.textContent}</option>`
        ).join('');
    }

    const newRow = document.createElement('tr');
    newRow.setAttribute('data-extra-row', type);
    newRow.innerHTML = `
        <td class="text-center align-middle">
            <input type="checkbox" class="tx-select-cb" onchange="toggleTxRow(this)" checked>
        </td>
        <td>
            <div class="d-flex align-items-center gap-2">
                <span class="fw-bold text-nowrap">Others:</span>
                <input type="text" class="form-control form-control-sm" name="${type}_other_treatment_name" placeholder="Specify..." required>
            </div>
        </td>
        <td>
            <select class="form-select form-select-sm" name="others_${type}_intention">
                ${cloneSelectHTML(intentionOpts)}
            </select>
        </td>
        <td>
            <select class="form-select form-select-sm" name="others_${type}_role">
                ${cloneSelectHTML(roleOpts)}
            </select>
        </td>
        <td>Not Applicable</td>
        <td><div class="date-input-wrapper"><input type="text" class="form-control form-control-sm date-picker" name="${type}_other_date"><i class="fa-regular fa-calendar date-icon"></i></div></td>
        <td><div class="date-input-wrapper"><input type="text" class="form-control form-control-sm date-picker" name="${type}_other_start"><i class="fa-regular fa-calendar date-icon"></i></div></td>
        <td><div class="date-input-wrapper"><input type="text" class="form-control form-control-sm date-picker" name="${type}_other_end"><i class="fa-regular fa-calendar date-icon"></i></div></td>
    `;

    tableBody.appendChild(newRow);

    if (typeof flatpickr !== "undefined") {
        newRow.querySelectorAll(".date-picker").forEach(function(el) {
            flatpickr(el, { dateFormat: "d/m/Y", allowInput: true, closeOnSelect: true });
        });
    }

    // Show the Remove button now that there's at least one extra row
    const removeBtn = document.getElementById(`${type}_remove_btn`);
    if (removeBtn) removeBtn.style.display = 'inline-block';
};

window.removeLastOtherRow = function(type) {
    // Only remove rows marked as extra (data-extra-row), never the original row
    const extraRows = document.querySelectorAll(`tr[data-extra-row="${type}"]`);
    if (extraRows.length === 0) return;

    extraRows[extraRows.length - 1].remove();

    // Hide the Remove button if no extra rows remain
    const remaining = document.querySelectorAll(`tr[data-extra-row="${type}"]`);
    const removeBtn = document.getElementById(`${type}_remove_btn`);
    if (removeBtn && remaining.length === 0) removeBtn.style.display = 'none';
};

