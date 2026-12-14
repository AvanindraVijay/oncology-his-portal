// day_care.js
// Reads all dynamic data from the embedded JSON config block
let DC = {};
try {
    const configEl = document.getElementById('day-care-config');
    if (configEl) {
        DC = JSON.parse(configEl.textContent);
    } else {
        console.error("day-care-config element not found!");
    }
} catch (e) {
    console.error("Failed to parse DC config:", e);
}

const URLS = DC.urls || {};
let registeredPatients = DC.registeredPatients || [];
let registeredUnits = DC.registeredUnits || [];
let registeredRoutes = DC.registeredRoutes || [];
let dbDayCareEntries = DC.dayCareEntries || [];
let dcSearchDropdown = null;

// Instantly clean query parameters from the address bar URL
if (window.location.search) {
    window.history.replaceState({}, '', window.location.pathname);
}

// Global handles mapping to requirement names in demo HTML
window.saveDCAdmission = function () {
    const form = document.getElementById("daycareRegisterForm");
    const patientId = document.getElementById("target_patient_id").value;
    const admissionDateStr = document.getElementById("dc_form_date").value;
    const editEntryId = document.getElementById("edit_entry_id").value;

    if (!patientId) {
        alert("Please search and select a patient before saving the drug administration entry.");
        return;
    }

    // Validation for single entry per patient per day
    if (form && patientId && !editEntryId) {
        let isoCheckDate = admissionDateStr;
        if (admissionDateStr.includes('/')) {
            const parts = admissionDateStr.split('/');
            isoCheckDate = `${parts[2]}-${parts[1]}-${parts[0]}`;
        }

        const existingEntry = dbDayCareEntries.find(entry =>
            entry.patient_id == patientId &&
            entry.admission_date === isoCheckDate
        );

        if (existingEntry) {
            alert("This patient already has a drug administration logged for this date.\n\nYou cannot create multiple entries on the same day. Please click the Edit (pencil) button on their existing entry to make changes.");
            return;
        }
    }

    if (form) {
        form.requestSubmit();
    }
};

window.showDrugsModal = function (id) {
    const content = document.getElementById('drugs_details_' + id).innerHTML;
    document.getElementById('drugsAdministeredModalBody').innerHTML = content;
    try {
        const modal = new bootstrap.Modal(document.getElementById('drugsAdministeredModal'));
        modal.show();
    } catch (e) {
        alert("Drugs Administered Details:\n\n" + document.getElementById('drugs_details_' + id).innerText);
    }
};

window.deleteDCEntry = function (entryId) {
    if (!confirm('Are you sure you want to delete this drug administration entry?')) {
        return false;
    }

    const form = document.createElement('form');
    form.method = 'POST';
    form.action = URLS.deleteDaycareEntry.replace(/\/[^/]+\/$/, '/' + entryId + '/');

    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]').value;
    const csrfInput = document.createElement('input');
    csrfInput.type = 'hidden';
    csrfInput.name = 'csrfmiddlewaretoken';
    csrfInput.value = csrfToken;
    form.appendChild(csrfInput);

    document.body.appendChild(form);
    form.submit();
    return false;
};

document.addEventListener("DOMContentLoaded", function () {

    const isReload = performance.getEntriesByType('navigation')[0]?.type === 'reload';
    const savedDateStr = isReload ? sessionStorage.getItem('daycareDate') : null;
    let activeDate;
    if (savedDateStr) {
        activeDate = new Date(savedDateStr + "T00:00:00");
    } else {
        activeDate = new Date(DC.selectedDate + "T00:00:00");
        sessionStorage.removeItem('daycareDate');
    }
    const dateInput = document.getElementById("dc_view_date");
    const datePostInput = document.getElementById("admission_date_post");
    const searchInput = document.getElementById("dc_pat_search");

    // 3. Init Flatpickr selector
    let flatpickerInstance = null;
    if (typeof flatpickr !== "undefined") {
        const today = new Date();
        const tomorrow = new Date(today);
        tomorrow.setDate(tomorrow.getDate() + 1);

        flatpickr("#dc_form_date", {
            dateFormat: "Y-m-d",
            defaultDate: today,
            allowInput: true,
            minDate: "today",
            maxDate: tomorrow
        });
        const viewDateEl = document.getElementById("dc_view_date");
        if (viewDateEl) {
            flatpickerInstance = flatpickr("#dc_view_date", {
                dateFormat: "d-m-Y",
                defaultDate: activeDate,
                allowInput: true,
                onChange: function (selectedDates) {
                    if (selectedDates.length > 0) {
                        fetchDailyRegistry(selectedDates[0]);
                    }
                }
            });
        }
    }

    // Helper to format date to YYYY-MM-DD
    function getISODateString(dateObj) {
        const y = dateObj.getFullYear();
        const m = String(dateObj.getMonth() + 1).padStart(2, '0');
        const d = String(dateObj.getDate()).padStart(2, '0');
        return `${y}-${m}-${d}`;
    }

    // Global handle to load date from selector input change
    window.loadDCDate = function () {
        const dateVal = dateInput.value;
        if (!dateVal) return;

        let parsedDate = null;
        if (dateVal.includes('-')) {
            const parts = dateVal.split('-');
            if (parts[0].length === 4) {
                parsedDate = new Date(parts[0], parts[1] - 1, parts[2]);
            } else {
                parsedDate = new Date(parts[2], parts[1] - 1, parts[0]);
            }
        } else if (dateVal.includes('/')) {
            const parts = dateVal.split('/');
            if (parts[2].length === 4) {
                parsedDate = new Date(parts[2], parts[1] - 1, parts[0]);
            }
        }

        if (parsedDate && !isNaN(parsedDate.getTime())) {
            fetchDailyRegistry(parsedDate);
        }
    };

    function fetchDailyRegistry(dateObj) {
        const isoStr = getISODateString(dateObj);

        const tbody = document.getElementById("dc_register_tbody");
        tbody.innerHTML = `<tr><td colspan="9" class="text-center text-muted py-4 font-semibold"><i class="fa-solid fa-spinner fa-spin me-2"></i> Loading data...</td></tr>`;

        fetch(URLS.apiDaycareEntries + '?date=' + isoStr, {
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'Accept': 'application/json'
            }
        })
            .then(response => {
                if (!response.ok) {
                    return response.text().then(text => {
                        throw new Error("HTTP " + response.status + ": " + text);
                    });
                }
                return response.json();
            })
            .then(data => {
                if (data.entries) {
                    dbDayCareEntries = data.entries;
                    activeDate = dateObj;
                    if (flatpickerInstance) {
                        flatpickerInstance.setDate(activeDate, false);
                    }
                    sessionStorage.setItem('daycareDate', isoStr);
                    loadDailyRegistry();
                } else {
                    alert("Error loading data: " + (data.message || "Unknown error"));
                }
            })
            .catch(err => {
                console.error(err);
                alert("Error connecting to server. Detail: " + err.message);
            });
    }

    // 4. Go Prev, Today, Next Day navigation
    window.dcGoToday = function () {
        fetchDailyRegistry(new Date());
    };

    window.dcGoPrev = function () {
        const newDate = new Date(activeDate);
        newDate.setDate(newDate.getDate() - 1);
        fetchDailyRegistry(newDate);
    };

    window.dcGoNext = function () {
        const newDate = new Date(activeDate);
        newDate.setDate(newDate.getDate() + 1);
        fetchDailyRegistry(newDate);
    };

    // Patient search dropdown (same pattern as rbac_sidebar global search)
    if (searchInput && URLS.patientSearch) {
        initDaycarePatientSearch(searchInput);
    }

    // 6. Selected Patient display functions
    window.selectPatient = function(p) {
        document.getElementById("target_patient_id").value = p.id;
        document.getElementById("dc_sel_name").textContent = p.name;

        document.getElementById("dc_sel_avatar").textContent = p.name.slice(0, 2).toUpperCase();
        document.getElementById("dc_sel_reg").textContent = "Reg: " + p.reg;
        document.getElementById("dc_sel_age").textContent = "Gender: " + p.gender + ", " + p.age + " Yrs";
        document.getElementById("dc_sel_diag").textContent = p.diagnosis;

        document.getElementById("dc_selected_pat").style.display = "flex";
        searchInput.value = "";
        if (dcSearchDropdown) {
            dcSearchDropdown.style.display = "none";
        }

        const dateContainer = document.getElementById("dc_date_header_container");
        if (dateContainer) {
            dateContainer.classList.remove("d-none");
            dateContainer.classList.add("d-flex");
        }

        // Auto-fill drugs from latest chemo chart
        fetch(URLS.apiPatientChemo.replace(/\/[^/]+\/$/, '/' + p.id + '/'))
            .then(response => response.json())
            .then(data => {
                if (data.cycle_note) {
                    document.getElementById("dc_cycle_note").value = data.cycle_note;
                }
                if (data.chemo_date) {
                    document.getElementById("dc_chemo_admin_date").value = data.chemo_date;
                } else {
                    document.getElementById("dc_chemo_admin_date").value = "";
                }

                const header = document.getElementById("dc_drugs_header");
                if (header) {
                    if (data.protocol_name) {
                        header.innerHTML = `Drugs / Items Administered: <span class="text-primary fw-bold">${data.protocol_name}</span>`;
                    } else {
                        header.innerHTML = `Drugs / Items Administered`;
                    }
                }

                const tbody = document.getElementById("dc_drug_tbody");
                if (data.drugs && data.drugs.length > 0) {
                    tbody.innerHTML = '';
                    data.drugs.forEach(drug => {
                        const newRow = document.createElement("tr");
                        newRow.className = "drug-item-row";
                        newRow.innerHTML = `
                            <td><input type="text" name="chemo_name[]" class="form-control form-control-sm" value="${drug.name}"></td>
                            <td><input type="text" name="chemo_dose[]" class="form-control form-control-sm" value="${drug.dose_m2}"></td>
                            <td><input type="text" name="chemo_cal[]" class="form-control form-control-sm" value="${drug.calculated_dose}"></td>
                            <td><input type="text" name="chemo_dil[]" class="form-control form-control-sm" value="${drug.diluent}"></td>
                            <td><input type="text" name="chemo_route[]" class="form-control form-control-sm" value="${drug.admin}"></td>
                            <td><input type="text" name="chemo_duration[]" class="form-control form-control-sm" value="${drug.freq}"></td>
                            <td class="text-center">
                                <button type="button" class="btn btn-sm btn-outline-danger border-0 rounded-circle" onclick="removeDrugRow(this)">
                                    <i class="fa-solid fa-trash-can"></i>
                                </button>
                            </td>
                        `;
                        tbody.appendChild(newRow);
                    });
                }
            })
            .catch(error => console.error('Error fetching chemo chart data:', error));
    }

    window.dcClearPatient = function () {
        document.getElementById("target_patient_id").value = "";
        document.getElementById("dc_selected_pat").style.display = "none";

        const dateContainer = document.getElementById("dc_date_header_container");
        if (dateContainer) {
            dateContainer.classList.remove("d-flex");
            dateContainer.classList.add("d-none");
        }
    };

    window.editDCEntry = function (entryId) {
        fetch(URLS.apiDaycareEntry.replace(/\/[^/]+\/$/, '/' + entryId + '/'))
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    const entry = data.entry;
                    document.getElementById("edit_entry_id").value = entry.id;
                    document.getElementById("target_patient_id").value = entry.patient_id;

                    document.getElementById("dc_sel_name").textContent = entry.patient_name;
                    document.getElementById("dc_sel_avatar").textContent = entry.patient_name.slice(0, 2).toUpperCase();
                    document.getElementById("dc_sel_reg").textContent = "Reg: " + entry.patient_reg;
                    document.getElementById("dc_sel_age").textContent = "Gender: " + entry.patient_gender + ", " + entry.patient_age + " Yrs";
                    document.getElementById("dc_sel_diag").textContent = entry.patient_diagnosis;

                    if (document.getElementById("dc_pat_search")) {
                        document.getElementById("dc_selected_pat").style.display = "flex";
                    }
                    if (searchInput) searchInput.value = "";
                    if (dcSearchDropdown) {
                        dcSearchDropdown.style.display = "none";
                    }

                    const dateContainer = document.getElementById("dc_date_header_container");
                    if (dateContainer) {
                        dateContainer.classList.remove("d-none");
                        dateContainer.classList.add("d-flex");
                    }

                    document.getElementById("dc_form_date").value = entry.admission_date;
                    document.getElementById("dc_physician").value = entry.attending_doctor;
                    document.getElementById("dc_bed").value = entry.bed;
                    document.getElementById("dc_cycle_note").value = entry.cycle_note;
                    document.getElementById("dc_remarks").value = entry.remarks;
                    document.getElementById("dc_chemo_admin_date").value = entry.chemo_date || "";

                    const tbody = document.getElementById("dc_drug_tbody");
                    tbody.innerHTML = '';
                    if (entry.drugs && entry.drugs.length > 0) {
                        entry.drugs.forEach(drug => {
                            const newRow = document.createElement("tr");
                            newRow.className = "drug-item-row";
                            newRow.innerHTML = `
                                <td><input type="text" name="chemo_name[]" class="form-control form-control-sm" value="${drug.name}"></td>
                                <td><input type="text" name="chemo_dose[]" class="form-control form-control-sm" value="${drug.dose_m2}"></td>
                                <td><input type="text" name="chemo_cal[]" class="form-control form-control-sm" value="${drug.calculated_dose}"></td>
                                <td><input type="text" name="chemo_dil[]" class="form-control form-control-sm" value="${drug.diluent}"></td>
                                <td><input type="text" name="chemo_route[]" class="form-control form-control-sm" value="${drug.admin}"></td>
                                <td><input type="text" name="chemo_duration[]" class="form-control form-control-sm" value="${drug.freq}"></td>
                                <td class="text-center">
                                    <button type="button" class="btn btn-sm btn-outline-danger border-0 rounded-circle" onclick="removeDrugRow(this)">
                                        <i class="fa-solid fa-trash-can"></i>
                                    </button>
                                </td>
                            `;
                            tbody.appendChild(newRow);
                        });
                    } else {
                        dcAddDrugRow();
                    }

                    const saveBtn = document.getElementById("dcSaveBtn");
                    if (saveBtn) saveBtn.innerHTML = `<i class="fa-solid fa-pen-to-square me-2"></i> Update Entry`;
                    const cancelBtn = document.getElementById("dcCancelEditBtn");
                    if (cancelBtn) cancelBtn.classList.remove("d-none");
                    const titleText = document.getElementById("dc_form_title_text");
                    if (titleText) titleText.textContent = "Edit Drug Administration";
                    const titleIcon = document.getElementById("dc_form_title_icon");
                    if (titleIcon) {
                        titleIcon.classList.remove("fa-plus-circle");
                        titleIcon.classList.add("fa-pen");
                    }

                    window.scrollTo({ top: 0, behavior: 'smooth' });
                } else {
                    alert("Error loading entry: " + data.message);
                }
            })
            .catch(err => console.error(err));
    };

    window.cancelDCEdit = function () {
        document.getElementById("edit_entry_id").value = "";
        document.getElementById("daycareRegisterForm").reset();
        window.dcClearPatient();

        const tbody = document.getElementById("dc_drug_tbody");
        tbody.innerHTML = '';
        dcAddDrugRow();

        const saveBtn = document.getElementById("dcSaveBtn");
        if (saveBtn) saveBtn.innerHTML = `<i class="fa-solid fa-circle-check me-2"></i> Save Administration Entry`;
        const cancelBtn = document.getElementById("dcCancelEditBtn");
        if (cancelBtn) cancelBtn.classList.add("d-none");
        const titleText = document.getElementById("dc_form_title_text");
        if (titleText) titleText.textContent = "Add New Drug Administration";
        const titleIcon = document.getElementById("dc_form_title_icon");
        if (titleIcon) {
            titleIcon.classList.remove("fa-pen");
            titleIcon.classList.add("fa-plus-circle");
        }
    };

    window.openPatientBookFromDC = function () {
        const patId = document.getElementById("target_patient_id").value;
        if (patId) {
            window.location.href = URLS.patientDashboard.replace(/\/[^/]+\/$/, '/' + patId + '/');
        } else {
            alert("Please select a patient first!");
        }
    };

    // Initialize autocomplete patient selection if patient context exists
    const initialPatientId = DC.initialPatientId;
    if (initialPatientId) {
        document.getElementById("target_patient_id").value = initialPatientId;
    }

    // 7. Dynamic drug row additions
    window.dcAddDrugRow = function () {
        const tbody = document.getElementById("dc_drug_tbody");
        const newRow = document.createElement("tr");
        newRow.className = "drug-item-row";

        let unitOptions = '<option value="">-- Select Unit --</option>';
        registeredUnits.forEach(unit => {
            unitOptions += `<option value="${unit.id}">${unit.name}</option>`;
        });

        let routeOptions = '<option value="">-- Select Route --</option>';
        registeredRoutes.forEach(route => {
            routeOptions += `<option value="${route.id}">${route.name}</option>`;
        });

        newRow.innerHTML = `
            <td>
                <input type="text" name="chemo_name[]" class="form-control form-control-sm" placeholder="e.g. Pembrolizumab" required>
            </td>
            <td>
                <input type="text" name="chemo_dose[]" class="form-control form-control-sm" placeholder="e.g. 200mg" required>
            </td>
            <td>
                <select name="chemo_cal[]" class="form-select form-select-sm" required>
                    ${unitOptions}
                </select>
            </td>
            <td>
                <input type="text" name="chemo_dil[]" class="form-control form-control-sm" placeholder="e.g. 250ml NS" required>
            </td>
            <td>
                <select name="chemo_route[]" class="form-select form-select-sm" required>
                    ${routeOptions}
                </select>
            </td>
            <td>
                <input type="text" name="chemo_duration[]" class="form-control form-control-sm" placeholder="e.g. 1 hour" required>
            </td>
            <td class="text-center">
                <button type="button" class="btn btn-sm btn-outline-danger border-0 rounded-circle" onclick="removeDrugRow(this)">
                    <i class="fa-solid fa-trash-can"></i>
                </button>
            </td>
        `;
        tbody.appendChild(newRow);
    };

    window.removeDrugRow = function (btn) {
        const row = btn.closest("tr");
        row.remove();
    };

    // 8. Daily Register Filtering & Rendering
    function formatDateToISO(date) {
        const y = date.getFullYear();
        const m = String(date.getMonth() + 1).padStart(2, '0');
        const d = String(date.getDate()).padStart(2, '0');
        return `${y}-${m}-${d}`;
    }

    function loadDailyRegistry() {
        const isoDateStr = formatDateToISO(activeDate);

        const parts = isoDateStr.split('-');
        const displayDateStr = `${parts[2]}/${parts[1]}/${parts[0]}`;
        if (datePostInput) {
            datePostInput.value = displayDateStr;
        }
        const printDateDisplay = document.getElementById("dc-print-date-display");
        if (printDateDisplay) printDateDisplay.textContent = "Date: " + displayDateStr;
        const statDateBadge = document.getElementById("dc_stat_date_badge");
        if (statDateBadge) statDateBadge.textContent = "Selected Date: " + displayDateStr;

        let dailyEntries = [];
        if (DC.initialPatientId !== "") {
            dailyEntries = dbDayCareEntries;
        } else {
            dailyEntries = dbDayCareEntries.filter(entry => entry.admission_date === isoDateStr);
        }

        const tbody = document.getElementById("dc_register_tbody");
        tbody.innerHTML = "";

        let totalAdmissions = dailyEntries.length;
        let totalPatients = new Set(dailyEntries.map(e => e.patient_id)).size;
        let totalDrugsCount = 0;

        if (dailyEntries.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="9" class="text-center text-muted py-4 font-semibold">
                        <i class="fa-solid fa-circle-info me-1"></i> No daycare drug administrations registered on this date.
                    </td>
                </tr>
            `;
        } else {
            dailyEntries.forEach((entry, idx) => {
                const row = document.createElement("tr");

                let parsedDrugs = [];
                if (entry.drugs && entry.drugs.length > 0) {
                    parsedDrugs = entry.drugs;
                } else if (entry.raw_drugs_string) {
                    const lines = entry.raw_drugs_string.split('\n');
                    lines.forEach(line => {
                        if (line.includes('|')) {
                            const segments = line.split('|');
                            const name = segments[0] ? segments[0].trim() : '';
                            const dose = segments[1] ? segments[1].replace('Dose:', '').trim() : '';
                            const admin = segments[2] ? segments[2].replace('Admin:', '').trim() : '';
                            const freq = segments[3] ? segments[3].replace('Freq:', '').trim() : '';
                            if (name || dose) {
                                parsedDrugs.push({ name, dose, admin, freq });
                            }
                        } else if (line.trim().length > 2) {
                            parsedDrugs.push({ name: line.trim(), dose: '', admin: '', freq: '' });
                        }
                    });
                }

                totalDrugsCount += parsedDrugs.length;

                let drugsContent = '';
                if (parsedDrugs.length === 0) {
                    drugsContent = `<span class="text-muted small">None listed</span>`;
                } else {
                    parsedDrugs.forEach(d => {
                        let detailParts = [];
                        if (d.dose) detailParts.push(d.dose);
                        if (d.unit) detailParts.push(d.unit);
                        if (d.qty) detailParts.push("Qty: " + d.qty);
                        if (d.admin) detailParts.push(d.admin);
                        if (d.freq) detailParts.push(d.freq);

                        let detailsStr = detailParts.join(' · ');

                        drugsContent += `<div class="mb-2 text-start" style="white-space:normal; font-size:0.85rem;">
                            <strong>${d.name}</strong> ${detailsStr ? '<br><span class="text-muted">(' + detailsStr + ')</span>' : ''}
                        </div>`;
                    });
                }

                const drugHtml = `
                    <div class="d-flex align-items-center justify-content-between w-100">
                        <span class="fw-bold text-primary" style="font-size:0.85rem;">${entry.protocol_display}</span>
                        <button type="button" class="btn btn-sm btn-light rounded-circle text-info p-1 ms-2 shadow-sm" onclick="showDrugsModal('${entry.id}')" title="View Drugs Administered">
                            <i class="fa-solid fa-info-circle fs-6"></i>
                        </button>
                    </div>
                    <div id="drugs_details_${entry.id}" style="display:none;">${drugsContent}</div>
                `;

                row.innerHTML = `
                    <td class="text-center font-bold text-muted">${idx + 1}</td>
                    <td class="small fw-semibold text-muted">${entry.display_date}</td>
                    <td>
                        <a href="${URLS.patientDashboard.replace(/\/[^/]+\/$/, '/' + entry.patient_id + '/')}" class="fw-bold text-icmr-blue text-decoration-none">
                            <i class="fa-solid fa-hospital-user me-1 text-primary"></i> ${entry.patient_name}
                        </a>
                        <small class="text-muted d-block" style="font-size:0.75rem;">Reg No: ${entry.patient_reg} | Age/Sex: ${entry.patient_age} (${entry.patient_gender.slice(0,1).toUpperCase()})</small>
                    </td>
                    <td class="text-center font-semibold text-dark">${entry.bed || '--'}</td>
                    <td class="font-semibold text-primary"><i class="fa-solid fa-user-doctor text-teal opacity-75 me-1"></i>${entry.attending_doctor}</td>
                    <td class="small text-muted font-semibold">${entry.cycle_note || '--'}</td>
                    <td class="small font-semibold text-dark">${entry.tumor_display || '--'}</td>
                    <td>${drugHtml}</td>
                    <td class="small text-muted">${entry.remarks || '--'}</td>
                    <td class="text-center no-print">
                        ${entry.is_latest ? `
                        <button type="button" class="btn btn-sm btn-outline-primary border-0 rounded-circle me-1" onclick="editDCEntry(${entry.id})" title="Edit Entry">
                            <i class="fa-solid fa-pen"></i>
                        </button>
                        ` : ''}
                        <button type="button" class="btn btn-sm btn-outline-danger border-0 rounded-circle" onclick="deleteDCEntry(${entry.id})" title="Delete Entry">
                            <i class="fa-solid fa-trash-can"></i>
                        </button>
                    </td>
                `;
                tbody.appendChild(row);
            });
        }

        if (document.getElementById("dc_summ_pts")) {
            document.getElementById("dc_summ_pts").textContent = totalPatients;
            document.getElementById("dc_summ_adm").textContent = totalAdmissions;
            document.getElementById("dc_summ_drugs").textContent = totalDrugsCount;
        }
    }

    // Trigger load on start
    loadDailyRegistry();

    // 9. Excel Exporter
    window.exportDCExcel = function () {
        const table = document.getElementById("dc_day_register_table");
        if (!table) return;

        let csv = [];
        const rows = table.querySelectorAll("tr");

        for (let i = 0; i < rows.length; i++) {
            let row = [], cols = rows[i].querySelectorAll("td, th");

            for (let j = 0; j < cols.length; j++) {
                if (cols[j].classList.contains("no-print")) continue;
                let cleanText = cols[j].innerText.replace(/(\r\n|\n|\r)/gm, " ").trim();
                cleanText = cleanText.replace(/"/g, '""');
                row.push('"' + cleanText + '"');
            }
            csv.push(row.join(","));
        }

        const csvContent = "data:text/csv;charset=utf-8," + csv.join("\n");
        const encodedUri = encodeURI(csvContent);
        const link = document.createElement("a");
        link.setAttribute("href", encodedUri);
        link.setAttribute("download", `Day_Care_Register_${formatDateToISO(activeDate)}.csv`);
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    };

    // Form Submit Validation
    const mainForm = document.getElementById("daycareRegisterForm");
    mainForm.addEventListener("submit", function (e) {
        const targetPatient = document.getElementById("target_patient_id").value;
        if (!targetPatient) {
            e.preventDefault();
            alert("Please select a registered patient from search autocomplete results first!");
            document.getElementById("dc_pat_search").focus();
            return;
        }
    });

    // Print helper
    window.printDailySummary = function () {
        window.print();
    };
});

function initDaycarePatientSearch(searchInput) {
    const container = searchInput.closest('.smart-search-container') || searchInput.closest('.search-container');
    if (!container) return;

    dcSearchDropdown = document.createElement('div');
    dcSearchDropdown.className = 'autocomplete-search-dropdown';
    document.body.appendChild(dcSearchDropdown);

    let debounceTimer = null;
    let activeIndex = -1;
    let searchItems = [];

    function positionDropdown() {
        const rect = container.getBoundingClientRect();
        dcSearchDropdown.style.top = `${rect.bottom + window.scrollY + 8}px`;
        dcSearchDropdown.style.left = `${rect.left + window.scrollX}px`;
        dcSearchDropdown.style.width = `${rect.width}px`;
    }

    function updateActiveItem() {
        const elements = dcSearchDropdown.querySelectorAll('.autocomplete-item');
        elements.forEach((el, index) => {
            if (index === activeIndex) {
                el.classList.add('active');
                el.scrollIntoView({ block: 'nearest' });
            } else {
                el.classList.remove('active');
            }
        });
    }

    function renderDropdown(results) {
        if (!results || results.length === 0) {
            dcSearchDropdown.innerHTML = '<div class="autocomplete-no-results">No patients found</div>';
            return;
        }

        let html = '';
        results.forEach((item, index) => {
            html += `
                <a href="#" class="autocomplete-item" data-index="${index}">
                    <div class="pat-info">
                        <span class="pat-name">${item.name}</span>
                        <span class="pat-uhid">${item.uhid}</span>
                    </div>
                    <span class="pat-meta">${item.meta}</span>
                </a>
            `;
        });
        dcSearchDropdown.innerHTML = html;

        dcSearchDropdown.querySelectorAll('.autocomplete-item').forEach(el => {
            el.addEventListener('click', function (e) {
                e.preventDefault();
                const idx = parseInt(this.dataset.index, 10);
                if (searchItems[idx] && typeof window.selectPatient === 'function') {
                    window.selectPatient(searchItems[idx]);
                }
            });
            el.addEventListener('mouseenter', function () {
                activeIndex = parseInt(this.dataset.index, 10);
                updateActiveItem();
            });
        });
    }

    searchInput.addEventListener('focus', function () {
        if (this.value.trim().length >= 2 && searchItems.length > 0) {
            positionDropdown();
            dcSearchDropdown.style.display = 'block';
        }
    });

    searchInput.addEventListener('input', function () {
        clearTimeout(debounceTimer);
        const query = this.value.trim();
        activeIndex = -1;

        if (query.length < 2) {
            dcSearchDropdown.style.display = 'none';
            return;
        }

        positionDropdown();
        dcSearchDropdown.innerHTML = '<div class="autocomplete-spinner"><i class="fa-solid fa-spinner fa-spin"></i> Searching...</div>';
        dcSearchDropdown.style.display = 'block';

        debounceTimer = setTimeout(() => {
            fetch(`${URLS.patientSearch}?q=${encodeURIComponent(query)}`)
                .then(response => response.json())
                .then(data => {
                    searchItems = data.results || [];
                    renderDropdown(searchItems);
                    positionDropdown();
                })
                .catch(err => {
                    console.error('Error fetching search results:', err);
                    dcSearchDropdown.style.display = 'none';
                });
        }, 250);
    });

    searchInput.addEventListener('keydown', function (e) {
        const elements = dcSearchDropdown.querySelectorAll('.autocomplete-item');
        if (dcSearchDropdown.style.display !== 'block' || elements.length === 0) return;

        if (e.key === 'ArrowDown') {
            e.preventDefault();
            activeIndex = (activeIndex + 1) % elements.length;
            updateActiveItem();
        } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            activeIndex = (activeIndex - 1 + elements.length) % elements.length;
            updateActiveItem();
        } else if (e.key === 'Enter') {
            if (activeIndex >= 0 && activeIndex < elements.length) {
                e.preventDefault();
                elements[activeIndex].click();
            }
        } else if (e.key === 'Escape') {
            dcSearchDropdown.style.display = 'none';
            searchInput.blur();
        }
    });

    document.addEventListener('click', function (e) {
        if (!container.contains(e.target) && !dcSearchDropdown.contains(e.target)) {
            dcSearchDropdown.style.display = 'none';
        }
    });

    window.addEventListener('resize', function () {
        if (dcSearchDropdown.style.display === 'block') {
            positionDropdown();
        }
    });

    window.addEventListener('scroll', function () {
        if (dcSearchDropdown.style.display === 'block') {
            positionDropdown();
        }
    }, true);
}


