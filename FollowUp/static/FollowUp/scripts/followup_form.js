let currentSection = 1;

    document.addEventListener("DOMContentLoaded", function() {
        const pageConfig = document.getElementById("followup-page-config");
        const config = pageConfig ? pageConfig.dataset : {};
        const isEditMode = config.editMode === "true";

        if (isEditMode) {
            const initialDataElement = document.getElementById("followup-initial-data");
            const initialData = initialDataElement ? JSON.parse(initialDataElement.textContent) : {};
            Object.entries(initialData).forEach(([name, value]) => {
                const inputs = document.querySelectorAll(`[name="${name}"]`);
                if (!inputs.length || value === null || value === undefined) return;
                inputs.forEach((input) => {
                    if (input.type === "checkbox") {
                        input.checked = Array.isArray(value) && value.map(String).includes(String(input.value));
                    } else if (input.type === "radio") {
                        input.checked = String(input.value) === String(value);
                    } else if (input.type !== "file") {
                        input.value = value;
                    }
                });

                const hiddenInput = document.getElementById(name);
                if (hiddenInput && hiddenInput.type === "hidden") {
                    const row = hiddenInput.parentElement.querySelector(".grade-row");
                    if (row) {
                        row.querySelectorAll(".grade-pill").forEach((pill) => {
                            const grade = pill.dataset.grade;
                            if (grade && String(grade) === String(value)) {
                                pill.classList.add("active");
                            } else {
                                pill.classList.remove("active");
                            }
                        });
                    }
                }
            });
        }

        const lastDateVal = config.lastVisitDate || "";
        let minDateOpt = false;
        if (lastDateVal) {
            const parts = lastDateVal.split('/');
            minDateOpt = new Date(parts[2], parts[1]-1, parts[0]);
        }

        if (typeof flatpickr !== "undefined") {
            flatpickr(".date-picker:not([name='next_visit_date'])", {
                dateFormat: "d/m/Y",
                allowInput: true,
                closeOnSelect: true
            });
            flatpickr("input[name='next_visit_date']", {
                dateFormat: "d/m/Y",
                allowInput: true,
                closeOnSelect: true,
                minDate: minDateOpt || null
            });
        }

        const cycleInput = document.querySelector('input[name="cycle_treatment_day"]');
        const dateOfFollowup = document.querySelector('input[name="date_of_followup"]');

        function updateCycleDay() {
            if (!cycleInput) return;
            
            const currentVisitDate = dateOfFollowup ? dateOfFollowup.value : "";
            const lastCycleStr = config.lastCycleDay || "";
            const nextCycleN = config.nextVisitNo || "";
            
            let newValue = `Cycle ${nextCycleN} Day 1`;

            if (lastCycleStr) {
                let dayM = 1;
                const match = lastCycleStr.match(/Day\s*(\d+)/i);
                if (match) {
                    dayM = parseInt(match[1], 10);
                }
                if (currentVisitDate && currentVisitDate === lastDateVal) {
                    newValue = `Cycle ${nextCycleN} Day ${dayM}`;
                } else {
                    newValue = `Cycle ${nextCycleN} Day ${dayM + 1}`;
                }
            }

            // Overwrite if it's empty or already matches a generic "Cycle X Day Y" pattern
            if (!cycleInput.value || /^Cycle\s+\d+\s+Day\s+\d+$/i.test(cycleInput.value)) {
                cycleInput.value = newValue;
            }
        }

        if (dateOfFollowup) {
            if (!dateOfFollowup.value) {
                const today = new Date();
                dateOfFollowup.value = `${String(today.getDate()).padStart(2, "0")}/${String(today.getMonth() + 1).padStart(2, "0")}/${today.getFullYear()}`;
            }
            if (!isEditMode) {
                updateCycleDay();
                dateOfFollowup.addEventListener("change", updateCycleDay);
            }
        } else if (cycleInput && !cycleInput.value) {
            updateCycleDay();
        }
        
        const lastFollowupInput = document.querySelector('input[name="last_followup_date"]');
        if (lastFollowupInput && !lastFollowupInput.value && lastDateVal) {
            lastFollowupInput.value = lastDateVal;
        }

        const completionDateInput = document.getElementById("date_of_completion_of_this_form");
        if (completionDateInput && !completionDateInput.value) {
            const today = new Date();
            completionDateInput.value = `${String(today.getDate()).padStart(2, "0")}/${String(today.getMonth() + 1).padStart(2, "0")}/${today.getFullYear()}`;
        }

        document.getElementById("followUpForm").addEventListener("submit", buildHiddenNotes);
        
        document.getElementById("printFollowupBtn")?.addEventListener("click", () => window.print());

        document.querySelectorAll(".wizard-item").forEach(item => {
            item.addEventListener("click", function() {
                const step = parseInt(this.dataset.step, 10);
                if (!isNaN(step)) window.goToStep(step);
            });
        });

        document.querySelectorAll(".grade-pill").forEach(pill => {
            pill.addEventListener("click", function() {
                const hiddenId = this.dataset.hiddenId;
                const grade = this.dataset.grade;
                if (hiddenId && grade) window.selectGrade(this, hiddenId, grade);
            });
        });

        document.getElementById("prevBtn")?.addEventListener("click", () => window.goToStep(currentSection - 1));
        document.getElementById("nextBtn")?.addEventListener("click", () => window.goToStep(currentSection + 1));

        initAttachedDocuments();
        showSection(1);
    });

    function formatFileSize(bytes) {
        if (!bytes) return "0 KB";
        const units = ["B", "KB", "MB", "GB"];
        const sizeIndex = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
        const size = bytes / Math.pow(1024, sizeIndex);
        return `${size.toFixed(sizeIndex === 0 ? 0 : 1)} ${units[sizeIndex]}`;
    }

    function setInputFiles(input, files) {
        const dataTransfer = new DataTransfer();
        files.forEach((file) => dataTransfer.items.add(file));
        input.files = dataTransfer.files;
    }

    function renderAttachedFiles(input) {
        const list = document.querySelector(`[data-file-list="${input.id}"]`);
        if (!list) return;
        const files = Array.from(input.files);
        list.innerHTML = "";

        files.forEach((file, index) => {
            const item = document.createElement("div");
            item.className = "attached-file-item";
            const fileDetails = document.createElement("div");
            fileDetails.className = "d-flex align-items-center min-w-0";

            const icon = document.createElement("i");
            icon.className = "fa-solid fa-file-lines text-icmr-blue";

            const name = document.createElement("span");
            name.className = "attached-file-name";
            name.textContent = file.name;

            const size = document.createElement("span");
            size.className = "attached-file-size";
            size.textContent = formatFileSize(file.size);

            const removeButton = document.createElement("button");
            removeButton.type = "button";
            removeButton.className = "attached-file-remove";
            removeButton.setAttribute("aria-label", `Remove ${file.name}`);
            removeButton.innerHTML = '<i class="fa-solid fa-xmark"></i>';
            removeButton.addEventListener("click", () => {
                const remainingFiles = Array.from(input.files).filter((_, fileIndex) => fileIndex !== index);
                setInputFiles(input, remainingFiles);
                renderAttachedFiles(input);
            });

            fileDetails.append(icon, name, size);
            item.append(fileDetails, removeButton);
            list.appendChild(item);
        });
    }

    function addAttachedFiles(input, incomingFiles) {
        const existingFiles = Array.from(input.files);
        const nextFiles = [...existingFiles, ...Array.from(incomingFiles)];
        setInputFiles(input, nextFiles);
        renderAttachedFiles(input);
    }

    function initAttachedDocuments() {
        document.querySelectorAll(".file-drop[data-file-input]").forEach((dropZone) => {
            const input = document.getElementById(dropZone.dataset.fileInput);
            if (!input) return;

            dropZone.addEventListener("click", () => input.click());
            dropZone.addEventListener("keydown", (event) => {
                if (event.key === "Enter" || event.key === " ") {
                    event.preventDefault();
                    input.click();
                }
            });
            input.addEventListener("change", () => renderAttachedFiles(input));

            ["dragenter", "dragover"].forEach((eventName) => {
                dropZone.addEventListener(eventName, (event) => {
                    event.preventDefault();
                    dropZone.classList.add("dragover");
                });
            });

            ["dragleave", "drop"].forEach((eventName) => {
                dropZone.addEventListener(eventName, (event) => {
                    event.preventDefault();
                    dropZone.classList.remove("dragover");
                });
            });

            dropZone.addEventListener("drop", (event) => {
                if (event.dataTransfer && event.dataTransfer.files.length) {
                    addAttachedFiles(input, event.dataTransfer.files);
                }
            });
        });
    }

    function buildHiddenNotes() {
        // No longer needed, inputs match model columns.
    }

    function validateStep(stepNum) {
        const section = document.getElementById(`section-${stepNum}`);
        if (!section) return true;
        const inputs = section.querySelectorAll("input[required], select[required], textarea[required]");
        for (const input of inputs) {
            if (input.offsetParent !== null && !input.value.trim()) {
                input.reportValidity();
                return false;
            }
        }
        return true;
    }

    window.goToStep = function(step) {
        if (step < 1 || step > 4 || step === currentSection) return;
        if (step > currentSection) {
            for (let s = currentSection; s < step; s++) {
                if (!validateStep(s)) return;
            }
        }
        currentSection = step;
        showSection(step);
    };

    function showSection(step) {
        document.querySelectorAll(".form-section-wizard").forEach((section) => {
            section.classList.add("hidden-section");
        });
        
        const currentSec = document.getElementById(`section-${step}`);
        if (currentSec) currentSec.classList.remove("hidden-section");

        document.querySelectorAll(".wizard-item").forEach((item, index) => {
            const itemStep = index + 1;
            item.classList.toggle("active", itemStep === step);
            item.classList.toggle("completed", itemStep < step);
        });

        const progressFill = document.getElementById("wizardProgressBar");
        if (progressFill) progressFill.style.width = `${step * 25}%`;

        const prevBtn = document.getElementById("prevBtn");
        if (prevBtn) {
            if (step > 1) prevBtn.classList.remove("hidden-section");
            else prevBtn.classList.add("hidden-section");
        }
        
        const nextBtn = document.getElementById("nextBtn");
        if (nextBtn) {
            if (step < 4) nextBtn.classList.remove("hidden-section");
            else nextBtn.classList.add("hidden-section");
        }
        
        const submitBtn = document.getElementById("submitBtn");
        if (submitBtn) {
            if (step === 4) submitBtn.classList.remove("hidden-section");
            else submitBtn.classList.add("hidden-section");
        }

        const wizard = document.querySelector(".wizard-modern");
        if (wizard) wizard.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    window.selectGrade = function(el, hiddenId, value) {
        const row = el.closest(".grade-row");
        row.querySelectorAll(".grade-pill").forEach((pill) => pill.classList.remove("active"));
        el.classList.add("active");
        const hiddenInput = document.getElementById(hiddenId);
        if (hiddenInput) hiddenInput.value = value;
    };
