/* ================================================================
   ALL TOGGLE FUNCTIONS
   ================================================================ */

function toggleReplaceFile(replaceDivId, button) {
    var div = document.getElementById(replaceDivId);
    if (!div) return;
    if (div.classList.contains("d-none")) {
        div.classList.remove("d-none");
    } else {
        div.classList.add("d-none");
        var fileInput = div.querySelector('input[type="file"]');
        if (fileInput) {
            fileInput.value = "";
        }
    }
}

function toggleSelectOther(select, inputId, focusInput) {
    var input = document.getElementById(inputId);
    if (!input) return;
    if (select.value === 'other' || select.value === 'others') {
        input.style.display = 'block';
        if (focusInput !== false) {
            input.focus();
        }
    } else {
        input.style.display = 'none';
        input.value = '';
    }
}

function toggleCaseRegOthers(select) {
    var box = document.getElementById('case_reg_others_box');
    if (box) {
        var isOther = (select.value === 'others' || select.value === 'other');
        box.style.display = isOther ? 'block' : 'none';
        if (!isOther) {
            var input = box.querySelector('input, textarea, select');
            if (input) input.value = '';
        }
    }
}

function toggleReferralDetails(select) {
    var panel = document.getElementById('referral_facility_details');
    if (!panel) return;
    var show = (select.value === 'other_hospital_health_facility' || select.value === 'screen_detected');
    panel.style.display = show ? 'block' : 'none';
    if (!show) {
        panel.querySelectorAll('input, textarea, select').forEach(function(el) { el.value = ''; });
    }
}

function toggleUidInput(checkbox, divId) {
    var div = document.getElementById(divId);
    if (!div) return;
    div.style.display = checkbox.checked ? 'block' : 'none';
    if (!checkbox.checked) {
        div.querySelectorAll('input, textarea, select').forEach(function(el) { el.value = ''; });
    }
}

function toggleFamilyCancerEdit(radio) {
    var panel = document.getElementById('edit_family_details');
    if (!panel) return;
    var show = (radio.value === 'yes');
    panel.style.display = show ? 'block' : 'none';
    if (!show) {
        panel.querySelectorAll('input, textarea, select').forEach(function(el) { el.value = ''; });
    }
}

function toggleComorbiditiesOthersSpecify(select) {
    var box = document.getElementById('comorbidities_others_specify');
    if (box) box.style.display = (select.value === 'yes') ? 'block' : 'none';
}

function toggleDiagPanel(code) {
    var panelMap = {
        'microscopic':   'edit_micro_panel',
        'x_ray_imaging': 'edit_xray_panel',
        'others':        'edit_others_panel'
    };
    if (!panelMap[code]) return;
    var cb    = document.getElementById('diag_' + code);
    var panel = document.getElementById(panelMap[code]);
    if (panel && cb) panel.style.display = cb.checked ? 'block' : 'none';
    updateLaterMicroscopic();
}

function updateLaterMicroscopic() {
    const micro = document.getElementById("diag_microscopic");
    const any   = document.querySelector('input[name="method_of_diagnosis"]:checked');
    const later = document.getElementById("later_micro_confirmation");
    if (later) {
        later.style.display = (any && !(micro && micro.checked)) ? "block" : "none";
        if (later.style.display === "none") {
            later.querySelectorAll('input[type="radio"]').forEach(function(r) {
                r.checked = false;
            });
        }
    }
}

function toggleMicroDetail(code) {
    var cb     = document.getElementById('micro_' + code);
    var detail = document.getElementById('micro_detail_' + code);
    if (detail && cb) {
        detail.style.display = cb.checked ? 'block' : 'none';
        if (cb.checked) {
            var parent = document.getElementById('diag_microscopic');
            if (parent && !parent.checked) {
                parent.checked = true;
                toggleDiagPanel('microscopic');
            }
        }
    }
}

function toggleXrayDetail(code) {
    var cb     = document.getElementById('xray_' + code);
    var detail = document.getElementById('xray_detail_' + code);
    if (detail && cb) {
        detail.style.display = cb.checked ? 'block' : 'none';
        if (cb.checked) {
            var parent = document.getElementById('diag_x_ray_imaging');
            if (parent && !parent.checked) {
                parent.checked = true;
                toggleDiagPanel('x_ray_imaging');
            }
        }
    }
}

function toggleOthersDetail(code) {
    var cb     = document.getElementById('others_' + code);
    var detail = document.getElementById('others_detail_' + code);
    if (detail && cb) {
        detail.style.display = cb.checked ? 'block' : 'none';
        if (cb.checked) {
            var parent = document.getElementById('diag_others');
            if (parent && !parent.checked) {
                parent.checked = true;
                toggleDiagPanel('others');
            }
        }
    }
}

function toggleEditLaterality(select) {
    var pairedDiv = document.getElementById('edit_laterality_paired_div');
    if (!pairedDiv) return;
    var isPaired = (select.value === 'paired_site');
    pairedDiv.style.display = isPaired ? 'block' : 'none';
    if (!isPaired) {
        var sub = pairedDiv.querySelector('select');
        if (sub) sub.value = '';
    }
}

function togglePriorTx(select) {
    var panel = document.getElementById('prior_tx_details');
    if (!panel) return;
    var show = (select.value === 'yes');
    panel.style.display = show ? 'block' : 'none';
    if (!show) {
        panel.querySelectorAll('input, textarea, select').forEach(function(el) { el.value = ''; });
    }
}

function toggleTxRow(cb) {
    const row = cb.closest("tr");
    if (!row) return;

    if (cb.checked) {
        row.classList.remove("tx-row-disabled");
        row.querySelectorAll("input, select").forEach(function(el) {
            if (el === cb) return;
            el.disabled = false;
            if (el._flatpickr) {
                el._flatpickr.set('clickOpens', true);
            }
        });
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
            el.classList.remove("is-invalid", "is-warning");
            if (el._flatpickr) {
                el._flatpickr.set('clickOpens', false);
            }
        });
    }
}

function addOtherTreatmentRow(type) {
    const nameInput = document.querySelector(`input[name="${type}_other_treatment_name"]`);
    if (!nameInput) return;
    const tableBody = nameInput.closest("tbody");
    if (!tableBody) return;

    const intentionOpts = document.querySelector(`select[name="others_${type}_intention"]`);
    const roleOpts      = document.querySelector(`select[name="others_${type}_role"]`);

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
            <input type="checkbox" class="tx-select-cb" name="${type}_other_selected" onchange="toggleTxRow(this)" checked>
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
        <td><input type="text" class="form-control form-control-sm date-picker" name="${type}_other_date" autocomplete="off"></td>
        <td><input type="text" class="form-control form-control-sm date-picker" name="${type}_other_start" autocomplete="off"></td>
        <td><input type="text" class="form-control form-control-sm date-picker" name="${type}_other_end" autocomplete="off"></td>
    `;

    tableBody.appendChild(newRow);

    if (typeof flatpickr !== "undefined") {
        newRow.querySelectorAll(".date-picker").forEach(function(el) {
            flatpickr(el, { dateFormat: "d/m/Y", allowInput: true, closeOnSelect: true });
        });
    }

    const removeBtn = document.getElementById(`${type}_remove_btn`);
    if (removeBtn) removeBtn.style.display = 'inline-block';
}

function removeLastOtherRow(type) {
    const extraRows = document.querySelectorAll(`tr[data-extra-row="${type}"]`);
    if (extraRows.length === 0) return;

    extraRows[extraRows.length - 1].remove();

    const remaining = document.querySelectorAll(`tr[data-extra-row="${type}"]`);
    const removeBtn = document.getElementById(`${type}_remove_btn`);
    if (removeBtn && remaining.length === 0) removeBtn.style.display = 'none';
}

function toggleEcog(select) {
    var ecogPanel = document.getElementById('ecog_details');
    if (ecogPanel) ecogPanel.style.display = (select.value === 'known') ? 'block' : 'none';
    if (select.value !== 'known') {
        var deathContainer = document.getElementById('death_date_container');
        if (deathContainer) deathContainer.style.display = 'none';
    }
}

function toggleDeathDate(select) {
    var container = document.getElementById('death_date_container');
    if (container) container.style.display = (select.value === 'death') ? 'block' : 'none';
}


/* ================================================================
   SINGLE DOMContentLoaded — restores all panel states on page load
   ================================================================ */
document.addEventListener('DOMContentLoaded', function () {

    // 1. Flatpickr
    if (typeof flatpickr !== 'undefined') {
        document.querySelectorAll('.date-picker').forEach(function(el) {
            flatpickr(el, { dateFormat: 'd/m/Y', allowInput: true, closeOnSelect: true, clickOpens: !el.disabled });
        });
    }

    // 2. Case Reg Others
    var caseRegSelect = document.querySelector('select[name="case_reg_through"]');
    if (caseRegSelect) toggleCaseRegOthers(caseRegSelect);

    // 3. Referral Details
    var referralSelect = document.getElementById('type_of_referral_select');
    if (referralSelect) toggleReferralDetails(referralSelect);

    // 4. UID checkboxes
    document.querySelectorAll('input[name="id_type"]').forEach(function (cb) {
        var div = document.getElementById('edit_uid_' + cb.value);
        if (div) div.style.display = cb.checked ? 'block' : 'none';
    });

    // 5. Marital Others
    var maritalSelect = document.querySelector('select[name="marital_status"]');
    if (maritalSelect) toggleSelectOther(maritalSelect, 'mar_others', false);

    // 6. Education Others
    var educationSelect = document.querySelector('select[name="education"]');
    if (educationSelect) toggleSelectOther(educationSelect, 'edu_others', false);

    // 7. Family Cancer
    var familialChecked = document.querySelector('input[name="has_familial_cancer"]:checked');
    var familyPanel = document.getElementById('edit_family_details');
    if (familyPanel) {
        familyPanel.style.display = (familialChecked && familialChecked.value === 'yes') ? 'block' : 'none';
    }

    // 8. Relative Degree Others
    var relDegSelect = document.getElementById('edit_relative_degree_select');
    if (relDegSelect) toggleSelectOther(relDegSelect, 'edit_relative_degree_others_box', false);

    // 9. Comorbidities Others Specify
    var comorbiditiesOthersSelect = document.querySelector('select[name="comorbidities_others"]');
    if (comorbiditiesOthersSelect) toggleComorbiditiesOthersSpecify(comorbiditiesOthersSelect);

    // 10. Diagnosis main panels
    ['microscopic', 'x_ray_imaging', 'others'].forEach(function (code) {
        toggleDiagPanel(code);
    });

    // 11. Microscopic sub-details
    document.querySelectorAll('input[name="microscopic_method_type"]').forEach(function (cb) {
        if (cb.checked) toggleMicroDetail(cb.value);
    });

    // 12. X-Ray sub-details
    document.querySelectorAll('input[name="xray_method_type"]').forEach(function (cb) {
        if (cb.checked) toggleXrayDetail(cb.value);
    });

    // 13. Others sub-details
    document.querySelectorAll('input[name="diag_others_method_type"]').forEach(function (cb) {
        if (cb.checked) toggleOthersDetail(cb.value);
    });

    // 14. Laterality Paired
    var lateralitySelect = document.getElementById('edit_laterality');
    if (lateralitySelect) toggleEditLaterality(lateralitySelect);

    // 15. Clinical Extent Others
    var clinicalExtentSelect = document.querySelector('select[name="clinical_extent_of_disease_before_cancer_directed_treatment"]');
    if (clinicalExtentSelect) {
        toggleSelectOther(clinicalExtentSelect, 'clinical_extent_of_disease_before_cancer_directed_treatment_others', false);
    }

    // 16. Staging System Others
    var stagingSelect = document.querySelector('select[name="staging_system"]');
    if (stagingSelect) toggleSelectOther(stagingSelect, 'staging_system_others', false);

    // 17. Prior Treatment Panel
    var checkedPriorTx = document.querySelector('input[name="treatment_given_prior_to_registration_at_ri"]:checked');
    if (checkedPriorTx) {
        togglePriorTx(checkedPriorTx);
    } else {
        var panel = document.getElementById('prior_tx_details');
        if (panel) panel.style.display = 'none';
    }

    // 18. Prior Targeted Therapy Others
    var priorTargetSelect = document.querySelector('select[name="prior_types_of_targeted_therapy"]');
    if (priorTargetSelect) toggleSelectOther(priorTargetSelect, 'prior_target_others', false);

    // 19. ECOG Panel
    var ecogKnownSelect = document.getElementById('ecog_known_select');
    if (ecogKnownSelect) {
        toggleEcog(ecogKnownSelect);
        var ecogStatusSelect = document.querySelector('select[name="ecog_status"]');
        if (ecogStatusSelect) toggleDeathDate(ecogStatusSelect);
    }

    // Restore RI Targeted Therapy Others on load
    var riTargetSelect = document.querySelector('select[name="ri_types_of_targeted_therapy"]');
    if (riTargetSelect) toggleSelectOther(riTargetSelect, 'ri_target_others', false);

    // ── ICD-O-3 AUTO-FILL LOGIC (EDIT MODE) ────────────────────────────────────
    function initEditICDO3AutoFill() {
        const primarySiteSelect = document.getElementById("edit_icdo3_primary_site");
        const primaryHistSelect = document.getElementById("edit_icdo3_primary_histology");
        const secondarySiteSelect = document.getElementById("edit_icdo3_secondary_site");
        const metastasisMorphSelect = document.getElementById("edit_icdo3_metastasis_morphology");
        
        const topographyDesc = document.getElementById("edit_topography_description");
        const morphologyDesc = document.getElementById("edit_tumor_morphology_description");
        const secondarySiteDesc = document.getElementById("edit_secondary_site_description");
        const metastasisMorphDesc = document.getElementById("edit_morphology_of_metastasis_description");
        const icd10Field = document.getElementById("edit_icd10_tumor_site_code");

        function updateICD10() {
            // Priority: topography first, then morphology
            if (primarySiteSelect && primarySiteSelect.value) {
                const opt = primarySiteSelect.options[primarySiteSelect.selectedIndex];
                const icd10 = opt.dataset.icd10;
                if (icd10 && icd10.trim()) {
                    if (icd10Field) icd10Field.value = icd10;
                    return;
                }
            }
            if (secondarySiteSelect && secondarySiteSelect.value) {
                const opt = secondarySiteSelect.options[secondarySiteSelect.selectedIndex];
                const icd10 = opt.dataset.icd10;
                if (icd10 && icd10.trim()) {
                    if (icd10Field) icd10Field.value = icd10;
                    return;
                }
            }
            if (primaryHistSelect && primaryHistSelect.value) {
                const opt = primaryHistSelect.options[primaryHistSelect.selectedIndex];
                const icd10 = opt.dataset.icd10;
                if (icd10 && icd10.trim()) {
                    if (icd10Field) icd10Field.value = icd10;
                    return;
                }
            }
            if (metastasisMorphSelect && metastasisMorphSelect.value) {
                const opt = metastasisMorphSelect.options[metastasisMorphSelect.selectedIndex];
                const icd10 = opt.dataset.icd10;
                if (icd10 && icd10.trim()) {
                    if (icd10Field) icd10Field.value = icd10;
                    return;
                }
            }
            if (icd10Field) icd10Field.value = "";
        }

        if (primarySiteSelect) {
            primarySiteSelect.addEventListener("change", function() {
                if (this.value) {
                    const opt = this.options[this.selectedIndex];
                    if (topographyDesc) topographyDesc.value = opt.dataset.description || "";
                } else {
                    if (topographyDesc) topographyDesc.value = "";
                }
                updateICD10();
            });
        }

        if (primaryHistSelect) {
            primaryHistSelect.addEventListener("change", function() {
                if (this.value) {
                    const opt = this.options[this.selectedIndex];
                    if (morphologyDesc) morphologyDesc.value = opt.dataset.description || "";
                } else {
                    if (morphologyDesc) morphologyDesc.value = "";
                }
                updateICD10();
            });
        }

        if (secondarySiteSelect) {
            secondarySiteSelect.addEventListener("change", function() {
                if (this.value) {
                    const opt = this.options[this.selectedIndex];
                    if (secondarySiteDesc) secondarySiteDesc.value = opt.dataset.description || "";
                } else {
                    if (secondarySiteDesc) secondarySiteDesc.value = "";
                }
                updateICD10();
            });
        }

        if (metastasisMorphSelect) {
            metastasisMorphSelect.addEventListener("change", function() {
                if (this.value) {
                    const opt = this.options[this.selectedIndex];
                    if (metastasisMorphDesc) metastasisMorphDesc.value = opt.dataset.description || "";
                } else {
                    if (metastasisMorphDesc) metastasisMorphDesc.value = "";
                }
                updateICD10();
            });
        }
    }

    // Read-only toggle logic
    let isFormReadOnly = window.isFormReadOnly;

    function setFormFieldsReadOnly(readOnly) {
        const form = document.querySelector("form");
        if (!form) return;

        form.querySelectorAll("input, select, textarea, button").forEach(el => {
            if (el.name === "csrfmiddlewaretoken") return;
            if (el.id === "edit-mode-btn") return;
            
            let shouldDisable = readOnly;
            
            // Check if el is inside a row with .tx-select-cb
            const row = el.closest("tr");
            if (row) {
                const cb = row.querySelector(".tx-select-cb");
                if (cb) {
                    if (el === cb) {
                        shouldDisable = readOnly;
                    } else {
                        shouldDisable = readOnly || !cb.checked;
                    }
                }
            }

            el.disabled = shouldDisable;

            if (el._flatpickr) {
                el._flatpickr.set('clickOpens', !shouldDisable);
            }
        });

        const actionContainer = document.getElementById("form-actions-container");
        if (actionContainer) {
            actionContainer.style.setProperty("display", readOnly ? "none" : "flex", "important");
        }

        // Toggle edit-mode-only elements
        document.querySelectorAll(".edit-mode-only").forEach(el => {
            if (readOnly) {
                el.classList.add("d-none");
            } else {
                // If it is a replace div and was not toggled open, keep it hidden
                if (el.id && el.id.includes("_replace_")) {
                    el.classList.add("d-none");
                } else {
                    el.classList.remove("d-none");
                }
            }
        });

        // Toggle read-only-only elements
        document.querySelectorAll(".read-only-only").forEach(el => {
            if (readOnly) {
                el.classList.remove("d-none");
            } else {
                el.classList.add("d-none");
            }
        });
    }

    window.toggleEditMode = function() {
        isFormReadOnly = !isFormReadOnly;
        setFormFieldsReadOnly(isFormReadOnly);
        const editBtn = document.getElementById("edit-mode-btn");
        if (editBtn) {
            if (isFormReadOnly) {
                editBtn.innerHTML = '<i class="fa-solid fa-pen-to-square me-2"></i>Edit Form';
                editBtn.className = "btn btn-primary btn-sm rounded-pill px-3";
            } else {
                editBtn.innerHTML = '<i class="fa-solid fa-lock me-2"></i>Read-Only Mode';
                editBtn.className = "btn btn-secondary btn-sm rounded-pill px-3";
            }
        }
    };

    if (isFormReadOnly) {
        setTimeout(() => {
            setFormFieldsReadOnly(true);
        }, 100);
    }

    initEditICDO3AutoFill();

});