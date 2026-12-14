/* ══════════════════════════════════════════════════════════════════════════
   ICDO AUTOCOMPLETE JAVASCRIPT
   ══════════════════════════════════════════════════════════════════════════ */

class ICDOAutocomplete {
  /**
   * Initialize autocomplete for a single ICDO field.
   *
   * @param {string} inputSelector - CSS selector for the input field (e.g., '#primary_site_input')
   * @param {string} dropdownSelector - CSS selector for the dropdown container
   * @param {string} fieldType - 'topography' or 'morphology'
   * @param {string} codeInputName - Name attribute of hidden input storing the code
   * @param {string} descFieldId - ID of the description field to auto-fill
   * @param {string} icd10FieldId - ID of the ICD-10 field to auto-fill (optional)
   */
  constructor(inputSelector, dropdownSelector, fieldType, codeInputName, descFieldId, icd10FieldId) {
    this.inputElement = document.querySelector(inputSelector);
    this.dropdownElement = document.querySelector(dropdownSelector);
    this.fieldType = fieldType;
    this.codeInputName = codeInputName;
    this.descFieldId = descFieldId;
    this.icd10FieldId = icd10FieldId;

    if (!this.inputElement || !this.dropdownElement) {
      console.warn(`ICDOAutocomplete: Missing elements for ${inputSelector}`);
      return;
    }

    this.init();
  }

  init() {
    // Listen for input events
    this.inputElement.addEventListener('input', (e) => this.handleInput(e));

    // Close dropdown on blur
    this.inputElement.addEventListener('blur', () => {
      setTimeout(() => this.closeDropdown(), 200);
    });

    // Prevent closing when clicking inside dropdown
    this.dropdownElement.addEventListener('mousedown', (e) => {
      e.preventDefault();
    });
  }

  /**
   * Handle input change - fetch and display filtered options
   */
  async handleInput(e) {
    const search = e.target.value.trim();

    if (search.length === 0) {
      this.closeDropdown();
      return;
    }

    try {
      const baseUrl = window.ICDO_API_URL || '/cancer-registry/api/icdo-options/';
      const response = await fetch(
        `${baseUrl}?type=${this.fieldType}&search=${encodeURIComponent(search)}`
      );

      if (!response.ok) {
        console.error('API Error:', response.status);
        this.showError('Error fetching options');
        return;
      }

      const data = await response.json();
      this.showDropdown(data.options);
    } catch (error) {
      console.error('Fetch Error:', error);
      this.showError('Network error');
    }
  }

  /**
   * Display dropdown with options
   */
  showDropdown(options) {
    this.dropdownElement.innerHTML = '';

    if (!options || options.length === 0) {
      this.dropdownElement.innerHTML = '<div class="icdo-option-empty">No results found</div>';
      this.dropdownElement.style.display = 'block';
      return;
    }

    options.forEach((opt) => {
      const item = document.createElement('div');
      item.className = 'icdo-option';

      // Format display text: "CODE — Description — ICD10" (if applicable)
      let displayText = `<span class="icdo-code">${opt.code}</span>`;
      displayText += ` — <span class="icdo-description">${opt.description}</span>`;

      if (opt.icd10) {
        displayText += ` — <span class="icdo-icd10">${opt.icd10}</span>`;
      }

      item.innerHTML = displayText;

      // Store data attributes for selection
      item.dataset.code = opt.code;
      item.dataset.description = opt.description;
      item.dataset.icd10 = opt.icd10 || '';

      // Handle click selection
      item.addEventListener('click', () => this.selectOption(item));

      this.dropdownElement.appendChild(item);
    });

    this.dropdownElement.style.display = 'block';
  }

  /**
   * Handle option selection
   */
  selectOption(item) {
    const code = item.dataset.code;
    const description = item.dataset.description;
    const icd10 = item.dataset.icd10;

    // Fill input field with code
    this.inputElement.value = code;

    // Fill hidden code input with form-submittable value
    const codeInput = document.querySelector(`input[name="${this.codeInputName}"]`);
    if (codeInput) {
      codeInput.value = code;
    }

    // Auto-fill description field
    if (this.descFieldId) {
      const descField = document.getElementById(this.descFieldId);
      if (descField) {
        descField.value = description;
      }
    }

    // Auto-fill ICD-10 field if available and populated
    if (icd10 && this.icd10FieldId) {
      const icd10Field = document.getElementById(this.icd10FieldId);
      if (icd10Field) {
        icd10Field.value = icd10;
      }
    }

    this.closeDropdown();
  }

  /**
   * Close dropdown
   */
  closeDropdown() {
    this.dropdownElement.style.display = 'none';
    this.dropdownElement.innerHTML = '';
  }

  /**
   * Show error message in dropdown
   */
  showError(message) {
    this.dropdownElement.innerHTML = `<div class="icdo-option-empty" style="color: #dc3545;">${message}</div>`;
    this.dropdownElement.style.display = 'block';
  }
}

/**
 * Initialize all ICDO autocomplete fields on page load
 */
document.addEventListener('DOMContentLoaded', function () {
  // ═══════════════════════════════════════════════════════════════════════
  // NEW FORM INITIALIZERS (user_home.html)
  // ═══════════════════════════════════════════════════════════════════════
  
  // Initialize Primary Site (Topography)
  if (document.getElementById('icdo_primary_site_input')) {
    new ICDOAutocomplete(
      '#icdo_primary_site_input',
      '#icdo_primary_site_dropdown',
      'topography',
      'icdo3_primary_site',
      'topography_description',
      'icd10_tumor_site_code'
    );
  }

  // Initialize Primary Histology (Morphology)
  if (document.getElementById('icdo_primary_histology_input')) {
    new ICDOAutocomplete(
      '#icdo_primary_histology_input',
      '#icdo_primary_histology_dropdown',
      'morphology',
      'icdo3_primary_histology',
      'tumor_morphology_description',
      'icd10_tumor_site_code'
    );
  }

  // Initialize Secondary Site (Topography)
  if (document.getElementById('icdo_secondary_site_input')) {
    new ICDOAutocomplete(
      '#icdo_secondary_site_input',
      '#icdo_secondary_site_dropdown',
      'topography',
      'icdo3_secondary_site',
      'secondary_site_description',
      'icd10_tumor_site_code'
    );
  }

  // Initialize Metastasis Morphology
  if (document.getElementById('icdo_metastasis_morphology_input')) {
    new ICDOAutocomplete(
      '#icdo_metastasis_morphology_input',
      '#icdo_metastasis_morphology_dropdown',
      'morphology',
      'icdo3_metastasis_morphology',
      'morphology_of_metastasis_description',
      'icd10_tumor_site_code'
    );
  }

  // ═══════════════════════════════════════════════════════════════════════
  // EDIT FORM INITIALIZERS (edit_core_form.html)
  // ═══════════════════════════════════════════════════════════════════════
  
  // Initialize Primary Site (Topography) - Edit Form
  if (document.getElementById('edit_icdo_primary_site_input')) {
    new ICDOAutocomplete(
      '#edit_icdo_primary_site_input',
      '#edit_icdo_primary_site_dropdown',
      'topography',
      'icdo3_primary_site',
      'edit_topography_description',
      'edit_icd10_tumor_site_code'
    );
  }

  // Initialize Primary Histology (Morphology) - Edit Form
  if (document.getElementById('edit_icdo_primary_histology_input')) {
    new ICDOAutocomplete(
      '#edit_icdo_primary_histology_input',
      '#edit_icdo_primary_histology_dropdown',
      'morphology',
      'icdo3_primary_histology',
      'edit_tumor_morphology_description',
      'edit_icd10_tumor_site_code'
    );
  }

  // Initialize Secondary Site (Topography) - Edit Form
  if (document.getElementById('edit_icdo_secondary_site_input')) {
    new ICDOAutocomplete(
      '#edit_icdo_secondary_site_input',
      '#edit_icdo_secondary_site_dropdown',
      'topography',
      'icdo3_secondary_site',
      'edit_secondary_site_description',
      'edit_icd10_tumor_site_code'
    );
  }

  // Initialize Metastasis Morphology - Edit Form
  if (document.getElementById('edit_icdo_metastasis_morphology_input')) {
    new ICDOAutocomplete(
      '#edit_icdo_metastasis_morphology_input',
      '#edit_icdo_metastasis_morphology_dropdown',
      'morphology',
      'icdo3_metastasis_morphology',
      'edit_morphology_of_metastasis_description',
      'edit_icd10_tumor_site_code'
    );
  }
});
