
  window.isFormReadOnly = window.DjangoConfig.isFormReadOnly;

  // ─── DJANGO URL MAP ───────────────────────────────────────────────────────
  const SECTION_URLS = {
    1: window.DjangoConfig.urls.saveSection1,
    2: window.DjangoConfig.urls.saveSection2,
    3: window.DjangoConfig.urls.saveSection3,
    4: window.DjangoConfig.urls.saveSection4,
    5: window.DjangoConfig.urls.saveSection5,
  };
  const UPLOAD_DOCS_URL = window.DjangoConfig.urls.saveClinicalDocuments;

  // ─── CSRF HELPER ──────────────────────────────────────────────────────────
  function getCsrf() {
    const el = document.querySelector("[name=csrfmiddlewaretoken]");
    if (el) return el.value;
    const match = document.cookie.match(/csrftoken=([^;]+)/);
    return match ? match[1] : "";
  }

  // ─── PROBLEM LIST ─────────────────────────────────────────────────────────
  const regProblems = [];

  function addProbItem() {
    const name = document.getElementById("new_prob_name").value.trim();
    if (!name) return showToast("Enter a problem name first.", "warn");
    const item = {
      name,
      status: document.getElementById("new_prob_status").value,
      date:   document.getElementById("new_prob_date").value,
      note:   document.getElementById("new_prob_note").value.trim(),
    };
    regProblems.push(item);
    document.getElementById("new_prob_name").value = "";
    document.getElementById("new_prob_status").selectedIndex = 0;
    document.getElementById("new_prob_date").value = "";
    document.getElementById("new_prob_note").value = "";
    renderProblems();
  }

  function removeProbItem(index) {
    if (window.isFormReadOnly) return;
    regProblems.splice(index, 1);
    renderProblems();
  }

  function renderProblems() {
    const box = document.getElementById("prob-items-edit");
    document.getElementById("r_problems").value = JSON.stringify(regProblems);
    box.innerHTML = regProblems.map((p, i) =>
      `<span class="prob-pill">${p.name} · ${p.status}${p.date ? " · " + p.date : ""}` +
      `<button type="button" onclick="removeProbItem(${i})">×</button></span>`
    ).join("");
  }

  // ─── FILE ATTACH ──────────────────────────────────────────────────────────
  // Track files per upload field (inputId → FileList-like array)
  const _docFiles = {};

  function attFiles(input, targetId) {
    const inputId = input.id;
    // Merge newly chosen files with already-tracked files
    const prev  = _docFiles[inputId] || [];
    const fresh = Array.from(input.files || []);
    // Avoid exact duplicates by name+size
    fresh.forEach(f => {
      if (!prev.some(p => p.name === f.name && p.size === f.size)) prev.push(f);
    });
    _docFiles[inputId] = prev;
    renderPills(inputId, targetId);
  }

  function removePill(inputId, targetId, fileName) {
    _docFiles[inputId] = (_docFiles[inputId] || []).filter(f => f.name !== fileName);
    renderPills(inputId, targetId);
  }

  function renderPills(inputId, targetId) {
    const target = document.getElementById(targetId);
    if (!target) return;
    const files = _docFiles[inputId] || [];
    target.innerHTML = files.map(f =>
      `<span class="file-pill">
         <i class="fa-regular fa-file"></i> ${f.name}
         <button type="button" class="pill-remove" title="Remove"
           onclick="removePill('${inputId}','${targetId}','${f.name.replace(/'/g,"\\'")}')">&times;</button>
       </span>`
    ).join('');
  }

  // ─── PRINT ────────────────────────────────────────────────────────────────
  function printPage() {
    const dt = document.getElementById("preg-dt");
    if (dt) dt.textContent = new Date().toLocaleString();
    window.print();
  }

  // ─── TOAST ────────────────────────────────────────────────────────────────
  function showToast(message, type) {
    const toast = document.getElementById("regToast");
    if (!toast) return;
    toast.textContent = message;
    toast.style.background = type === "warn" ? "#b45309" : "var(--reg-green)";
    toast.style.display = "block";
    clearTimeout(window.__regToastTimer);
    window.__regToastTimer = setTimeout(() => { toast.style.display = "none"; }, 2600);
  }

  // ─── BSA AUTO CALC ────────────────────────────────────────────────────────
  function updateBsa() {
    const h   = parseFloat(document.getElementById("r_height").value);
    const w   = parseFloat(document.getElementById("r_weight").value);
    const bsa = document.getElementById("r_bsa");
    if (h && w && bsa && !document.activeElement.isSameNode(bsa))
      bsa.value = Math.sqrt((h * w) / 3600).toFixed(2);
  }

  // ─── RADIO HELPER ─────────────────────────────────────────────────────────
  function selR(label, groupId) {
    if (window.isFormReadOnly) return;
    
    const e = window.event;
    if (e && e.target.tagName !== 'INPUT') {
      return;
    }

    const group = document.getElementById(groupId);
    if (!group) return;
    const input = label.querySelector("input");
    if (!input) return;

    if (label.classList.contains("on")) {
      label.classList.remove("on");
      input.checked = false;
    } else {
      if (input.type === "radio") {
        group.querySelectorAll(".rp").forEach(item => {
          item.classList.remove("on");
          const inp = item.querySelector("input");
          if (inp && inp !== input) {
            inp.checked = false;
          }
        });
      }
      label.classList.add("on");
      input.checked = true;
    }
    input.dispatchEvent(new Event('change', { bubbles: true }));
  }

  function toggleCurativeSub() {
    const selected = document.querySelector('input[name="intent_main"]:checked');
    const sub = document.getElementById("curativeSub");
    if (sub) sub.style.display = (selected && selected.value === "curative") ? "block" : "none";
  }

  // FIX 3: toggleComorbiditiesOthers was referenced in HTML but never defined
  function toggleComorbiditiesOthers(radio) {
    const specifyInput = document.getElementById("comorbidities_others_specify");
    if (specifyInput) {
      specifyInput.style.display = (radio.value === "yes") ? "block" : "none";
      if (radio.value !== "yes") specifyInput.value = "";
    }
  }

  // ─── WIZARD NAVIGATION ────────────────────────────────────────────────────
  function rp(step) {
    document.querySelectorAll(".seg-panel").forEach(el => el.classList.remove("active"));
    const panel = document.getElementById("rp-" + step);
    if (panel) panel.classList.add("active");

    document.querySelectorAll(".wizard-item").forEach(el => el.classList.remove("active"));
    const tab = document.getElementById("rtab-" + step);
    if (tab) tab.classList.add("active");

    const bar = document.getElementById("registrationProgressBar");
    if (bar) bar.style.width = (((step - 1) / 4) * 100) + "%";

    const panelReg = document.getElementById("panel-reg");
    if (panelReg) panelReg.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  async function rpSave(fromStep, toStep) {
    if (window.isFormReadOnly) {
      rp(toStep);
      return;
    }
    const btn = document.querySelector(`#rp-${fromStep} .btn-icmr-primary`);
    const originalHtml = btn ? btn.innerHTML : "";
    if (btn) { btn.disabled = true; btn.textContent = "Saving…"; }

    try {
      const ok = await saveSection(fromStep);
      if (!ok) return;

      if (fromStep === 2) {
        await uploadClinicalDocs();
      }

      rp(toStep);
    } finally {
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = originalHtml;
      }
    }
  }

  // ─── CLINICAL DOCUMENT UPLOAD ─────────────────────────────────────────────
  async function uploadClinicalDocs() {
    const fileMap = {
      pdf_path: "pathology",
      pdf_mol:  "molecular",
      pdf_img:  "imaging",
      pdf_oth:  "other",
    };

    const fd = new FormData();
    let hasFiles = false;

    Object.entries(fileMap).forEach(([inputId, docType]) => {
      const files = _docFiles[inputId] || [];
      files.forEach(file => {
        fd.append(docType, file);
        hasFiles = true;
      });
    });

    if (!hasFiles) return;

    try {
      const res = await fetch(UPLOAD_DOCS_URL, {
        method: "POST",
        headers: { "X-CSRFToken": getCsrf() },
        body: fd,
      });
      const json = await res.json();
      if (json.success) {
        showToast("Documents uploaded (" + json.count + " file(s)).");
      } else {
        showToast("Doc upload error: " + (json.error || "Unknown"), "warn");
      }
    } catch (e) {
      showToast("Doc upload failed: " + e.message, "warn");
    }
  }

  // ─── GENERIC AJAX POST ────────────────────────────────────────────────────
  async function postJson(url, payload) {
    const res = await fetch(url, {
      method:  "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken":  getCsrf(),
      },
      body: JSON.stringify(payload),
    });
    return res.json();
  }

  // ─── DATA COLLECTORS ──────────────────────────────────────────────────────

  function collectSection1() {
    const ids = [
      "r_institute", "r_mdt", "r_reg_no",
      "r_fname", "r_mname", "r_lname", "r_aadhaar", "r_dob", "r_age",
      "r_marital", "r_marital_others",
      "r_height", "r_weight", "r_bsa",
      "r_phone1", "r_phone2", "r_relation", "r_address", "r_occupation",
      "r_smoking_py", "r_family_hx_ca", "r_allergies",
      "r_medications",
      "r_hbsag", "r_hcv", "r_hiv",
      "r_problems",
    ];
    const data = {};
    ids.forEach(id => {
      const el = document.getElementById(id);
      if (el) data[id] = el.value;
    });

    // Sex radio
    const sexEl = document.querySelector('input[name="sex"]:checked');
    data.sex = sexEl ? sexEl.value : "";

    // FIX 4: collect all habit/comorbidity radio groups by name
    // instead of looking for .cb[data-key] checkboxes (which don't exist in this form)
    const radioGroups = [
      "smoking", "smokeless", "betel_nut_with_tobacco",
      "betel_nut_without_tobacco", "alcohol_use",
      "tuberculosis", "hypertension", "diabetes", "ischemic_heart_disease",
      "bronchial_asthma_copd", "stroke", "depression",
      "chronic_hepatitis_b", "chronic_hepatitis_c", "nafld",
      "chronic_kidney_diseases", "hiv_aids", "hypothyroidism",
      "comorbidities_others",
    ];
    radioGroups.forEach(name => {
      const el = document.querySelector(`input[name="${name}"]:checked`);
      data[name] = el ? el.value : "";
    });

    // Collect all duration_months text inputs by name
    document.querySelectorAll('input[name$="_duration_months"]').forEach(input => {
      data[input.name] = input.value;
    });

    // Comorbidities "others specify" text
    const othersSpecify = document.getElementById("comorbidities_others_specify");
    if (othersSpecify) data.comorbidities_others_specify = othersSpecify.value;

    return data;
  }

  function collectSection2() {
    const ids = [
      "r_cs_combined",
      "r_diagnosis", "r_organ", "r_dt_diagnosis",
      "r_laterality", "r_laterality_paired", "r_clin_stage",
      "r_path_stage", "r_t_cat", "r_n_cat", "r_m_cat",
      "r_mets", "r_imdc",
      "r_mdt_date", "r_mdt_recommendation", "r_mdt_notes",
      "r_trial_name",
    ];
    const data = {};
    ids.forEach(id => {
      const el = document.getElementById(id);
      if (el) data[id] = el.value;
    });
    ["ecog", "intent_main", "intent_sub", "trial"].forEach(name => {
      const el = document.querySelector(`input[name="${name}"]:checked`);
      data[name] = el ? el.value : "";
    });
    return data;
  }

  function collectSection3() {
    const labIds = [
      "r_hb", "r_tlc", "r_anc", "r_nlr", "r_platelet", "r_plr", "r_mcv", "r_inr",
      "r_albumin", "r_globulin", "r_ldh", "r_crp", "r_creatinine",
      "r_egfr_lab",
      "r_alt", "r_ast", "r_bilirubin", "r_alp", "r_uric", "r_calcium",
      "r_sodium", "r_potassium", "r_tsh_base", "r_hba1c",
      "r_cea", "r_ca199", "r_ca125", "r_afp", "r_psa", "r_ca153", "r_bhcg", "r_calcitonin",
      "r_histology", "r_grade", "r_biopsy_site", "r_biopsy_date",
      "r_tumour_size", "r_lvi", "r_pni", "r_margins", "r_ki67", "r_ihc_profile",
      "r_msi", "r_pdl1", "r_tmb", "r_her2",
      "r_egfr",
      "r_alk", "r_ros1", "r_kras_status", "r_braf", "r_mol_profile",
      "r_primary_imaging", "r_imaging_date", "r_imaging_summary",
    ];
    const data = {};
    labIds.forEach(id => {
      const el = document.getElementById(id);
      if (el) data[id] = el.value;
    });
    return data;  // FIX 5: was already present in original but confirmed correct
  }

  function collectSection4() {
    const ids = [
      "r_surg_procedure", "r_dt_surgery", "r_surg_intent", "r_lnd",
      "r_nodes", "r_surgery_details", "r_surg_comp", "r_surg_stay",
      "r_rad_technique", "r_rad_site", "r_rad_dose", "r_rad_fractions",
      "r_rad_dpf", "r_dt_rt_start", "r_dt_rt_end", "r_rad_concurrent", "r_radiation",
      "r_line_rx", "r_non_ici_agent", "r_planned_cycles",
      "r_dt_chemo_start", "r_non_ici_dose",
      "r_ici_used", "r_dose", "r_freq", "r_ici_combo", "r_dt_ici_start",
      "r_targeted_agent", "r_targeted_dose", "r_targeted_biomarker",
      "r_non_ici_details", "r_chemo_prior",
    ];
    const data = {};
    ids.forEach(id => {
      const el = document.getElementById(id);
      if (el) data[id] = el.value;
    });
    ["surgery", "rad"].forEach(name => {
      const el = document.querySelector(`input[name="${name}"]:checked`);
      data[name] = el ? el.value : "";
    });
    return data;
  }

  function collectSection5() {
    const ids = [
      "r_dt_first_fu", "r_fu_frequency", "r_reassessment",
      "r_summary", "r_counselling",
    ];
    const data = {};
    ids.forEach(id => {
      const el = document.getElementById(id);
      if (el) data[id] = el.value;
    });
    ["consent", "pallref"].forEach(name => {
      const el = document.querySelector(`input[name="${name}"]:checked`);
      data[name] = el ? el.value : "";
    });
    return data;
  }

  // ─── SECTION SAVE DISPATCHER ──────────────────────────────────────────────
  async function saveSection(step) {
    const collectors = {
      1: collectSection1,
      2: collectSection2,
      3: collectSection3,
      4: collectSection4,
      5: collectSection5,
    };
    const collector = collectors[step];
    if (!collector) { showToast("Unknown section: " + step, "warn"); return false; }

    const url = SECTION_URLS[step];
    if (!url) { showToast("URL for section " + step + " not defined.", "warn"); return false; }

    try {
      const json = await postJson(url, collector());
      if (json.success) {
        showToast("Section " + step + " saved.");
        return true;
      }
      showToast("Save error: " + (json.error || "Unknown error"), "warn");
      return false;
    } catch (e) {
      showToast("Network error: " + e.message, "warn");
      return false;
    }
  }

  function toggleRMaritalOther(select) {
    const div = document.getElementById("r_marital_others_div");
    const input = document.getElementById("r_marital_others");
    if (!div || !input) return;
    if (select.value === "other") {
      div.style.display = "block";
    } else {
      div.style.display = "none";
      input.value = "";
    }
  }

  async function clearRegistrationForm() {
    document.getElementById("regForm").reset();
    document.querySelectorAll(".rp").forEach(el => el.classList.remove("on"));
    regProblems.length = 0;
    renderProblems();
    document.querySelectorAll(".flist").forEach(el => { el.innerHTML = ""; });
    const curativeSub = document.getElementById("curativeSub");
    if (curativeSub) curativeSub.style.display = "none";
    const othersSpecify = document.getElementById("comorbidities_others_specify");
    if (othersSpecify) othersSpecify.style.display = "none";
    const maritalOthersDiv = document.getElementById("r_marital_others_div");
    if (maritalOthersDiv) maritalOthersDiv.style.display = "none";
    document.querySelectorAll(".date-picker").forEach(el => {
      if (el._flatpickr) {
        el._flatpickr.clear();
      } else {
        el.value = "";
      }
    });
    rp(1);
  }

  // ─── FINAL SAVE BUTTON (panel 5) ─────────────────────────────────────────
  async function saveRegistration() {
    const btn = document.getElementById("regSaveBtn");
    const originalHtml = btn ? btn.innerHTML : "";
    if (btn) { btn.disabled = true; btn.textContent = "Saving…"; }

    try {
      const ok = await saveSection(5);
      if (ok) {
        if (window.DjangoConfig.editMode) {
        showToast("Registration updated successfully!");
        setTimeout(function() {
          window.location.href = window.DjangoConfig.urls.redirect;
        }, 1000);
      } else {
        showToast("Registration saved successfully!");
        clearRegistrationForm();
      }
      }
    } finally {
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = originalHtml;
      }
    }
  }

  // ─── DYNAMIC FIELD RENDERER ───────────────────────────────────────────────
  function fieldHtml(f) {
    if (f.type === "textarea") {
      return `<div class="fl ${f.span || ""}"><label class="lb">${f.label}</label>` +
             `<textarea id="${f.id}" placeholder="${f.placeholder || ""}"></textarea></div>`;
    }
    if (f.type === "select") {
      const opts = (f.options || [""]).map(o => `<option>${o}</option>`).join("");
      return `<div class="fl ${f.span || ""}"><label class="lb">${f.label}</label>` +
             `<select id="${f.id}">${opts}</select></div>`;
    }
    return `<div class="fl ${f.span || ""}"><label class="lb">${f.label}</label>` +
           `<input type="${f.type || "text"}" id="${f.id}" step="${f.step || ""}" ` +
           `placeholder="${f.placeholder || ""}"></div>`;
  }

  function renderFields(targetId, fields) {
    const target = document.getElementById(targetId);
    if (target) target.innerHTML = fields.map(fieldHtml).join("");
  }

  // ─── ON LOAD ──────────────────────────────────────────────────────────────
  document.addEventListener("DOMContentLoaded", function () {

    renderFields("labs-haem", [
      { id:"r_hb",       label:"Hb (g/dL)",         type:"number", step:"0.1"  },
      { id:"r_tlc",      label:"TLC (x10³/uL)",      type:"number", step:"0.01" },
      { id:"r_anc",      label:"ANC (x10³/uL)",      type:"number", step:"0.01" },
      { id:"r_nlr",      label:"NLR",                type:"number", step:"0.1"  },
      { id:"r_platelet", label:"Platelet (x10³/uL)", type:"number"              },
      { id:"r_plr",      label:"PLR",                type:"number", step:"0.1", placeholder:"Plt/ALC ratio" },
      { id:"r_mcv",      label:"MCV (fL)",           type:"number", step:"0.1"  },
      { id:"r_inr",      label:"PT/INR",             type:"number", step:"0.01" },
    ]);

    renderFields("labs-bio", [
      ["r_albumin","Albumin (g/dL)","0.1"],         ["r_globulin","Globulin (g/dL)","0.1"],
      ["r_ldh","LDH (U/L)",""],                     ["r_crp","CRP (mg/L)","0.1"],
      ["r_creatinine","Creatinine (mg/dL)","0.01"], ["r_egfr_lab","eGFR (mL/min)",""],
      ["r_alt","ALT / SGPT (U/L)",""],              ["r_ast","AST / SGOT (U/L)",""],
      ["r_bilirubin","Bilirubin Total (mg/dL)","0.01"], ["r_alp","ALP (U/L)",""],
      ["r_uric","Uric Acid (mg/dL)","0.1"],         ["r_calcium","Calcium (mg/dL)","0.1"],
      ["r_sodium","Sodium (mEq/L)",""],             ["r_potassium","Potassium (mEq/L)","0.1"],
      ["r_tsh_base","TSH (uIU/mL)","0.01"],         ["r_hba1c","HbA1c (%)","0.1"],
    ].map(x => ({ id: x[0], label: x[1], type: "number", step: x[2] })));

    renderFields("labs-marker", [
      ["r_cea","CEA (ng/mL)","0.1"],       ["r_ca199","CA 19-9 (U/mL)","0.1"],
      ["r_ca125","CA 125 (U/mL)","0.1"],   ["r_afp","AFP (ng/mL)","0.1"],
      ["r_psa","PSA (ng/mL)","0.01"],      ["r_ca153","CA 15-3 (U/mL)","0.1"],
      ["r_bhcg","Beta-HCG (IU/L)","0.1"], ["r_calcitonin","Calcitonin (pg/mL)","0.1"],
    ].map(x => ({ id: x[0], label: x[1], type: "number", step: x[2] })));

    if (typeof flatpickr !== "undefined") {
      flatpickr(".date-picker", { dateFormat: "d/m/Y", allowInput: true, closeOnSelect: true });
    }

    ["r_height", "r_weight"].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.addEventListener("input", updateBsa);
    });

    const rDobEl = document.getElementById("r_dob");
    const rAgeEl = document.getElementById("r_age");
    if (rDobEl && rAgeEl) {
      function parseDDMMYYYY(str) {
        const p = str.split("/");
        if (p.length !== 3) return null;
        return new Date(parseInt(p[2]), parseInt(p[1]) - 1, parseInt(p[0]));
      }
      rDobEl.addEventListener("change", function () {
        const raw = this.value;
        if (!raw) { rAgeEl.value = ""; return; }
        const dob = parseDDMMYYYY(raw);
        const today = new Date(); today.setHours(0,0,0,0);
        if (!dob || isNaN(dob.getTime())) {
          this.value = "";
          rAgeEl.value = "";
          return;
        }
        if (dob > today) {
          alert("Date of birth cannot be in the future.");
          this.value = "";
          rAgeEl.value = "";
          return;
        }
        let age = today.getFullYear() - dob.getFullYear();
        const m = today.getMonth() - dob.getMonth();
        if (m < 0 || (m === 0 && today.getDate() < dob.getDate())) {
          age--;
        }
        rAgeEl.value = age;
      });
    }

    const rLateralityEl = document.getElementById("r_laterality");
    const rLateralityPairedContainer = document.getElementById("r_laterality_paired_container");
    const rLateralityPairedEl = document.getElementById("r_laterality_paired");
    if (rLateralityEl && rLateralityPairedContainer && rLateralityPairedEl) {
      function toggleLateralityPaired() {
        if (rLateralityEl.value === "paired_site") {
          rLateralityPairedContainer.style.display = "block";
        } else {
          rLateralityPairedContainer.style.display = "none";
          rLateralityPairedEl.value = "";
        }
      }
      rLateralityEl.addEventListener("change", toggleLateralityPaired);
      toggleLateralityPaired();
    }

    renderProblems();

    if (window.DjangoConfig.editMode) {
    const prefillData = window.DjangoConfig.prefillData;
    
    // Set text, textarea, select values
    for (const key in prefillData) {
      if (prefillData.hasOwnProperty(key)) {
        const val = prefillData[key];
        
        // Try selecting by ID first
        const el = document.getElementById(key);
        if (el) {
          el.value = val;
          // Trigger events
          el.dispatchEvent(new Event('change'));
          el.dispatchEvent(new Event('input'));
        } else {
          // If not found by ID, try selecting by name (e.g. habits duration text inputs or standard radios)
          const radio = document.querySelector(`input[type="radio"][name="${key}"][value="${val}"]`);
          if (radio) {
            radio.checked = true;
            radio.dispatchEvent(new Event('change'));
          } else {
            // For standard text inputs by name
            const txt = document.querySelector(`input[name="${key}"]`);
            if (txt) {
              txt.value = val;
              txt.dispatchEvent(new Event('change'));
              txt.dispatchEvent(new Event('input'));
            }
          }
        }
      }
    }

    // Prefill custom radio groups that use the .rp class
    const customRadios = [
      "sex", "intent_main", "intent_sub", "trial", "surgery", "rad", "consent", "pallref"
    ];
    customRadios.forEach(name => {
      const val = prefillData[name];
      if (val) {
        const input = document.querySelector(`input[type="radio"][name="${name}"][value="${val}"]`);
        if (input) {
          input.checked = true;
          const label = input.closest(".rp");
          if (label) {
            const rrDiv = label.parentElement;
            if (rrDiv) {
              rrDiv.querySelectorAll(".rp").forEach(item => item.classList.remove("on"));
            }
            label.classList.add("on");
          }
          input.dispatchEvent(new Event('change'));
        }
      }
    });

    // Manually trigger conditional layout toggles
    toggleCurativeSub();
    
    const comorbidOthersRadio = document.querySelector('input[name="comorbidities_others"]:checked');
    if (comorbidOthersRadio) {
      toggleComorbiditiesOthers(comorbidOthersRadio);
    }

    // Prefill problems
    const loadedProblems = window.DjangoConfig.problems;
    if (loadedProblems && loadedProblems.length > 0) {
      loadedProblems.forEach(p => {
        regProblems.push(p);
      });
      renderProblems();
    }

    // Prefill files
    const loadedDocs = window.DjangoConfig.documents;
    if (loadedDocs && loadedDocs.length > 0) {
      loadedDocs.forEach(d => {
        let targetId = "";
        if (d.doc_type === "pathology") targetId = "att_path";
        else if (d.doc_type === "molecular") targetId = "att_mol";
        else if (d.doc_type === "imaging") targetId = "att_img";
        else if (d.doc_type === "other") targetId = "att_oth";

        const target = document.getElementById(targetId);
        if (target) {
          target.innerHTML += `<span class="file-pill"><i class="fa-regular fa-file"></i> <a href="${d.url}" target="_blank" style="color: inherit; text-decoration: none;">${d.filename}</a></span>`;
        }
      });
    }
    }

    // Allow deselecting habits & comorbidities radio buttons
    document.querySelectorAll('.comorbidity-panel input[type="radio"]').forEach(radio => {
      // Set initial wasChecked property on load if already checked
      if (radio.checked) {
        radio.wasChecked = true;
      }
      
      radio.addEventListener('click', function() {
        if (this.disabled) return;
        
        if (this.wasChecked) {
          this.checked = false;
          this.wasChecked = false;
          // Trigger change event
          this.dispatchEvent(new Event('change', { bubbles: true }));
          
          // Clear duration input if deselected
          const durationInput = document.querySelector(`input[name="${this.name}_duration_months"]`);
          if (durationInput) {
            durationInput.value = "";
          }
        } else {
          this.wasChecked = true;
          // Set wasChecked = false for all other radios in the same group
          const siblings = document.querySelectorAll(`input[type="radio"][name="${this.name}"]`);
          siblings.forEach(sib => {
            if (sib !== this) {
              sib.wasChecked = false;
            }
          });
          
          // Clear duration input if the newly selected value is not "yes"
          if (this.value !== "yes") {
            const durationInput = document.querySelector(`input[name="${this.name}_duration_months"]`);
            if (durationInput) {
              durationInput.value = "";
            }
          }
        }
      });
    });

    if (window.isFormReadOnly) {
      setTimeout(() => {
        setFormFieldsReadOnly(true);
      }, 100);
    }
  });

  function setFormFieldsReadOnly(readOnly) {
    const form = document.getElementById("regForm");
    if (!form) return;

    form.querySelectorAll("input, select, textarea, button").forEach(el => {
      if (el.name === "csrfmiddlewaretoken") return;
      if (el.id === "edit-mode-btn") return;
      if (el.getAttribute("onclick") && el.getAttribute("onclick").includes("rp(")) return;
      el.disabled = readOnly;
    });

    const addProbBtn = form.querySelector('button[onclick="addProbItem()"]');
    if (addProbBtn) addProbBtn.disabled = readOnly;

    const saveBtn = document.getElementById("regSaveBtn");
    if (saveBtn) {
      saveBtn.style.setProperty("display", readOnly ? "none" : "inline-block", "important");
    }

    // Handle .fdrop (file upload dropzones)
    form.querySelectorAll(".fdrop").forEach(el => {
      if (readOnly) {
        el.style.setProperty("pointer-events", "none", "important");
        el.style.setProperty("opacity", "0.6", "important");
        el.style.setProperty("cursor", "not-allowed", "important");
      } else {
        el.style.removeProperty("pointer-events");
        el.style.removeProperty("opacity");
        el.style.removeProperty("cursor");
      }
    });

    // Handle .rp, .cb (custom radio/checkbox wrappers)
    form.querySelectorAll(".rp, .cb").forEach(el => {
      if (readOnly) {
        el.style.setProperty("pointer-events", "none", "important");
        el.style.setProperty("cursor", "not-allowed", "important");
      } else {
        el.style.removeProperty("pointer-events");
        el.style.removeProperty("cursor");
      }
    });
  }

  window.toggleEditMode = function() {
    window.isFormReadOnly = !window.isFormReadOnly;
    setFormFieldsReadOnly(window.isFormReadOnly);
    const editBtn = document.getElementById("edit-mode-btn");
    if (editBtn) {
      if (window.isFormReadOnly) {
        editBtn.innerHTML = '<i class="fa-solid fa-pen-to-square me-1"></i> Edit Registration';
        editBtn.className = "btn btn-primary btn-sm";
      } else {
        editBtn.innerHTML = '<i class="fa-solid fa-lock me-1"></i> Read-Only Mode';
        editBtn.className = "btn btn-secondary btn-sm";
      }
    }
  };
