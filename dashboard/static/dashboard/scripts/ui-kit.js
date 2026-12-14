// Initialize all tooltips
var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
    return new bootstrap.Tooltip(tooltipTriggerEl);
});

// Initialize all popovers
var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
    return new bootstrap.Popover(popoverTriggerEl);
});

// Pain Scale Range Slider
const painScaleEl = document.getElementById('painScale');
if (painScaleEl) {
    painScaleEl.addEventListener('input', function() {
        const painValueEl = document.getElementById('painValue');
        if (painValueEl) {
            painValueEl.textContent = this.value;
        }
    });
}

// Upload Zone Click Handler
document.querySelectorAll('.upload-zone').forEach(function(zone) {
    zone.addEventListener('click', function() {
        // Create hidden file input and trigger click
        const input = document.createElement('input');
        input.type = 'file';
        input.multiple = true;
        input.accept = '.pdf,.jpg,.jpeg,.png';
        input.click();
        
        input.addEventListener('change', function() {
            if (this.files.length > 0) {
                console.log('Files selected:', this.files);
                // Handle file upload logic here
            }
        });
    });
});

// Drag and Drop for Upload Zone
document.querySelectorAll('.upload-zone').forEach(function(zone) {
    zone.addEventListener('dragover', function(e) {
        e.preventDefault();
        this.style.borderColor = 'var(--icmr-teal)';
        this.style.background = '#e8f4f8';
    });
    
    zone.addEventListener('dragleave', function(e) {
        e.preventDefault();
        this.style.borderColor = '#cbd5e1';
        this.style.background = '#f8fafc';
    });
    
    zone.addEventListener('drop', function(e) {
        e.preventDefault();
        this.style.borderColor = '#cbd5e1';
        this.style.background = '#f8fafc';
        
        const files = e.dataTransfer.files;
        console.log('Files dropped:', files);
        // Handle file upload logic here
    });
});
