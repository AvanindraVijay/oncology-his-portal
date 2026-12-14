let protocolLoaded = false;

window.showProtocolModal = function(options) {
    const modalEl = document.getElementById("protocolModal");
    if (!modalEl) return;

    const titleEl = document.getElementById("protocolModalTitle");
    const bodyEl = document.getElementById("protocolModalBody");
    const footerEl = document.getElementById("protocolModalFooter");
    const headerEl = document.getElementById("protocolModalHeader");

    // Set header style/content
    headerEl.className = "modal-header text-white";
    if (options.theme === "danger") {
        headerEl.style.background = "#dc3545";
    } else if (options.theme === "warning") {
        headerEl.style.background = "#ffc107";
        headerEl.className = "modal-header text-dark";
    } else if (options.theme === "teal") {
        headerEl.style.background = "var(--icmr-teal)";
    } else {
        headerEl.style.background = "var(--icmr-blue)";
    }

    titleEl.innerHTML = `${options.icon || '<i class="fa-solid fa-circle-info me-2"></i>'}${options.title || 'Notification'}`;
    bodyEl.innerHTML = options.body || '';

    // Build footer buttons
    footerEl.innerHTML = '';
    if (options.buttons && options.buttons.length > 0) {
        options.buttons.forEach(btnSpec => {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = btnSpec.className || "btn btn-outline-secondary rounded-pill px-4";
            btn.textContent = btnSpec.text;
            if (btnSpec.style) {
                btn.style.cssText = btnSpec.style;
            }
            btn.addEventListener("click", () => {
                if (btnSpec.onClick) btnSpec.onClick();
                const inst = bootstrap.Modal.getInstance(modalEl);
                if (inst) inst.hide();
            });
            footerEl.appendChild(btn);
        });
    } else {
        // Default OK button
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "btn rounded-pill px-4 text-white";
        btn.style.background = options.theme === "danger" ? "#dc3545" : (options.theme === "warning" ? "#ffc107" : "var(--icmr-blue)");
        btn.style.border = "none";
        btn.textContent = "OK";
        btn.addEventListener("click", () => {
            const inst = bootstrap.Modal.getInstance(modalEl);
            if (inst) inst.hide();
        });
        footerEl.appendChild(btn);
    }

    const modalInst = bootstrap.Modal.getInstance(modalEl) || new bootstrap.Modal(modalEl);
    modalInst.show();
};

window.setProtocolLoaded = function(loaded) {
    protocolLoaded = loaded;
    document.getElementById("protocol_loaded_content")?.classList.toggle("is-hidden", !loaded);
    document.getElementById("save_chemotherapy_btn")?.classList.toggle("show-save-btn", loaded);
    document.getElementById("protocol_load_prompt")?.classList.toggle("is-hidden", loaded);
};

window.filterProtocols = function() {
    const tumourSelect = document.getElementById("protocol_tumour");
    const protoSelect = document.getElementById("protocol_select");
    if (!tumourSelect || !protoSelect) return;
    const selectedTumour = tumourSelect.value;

    Array.from(protoSelect.options).forEach(option => {
        if (!option.value) {
            option.hidden = false;
            option.disabled = false;
            return;
        }
        const tumourLabel = option.dataset.tumours || '';
        const show = !selectedTumour || tumourLabel === selectedTumour;
        option.hidden = !show;
        option.disabled = !show;
    });

    const previewBox = document.getElementById("protocol_preview");
    if (previewBox) {
        previewBox.style.display = "none";
    }

    if (selectedTumour) {
        const currentValue = protoSelect.value;
        const currentVisible = Array.from(protoSelect.options).find(opt => opt.value === currentValue && !opt.hidden);
        if (currentVisible) {
            protoSelect.value = currentValue;
        } else {
            const firstVisible = Array.from(protoSelect.options).find(opt => opt.value && !opt.hidden);
            protoSelect.value = firstVisible ? firstVisible.value : "";
        }
    } else {
        protoSelect.value = "";
    }

    updateProtocolPreview();
};

window.loadSelectedProtocol = function() {
    const protoSelect = document.getElementById("protocol_select");
    const protoOption = (protoSelect && protoSelect.selectedOptions.length) ? protoSelect.selectedOptions[0] : null;
    const protocolId = protoOption ? protoOption.value : '';

    if (!protocolId) {
        showProtocolModal({
            title: "Template Required",
            icon: '<i class="fa-solid fa-triangle-exclamation me-2"></i>',
            body: "Please choose a Regimen Protocol Template first.",
            theme: "danger"
        });
        return;
    }

    const form = document.getElementById("chemotherapyForm");
    const protocolDetailUrl = form ? form.dataset.protocolDetailUrl : "";
    if (!protocolDetailUrl) {
        showProtocolModal({
            title: "Error",
            icon: '<i class="fa-solid fa-circle-xmark me-2"></i>',
            body: "Protocol detail URL configuration is missing.",
            theme: "danger"
        });
        return;
    }

    const url = protocolDetailUrl.replace('/0/', `/${protocolId}/`);
    fetch(url)
        .then(response => {
            if (!response.ok) throw new Error('Protocol details not found');
            return response.json();
        })
        .then(proto => {
            showProtocolModal({
                title: "Confirm Load Protocol",
                icon: '<i class="fa-solid fa-download me-2"></i>',
                body: `Are you sure you want to load protocol <strong>"${proto.label}"</strong>? This will overwrite the current drug schedule table.`,
                theme: "teal",
                buttons: [
                    {
                        text: "Cancel",
                        className: "btn btn-outline-secondary rounded-pill px-4"
                    },
                    {
                        text: "Yes, Load Protocol",
                        className: "btn text-white rounded-pill px-4",
                        style: "background: var(--icmr-teal); border: none;",
                        onClick: () => {
                            applyProtocolData(proto);
                        }
                    }
                ]
            });
        })
        .catch(() => {
            showProtocolModal({
                title: "Error",
                icon: '<i class="fa-solid fa-circle-xmark me-2"></i>',
                body: "Unable to load protocol details. Please try again.",
                theme: "danger"
            });
        });
};

window.applyProtocolData = function(proto) {
    document.getElementById("cc_prehydr").value = proto.pre_hydration || '';
    document.getElementById("cc_posthydr").value = proto.post_hydration || '';
    document.getElementById("cc_antiemetic").value = proto.antiemetic_protocol || '';
    document.getElementById("cc_gcsf").value = proto.gcsf || '';
    document.getElementById("cc_monitor").value = proto.monitoring || '';
    document.getElementById("cc_extra").value = proto.additional_nursing || '';

    const tbody = document.getElementById("chemoRows");
    tbody.innerHTML = "";

    (proto.drugs || []).forEach(d => {
        addChemoDrugRow({
            name: d.drug || '',
            dose_m2: d.dose || '',
            calculated_dose: '',
            diluent: d.diluent || '',
            admin: d.route || '',
            freq: d.duration || '',
        });
    });

    recalcCalculatedDoses();
    setProtocolLoaded(true);
};

window.updateProtocolPreview = function() {
    const protoSelect = document.getElementById("protocol_select");
    const previewBox = document.getElementById("protocol_preview");
    if (!previewBox) return;

    const protoOption = (protoSelect && protoSelect.selectedOptions.length) ? protoSelect.selectedOptions[0] : null;
    const protocolId = protoOption ? protoOption.value : '';

    if (!protocolId) {
        previewBox.style.display = "none";
        previewBox.textContent = "";
        return;
    }

    const form = document.getElementById("chemotherapyForm");
    const protocolDetailUrl = form ? form.dataset.protocolDetailUrl : "";
    if (!protocolDetailUrl) return;

    const url = protocolDetailUrl.replace('/0/', `/${protocolId}/`);
    fetch(url)
        .then(response => {
            if (!response.ok) throw new Error('Protocol details not found');
            return response.json();
        })
        .then(proto => {
            previewBox.textContent = proto.label || proto.name || '';
            previewBox.style.display = proto.label ? "block" : "none";
        })
        .catch(() => {
            previewBox.style.display = "none";
            previewBox.textContent = "";
        });
};

window.addChemoDrugRow = function(data = null) {
    const tbody = document.getElementById("chemoRows");
    if (!tbody) return;
    const idx = tbody.querySelectorAll("tr").length + 1;
    const tr = document.createElement("tr");
    tr.className = "drug-row";
    
    tr.innerHTML = `
        <td class="text-center fw-bold text-muted cc-row-index">${idx}</td>
        <td>
            <input type="text" name="chemo_name[]" class="form-control form-control-sm" placeholder="e.g. Pembrolizumab" required value="${data ? data.name : ''}">
        </td>
        <td>
            <input type="text" name="chemo_dose_m2[]" class="form-control form-control-sm chemo-dose-param" placeholder="e.g. 200mg or 75mg/m²" required value="${data ? data.dose_m2 : ''}" oninput="recalcCalculatedDoses()">
        </td>
        <td>
            <input type="text" name="chemo_calculated_dose[]" class="form-control form-control-sm chemo-calc-input" placeholder="Calculated" required value="${data ? data.calculated_dose : ''}">
        </td>
        <td>
            <input type="text" name="chemo_diluent[]" class="form-control form-control-sm" placeholder="e.g. NS 250mL" required value="${data ? data.diluent : ''}">
        </td>
        <td>
            <input type="text" name="chemo_admin[]" class="form-control form-control-sm" placeholder="e.g. IV" required value="${data ? data.admin : 'IV'}">
        </td>
        <td>
            <input type="text" name="chemo_freq[]" class="form-control form-control-sm" placeholder="e.g. 30 mins" required value="${data ? data.freq : ''}">
        </td>
        <td class="text-center no-print">
            <button type="button" class="btn btn-sm btn-outline-danger border-0 rounded-circle" onclick="removeChemoDrugRow(this)">
                <i class="fa-solid fa-trash-can"></i>
            </button>
        </td>
    `;
    tbody.appendChild(tr);
    recalcRowIndices();
};

window.removeChemoDrugRow = function(btn) {
    const row = btn.closest("tr");
    if (row) {
        row.remove();
        recalcRowIndices();
    }
};

function recalcRowIndices() {
    const indices = document.querySelectorAll("#chemoRows .cc-row-index");
    indices.forEach((el, idx) => {
        el.textContent = idx + 1;
    });
}

window.recalcCalculatedDoses = function() {
    const wtVal = parseFloat(document.getElementById("cc_wt")?.value) || 0;
    const bsaVal = parseFloat(document.getElementById("cc_bsa")?.value) || 0;
    
    const rows = document.querySelectorAll("#chemoRows tr");
    rows.forEach(tr => {
        const doseParamEl = tr.querySelector(".chemo-dose-param");
        const calcEl = tr.querySelector(".chemo-calc-input");
        
        if (!doseParamEl || !calcEl) return;
        
        const rawVal = doseParamEl.value.trim().toLowerCase();
        if (!rawVal) {
            calcEl.value = "";
            return;
        }

        // A: Dose per BSA (e.g. 175 mg/m² or 75mg/m2)
        if (rawVal.includes("/m²") || rawVal.includes("/m2")) {
            const numericPart = parseFloat(rawVal) || 0;
            if (bsaVal > 0 && numericPart > 0) {
                const result = Math.round(numericPart * bsaVal);
                calcEl.value = result + " mg";
            } else {
                calcEl.value = "";
            }
        } 
        // B: Dose per Weight (e.g. 15 mg/kg)
        else if (rawVal.includes("/kg")) {
            const numericPart = parseFloat(rawVal) || 0;
            if (wtVal > 0 && numericPart > 0) {
                const result = Math.round(numericPart * wtVal);
                calcEl.value = result + " mg";
            } else {
                calcEl.value = "";
            }
        } 
        // C: Flat dose (e.g. 200mg or 8mg) - stays identical
        else {
            calcEl.value = doseParamEl.value;
        }
    });
};

window.startFieldVoice = function(fieldId) {
    const textarea = document.getElementById(fieldId);
    if (!textarea) return;
    
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        showProtocolModal({
            title: "Browser Support",
            icon: '<i class="fa-solid fa-microphone-slash me-2"></i>',
            body: "Speech recognition is not supported in this browser. Please try Google Chrome or MS Edge.",
            theme: "warning"
        });
        return;
    }
    
    const recognition = new SpeechRecognition();
    recognition.lang = 'en-US';
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    
    // Find dictate button elements
    const btn = document.querySelector(`button[onclick="startFieldVoice('${fieldId}')"]`);
    const originalHTML = btn ? btn.innerHTML : '';
    if (btn) {
        btn.innerHTML = '<i class="fa-solid fa-microphone-lines me-1 text-danger"></i> Listening...';
        btn.style.animation = "pulse 1s infinite";
    }
    
    recognition.start();
    
    recognition.onresult = function(event) {
        const speechToText = event.results[0][0].transcript;
        textarea.value = (textarea.value ? textarea.value.trim() + " " : "") + speechToText;
    };
    
    recognition.onspeechend = function() {
        recognition.stop();
    };
    
    recognition.onend = function() {
        if (btn) {
            btn.innerHTML = originalHTML;
            btn.style.animation = "";
        }
    };
    
    recognition.onerror = function(event) {
        console.error("Speech Recognition error: ", event.error);
        if (btn) {
            btn.innerHTML = originalHTML;
            btn.style.animation = "";
        }
        showProtocolModal({
            title: "Voice Recognition Error",
            icon: '<i class="fa-solid fa-circle-xmark me-2"></i>',
            body: "Speech Recognition error: " + event.error,
            theme: "danger"
        });
    };
};

window.clearChemoChartForm = function() {
    showProtocolModal({
        title: "Confirm Reset",
        icon: '<i class="fa-solid fa-triangle-exclamation me-2"></i>',
        body: "Are you sure you want to clear the entire form data? This will reset all chemotherapy administration parameters.",
        theme: "danger",
        buttons: [
            {
                text: "Cancel",
                className: "btn btn-outline-secondary rounded-pill px-4"
            },
            {
                text: "Yes, Clear Form",
                className: "btn text-white rounded-pill px-4",
                style: "background: #dc3545; border: none;",
                onClick: () => {
                    const form = document.getElementById("chemotherapyForm");
                    if (form) {
                        form.reset();
                        const tbody = document.getElementById("chemoRows");
                        if (tbody) tbody.innerHTML = "";
                        addChemoDrugRow();
                        setProtocolLoaded(false);
                    }
                }
            }
        ]
    });
};

function initChemoForm() {
    const form = document.getElementById("chemotherapyForm");
    if (!form) return;
    setProtocolLoaded(Boolean(form.dataset.selectedProtocol));

    document.getElementById("protocol_tumour")?.addEventListener("change", () => {
        filterProtocols();
        setProtocolLoaded(false);
    });
    document.getElementById("protocol_select")?.addEventListener("change", () => {
        updateProtocolPreview();
        setProtocolLoaded(false);
    });
    document.getElementById("load-protocol-button")?.addEventListener("click", loadSelectedProtocol);
    document.getElementById("print-chemotherapy-form")?.addEventListener("click", () => window.print());
    document.getElementById("clear-chemotherapy-form")?.addEventListener("click", clearChemoChartForm);
    document.getElementById("cc_wt")?.addEventListener("input", recalcCalculatedDoses);
    document.getElementById("cc_bsa")?.addEventListener("input", recalcCalculatedDoses);
    document.querySelectorAll(".add-chemo-row").forEach((button) => {
        button.addEventListener("click", () => addChemoDrugRow());
    });

    // 2. Initialize Date Pickers
    if (typeof flatpickr !== "undefined") {
        const today = new Date();
        const tomorrow = new Date(today);
        tomorrow.setDate(tomorrow.getDate() + 1);

        // Date of Administration (only today and tomorrow)
        flatpickr("#cc_date", {
            dateFormat: "d/m/Y",
            allowInput: true,
            closeOnSelect: true,
            minDate: "today",
            maxDate: tomorrow
        });

        // Last Cycle Date (no restrictions)
        flatpickr("#cc_last", {
            dateFormat: "d/m/Y",
            allowInput: true,
            closeOnSelect: true 
        });
    }

    // 3. Populate existing or saved session drugs
    const loadedDrugs = JSON.parse(form.dataset.loadedDrugs || "[]");

    if (loadedDrugs.length > 0) {
        loadedDrugs.forEach(d => addChemoDrugRow(d));
    } else {
        addChemoDrugRow();
    }

    const ccDate = document.getElementById("cc_date");
    const ccPrintDisplay = document.getElementById("cc-print-date-display");
    if (ccDate) {
        ccDate.addEventListener("change", function() {
            ccPrintDisplay.textContent = "Date: " + this.value;
        });
        ccPrintDisplay.textContent = "Date: " + (ccDate.value || new Date().toLocaleDateString("en-GB"));
    }

    // Bind form submit event
    form.addEventListener("submit", function(e) {
        if (!protocolLoaded) {
            e.preventDefault();
            showProtocolModal({
                title: "Protocol Required",
                icon: '<i class="fa-solid fa-triangle-exclamation me-2"></i>',
                body: "Please load a chemotherapy protocol before saving the form.",
                theme: "danger"
            });
            return;
        }
        let valid = true;
        
        // Reset states
        form.querySelectorAll(".is-invalid").forEach(el => el.classList.remove("is-invalid"));
        form.querySelectorAll(".ncrp-field-error").forEach(el => el.remove());
        
        // Check required fields
        form.querySelectorAll("[required]").forEach(function(el) {
            if (!el.value || el.value.trim() === "") {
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
            const firstError = form.querySelector(".is-invalid");
            if (firstError) {
                firstError.scrollIntoView({ behavior: "smooth", block: "center" });
            }
        }
    });

    filterProtocols();
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initChemoForm);
} else {
    initChemoForm();
}
