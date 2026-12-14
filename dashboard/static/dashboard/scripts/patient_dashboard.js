// patient_dashboard.js
// Reads dynamic config from the embedded JSON script block
const pdConfig = JSON.parse(document.getElementById('patient-dashboard-config').textContent);

let visibleItemsCount = 3;
let activeFilter = 'all';

document.addEventListener("DOMContentLoaded", function () {
    // Fast, smooth fade-in animations instead of blocking delay transitions
    gsap.from(".animate-down", { y: -20, opacity: 0, duration: 0.4, ease: "power2.out" });
    gsap.from(".animate-up", { y: 20, opacity: 0, duration: 0.4, ease: "power2.out" });

    // Initialize Bootstrap tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize unified clinical timeline grouping & filtering
    setupTimeline();

    // Scroll to section if specified in config
    if (pdConfig.sectionId) {
        const target = document.getElementById(pdConfig.sectionId);
        if (target) {
            window.addEventListener('load', function () {
                target.scrollIntoView({ behavior: 'smooth' });
            });
            if (document.readyState === 'complete') {
                target.scrollIntoView({ behavior: 'smooth' });
            }
        }
    }
});

function setupTimeline() {
    const timeline = document.getElementById('clinical-timeline');
    if (!timeline) return;

    // 1. Group consecutive older nodes (index >= 3)
    const nodes = Array.from(timeline.querySelectorAll('.timeline-node:not(.type-registration)'));
    if (nodes.length > 3) {
        const olderNodes = nodes.slice(3);
        let currentGroupType = null;
        let currentGroupYear = null;
        let currentGroupNodes = [];
        let groupCounter = 0;

        function commitGroup() {
            if (currentGroupNodes.length < 2) {
                currentGroupNodes = [];
                return;
            }

            groupCounter++;
            const groupId = `timeline-group-${groupCounter}`;
            const firstNode = currentGroupNodes[0];

            // Create group header node
            const headerNode = document.createElement('div');
            headerNode.className = 'timeline-node timeline-group-header';
            headerNode.setAttribute('data-group-id', groupId);
            headerNode.setAttribute('data-event-type', currentGroupType);
            
            let titleText = '';
            let iconClass = '';
            let themeClass = '';
            if (currentGroupType === 'followup') {
                titleText = `${currentGroupYear} Follow-up Visits (${currentGroupNodes.length} events)`;
                iconClass = 'fa-calendar-check text-primary';
                themeClass = 'border-primary bg-primary bg-opacity-10';
            } else if (currentGroupType === 'chemo') {
                titleText = `Chemotherapy Course (${currentGroupNodes.length} cycles)`;
                iconClass = 'fa-syringe text-success';
                themeClass = 'border-success bg-success bg-opacity-10';
            } else if (currentGroupType === 'rt') {
                titleText = `Radiotherapy Course (${currentGroupNodes.length} courses)`;
                iconClass = 'fa-circle-radiation text-danger';
                themeClass = 'border-danger bg-danger bg-opacity-10';
            } else if (currentGroupType === 'surgery') {
                titleText = `Surgical Interventions (${currentGroupNodes.length} events)`;
                iconClass = 'fa-procedures text-info';
                themeClass = 'border-info bg-info bg-opacity-10';
            }

            headerNode.innerHTML = `
                <div class="node-title text-muted fw-bold small p-2 rounded border-start border-3 ${themeClass} d-flex justify-content-between align-items-center" style="cursor: pointer; margin-top: 5px; margin-bottom: 10px;">
                    <span><i class="fa-solid ${iconClass} me-2"></i> ${titleText}</span>
                    <i class="fa-solid fa-chevron-right group-chevron transition-transform"></i>
                </div>
            `;

            // Insert header before the first node of the group
            timeline.insertBefore(headerNode, firstNode);

            // Mark all nodes in the group as grouped and collapsed
            currentGroupNodes.forEach(node => {
                node.setAttribute('data-grouped-by', groupId);
                node.style.display = 'none';
            });

            // Add toggle click listener
            headerNode.querySelector('.node-title').addEventListener('click', () => {
                const isCollapsed = currentGroupNodes[0].style.display === 'none';
                currentGroupNodes.forEach(node => {
                    node.style.display = isCollapsed ? 'block' : 'none';
                });
                headerNode.classList.toggle('group-expanded', isCollapsed);
            });

            currentGroupNodes = [];
        }

        olderNodes.forEach((node) => {
            const type = node.getAttribute('data-event-type');
            const dateStr = node.getAttribute('data-date');
            const year = dateStr ? dateStr.substring(0, 4) : '';

            let shouldGroup = false;
            if (currentGroupType === type) {
                if (type === 'followup' && currentGroupYear === year) {
                    shouldGroup = true;
                } else if (type !== 'followup') {
                    shouldGroup = true;
                }
            }

            if (shouldGroup) {
                currentGroupNodes.push(node);
            } else {
                commitGroup();
                currentGroupType = type;
                currentGroupYear = year;
                currentGroupNodes = [node];
            }
        });

        commitGroup();
    }

    // 2. Set up Filter Button click listeners
    const filterBtns = document.querySelectorAll('#timeline-filters .filter-btn');
    filterBtns.forEach(btn => {
        btn.addEventListener('click', function () {
            filterBtns.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            activeFilter = this.getAttribute('data-filter');
            updateTimelineDisplay();
        });
    });

    // 3. Set up "Show More" Button click listener
    const loadMoreBtn = document.getElementById('load-more-btn');
    if (loadMoreBtn) {
        loadMoreBtn.addEventListener('click', function () {
            visibleItemsCount += 10;
            updateTimelineDisplay();
        });
    }

    // 4. Initial update
    updateTimelineDisplay();
}

function updateTimelineDisplay() {
    const timeline = document.getElementById('clinical-timeline');
    if (!timeline) return;

    const showMoreContainer = document.getElementById('show-more-container');

    // All children of the timeline container except registration node and show more container
    const allItems = Array.from(timeline.children).filter(el => {
        return el.id !== 'registration-node' && el.id !== 'show-more-container';
    });

    if (activeFilter === 'all') {
        // Show group headers
        const groupHeaders = timeline.querySelectorAll('.timeline-group-header');
        groupHeaders.forEach(el => el.style.display = 'block');

        // Hide/show grouped nodes based on their parent header expanded state
        const groupedNodes = timeline.querySelectorAll('[data-grouped-by]');
        groupedNodes.forEach(el => {
            const groupId = el.getAttribute('data-grouped-by');
            const header = timeline.querySelector(`.timeline-group-header[data-group-id="${groupId}"]`);
            const isHeaderVisible = header && header.style.display !== 'none';
            if (isHeaderVisible && header.classList.contains('group-expanded')) {
                el.style.display = 'block';
            } else {
                el.style.display = 'none';
            }
        });

        // Paginate root-level items (ungrouped nodes + group headers)
        const rootItems = allItems.filter(el => !el.hasAttribute('data-grouped-by'));
        
        let visibleRootCount = 0;
        rootItems.forEach((el) => {
            if (visibleRootCount < visibleItemsCount) {
                el.style.display = 'block';
                visibleRootCount++;
            } else {
                el.style.display = 'none';
                // If it is a group header, also make sure its children are hidden
                if (el.classList.contains('timeline-group-header')) {
                    const groupId = el.getAttribute('data-group-id');
                    const children = timeline.querySelectorAll(`[data-grouped-by="${groupId}"]`);
                    children.forEach(c => c.style.display = 'none');
                }
            }
        });

        // Toggle show more button
        if (rootItems.length > visibleItemsCount) {
            if (showMoreContainer) showMoreContainer.style.display = 'block';
        } else {
            if (showMoreContainer) showMoreContainer.style.display = 'none';
        }

    } else {
        // Specific filter (chemo, rt, surgery, followup)
        // Hide all group headers
        const groupHeaders = timeline.querySelectorAll('.timeline-group-header');
        groupHeaders.forEach(el => el.style.display = 'none');

        // Show all matching nodes (even if grouped), hide non-matching nodes
        const allNodes = timeline.querySelectorAll('.timeline-node:not(.timeline-group-header):not(.type-registration)');
        allNodes.forEach(node => {
            const type = node.getAttribute('data-event-type');
            if (type === activeFilter) {
                node.style.display = 'block';
            } else {
                node.style.display = 'none';
            }
        });

        // Hide "Show More" button in filter mode
        if (showMoreContainer) showMoreContainer.style.display = 'none';
    }

    // Always ensure registration node is visible
    const regNode = document.getElementById('registration-node');
    if (regNode) {
        regNode.style.display = 'block';
    }
}

function saveNextFollowup() {
    const date = document.getElementById('nextVisitDatePicker').value;
    const notes = document.getElementById('nextVisitNotes').value;
    if (!date) {
        alert("Please select a date");
        return;
    }

    const formData = new FormData();
    formData.append('title', 'Follow-up with ' + pdConfig.patientName);
    formData.append('patient_id', pdConfig.patientId);
    formData.append('date', date);
    formData.append('start_time', '09:00');
    formData.append('duration', '1');
    formData.append('urgency', 'medium');
    formData.append('notes', notes);
    formData.append('csrfmiddlewaretoken', pdConfig.csrfToken);

    fetch(pdConfig.getSchedulesUrl, {
        method: 'POST',
        body: formData,
        headers: {
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const formattedDate = new Date(date).toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
            
            // Update inline display
            const displayEl = document.getElementById('nextFollowupDisplay');
            const dateEl = document.getElementById('nextFollowupDate');
            if (displayEl) displayEl.style.display = 'block';
            if (dateEl) dateEl.innerText = formattedDate;

            // Update Header Vitals bar
            const headerTile = document.getElementById('headerNextVisitTile');
            const headerDate = document.getElementById('headerNextVisitDate');
            const headerDivider = document.getElementById('headerNextVisitDivider');
            if (headerTile) headerTile.style.display = 'block';
            if (headerDivider) headerDivider.style.display = 'block';
            if (headerDate) headerDate.innerText = formattedDate;

            // Close modal
            const modalEl = document.getElementById('scheduleFollowupModal');
            const modalInst = bootstrap.Modal.getInstance(modalEl) || new bootstrap.Modal(modalEl);
            modalInst.hide();
            alert("Next follow-up scheduled for " + formattedDate);
        } else {
            alert("Error scheduling follow-up: " + (data.error || "Unknown error"));
        }
    })
    .catch(err => {
        console.error(err);
        alert("An error occurred while saving the schedule.");
    });
}
