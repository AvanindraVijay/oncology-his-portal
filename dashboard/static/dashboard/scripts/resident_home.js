// Get configurations from the script tag
const configEl = document.getElementById('resident-config');
const config = configEl ? JSON.parse(configEl.textContent) : {
    todayDate: new Date().toISOString().split('T')[0],
    calMonth: new Date().getMonth() + 1,
    calYear: new Date().getFullYear(),
    getSchedulesUrl: '',
    getCalendarUrl: '',
    createScheduleUrl: '',
    editScheduleUrl: '',
    deleteScheduleUrlTemplate: ''
};

let currentSelectedDate = config.todayDate;
const TODAY_DATE = config.todayDate;
let currentCalendarMonth = config.calMonth;
let currentCalendarYear = config.calYear;

// Instantly clean query parameters from the address bar URL
if (window.location.search) {
    window.history.replaceState({}, '', window.location.pathname);
}

document.addEventListener("DOMContentLoaded", function() {
    // 1. Entrance Animations
    if (typeof gsap !== 'undefined') {
        gsap.from(".animate-down", { y: -50, opacity: 0, duration: 1, ease: "power3.out" });
        gsap.from(".animate-up", { y: 50, opacity: 0, duration: 0.8, stagger: 0.2, delay: 0.3, ease: "power3.out" });
    }

    // 2. Chart logic
    if (typeof ApexCharts !== 'undefined' && document.querySelector("#deptChart")) {
        const options = {
            series: [44, 55, 13, 33],
            chart: { type: 'donut', height: 260, fontFamily: 'Inter, sans-serif' },
            labels: ['Lung', 'Breast', 'Oral', 'Cervix'],
            colors: ['#003366', '#17a2b8', '#dc3545', '#ffc107'],
            dataLabels: { enabled: false },
            legend: { position: 'bottom' },
            plotOptions: { pie: { donut: { size: '65%', labels: { show: true, total: { show: true, label: 'Cases', fontSize: '12px', fontWeight: 600, color: '#64748b' } } } } }
        };
        const chart = new ApexCharts(document.querySelector("#deptChart"), options);
        chart.render();
    }
    
    // 3. Edit Schedule Modal Handler
    const editModal = document.getElementById('editScheduleModal');
    if (editModal) {
        editModal.addEventListener('show.bs.modal', function(event) {
            const button = event.relatedTarget;
            document.getElementById('edit_schedule_id').value = button.getAttribute('data-id');
            document.getElementById('edit_title').value = button.getAttribute('data-title');
            document.getElementById('edit_patient_id').value = button.getAttribute('data-patient');
            document.getElementById('edit_date').value = button.getAttribute('data-date');
            document.getElementById('edit_start_time').value = button.getAttribute('data-time');
            document.getElementById('edit_urgency').value = button.getAttribute('data-urgency');
            document.getElementById('edit_duration').value = button.getAttribute('data-duration');
        });
    }

    // --- 🚀 SAFE ROBUST AUTO SEARCH LOGIC ---
    const patientSearch = document.getElementById('patientSearchInput');
    const patientTable = document.getElementById('patientTableBody');

    // Only run if both the search box and the table are found on the page
    if (patientSearch && patientTable) {
        patientSearch.addEventListener('input', function() {
            const query = this.value.toLowerCase().trim();
            const rows = patientTable.querySelectorAll('tr');

            rows.forEach(row => {
                // Skip rows that don't have enough data (like "No patients found")
                if (row.cells.length < 2) return;

                // Targeting Cell 0 (Name) and Cell 1 (UHID)
                const nameText = row.cells[0].textContent.toLowerCase();
                const uhidText = row.cells[1].textContent.toLowerCase();

                if (nameText.includes(query) || uhidText.includes(query)) {
                    row.style.display = ""; 
                } else {
                    row.style.display = "none"; 
                }
            });
        });
        console.log("Search initialized successfully.");
    } else {
        console.error("Search failed to init: Check if patientSearchInput and patientTableBody IDs exist in HTML.");
    }
    
    // 4. Initial refresh of Today's OPD count on page load
    setTimeout(function() {
        const isReload = performance.getEntriesByType('navigation')[0]?.type === 'reload';
        const savedDate = isReload ? sessionStorage.getItem('selectedDate') : null;
        const savedMonth = isReload ? sessionStorage.getItem('selectedMonth') : null;
        const savedYear = isReload ? sessionStorage.getItem('selectedYear') : null;

        if (savedDate && savedDate !== TODAY_DATE) {
            currentSelectedDate = savedDate;
            currentCalendarMonth = parseInt(savedMonth) || currentCalendarMonth;
            currentCalendarYear = parseInt(savedYear) || currentCalendarYear;
            changeMonth(currentCalendarMonth, currentCalendarYear);
            loadSchedules(savedDate);
            refreshTodayOPDCount();
        } else {
            sessionStorage.removeItem('selectedDate');
            sessionStorage.removeItem('selectedMonth');
            sessionStorage.removeItem('selectedYear');
            goToToday();
        }
    }, 100);

    // 5. Make table rows clickable
    document.querySelectorAll('.table-custom tbody tr[data-href]').forEach(row => {
        row.addEventListener('click', function(e) {
            if (e.target.closest('a') || e.target.closest('button') || e.target.closest('input') || e.target.closest('.btn-review-icon') || e.target.closest('.action-btn')) {
				return;
            }
            window.location.href = this.dataset.href;
        });
    });
}); // End of DOMContentLoaded

// Function to get CSRF token for Django
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Function to format date for display (e.g., "Jan 15, 2024")
function formatDateDisplay(dateStr) {
    const date = new Date(dateStr);
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
    return {
        short: `${months[date.getMonth()]} ${date.getDate()}, ${date.getFullYear()}`,
        day: days[date.getDay()]
    };
}

// Function to format time (e.g., "2:30 PM")
function formatTime(timeStr) {
    const [hours, minutes] = timeStr.split(':');
    const hour = parseInt(hours);
    const ampm = hour >= 12 ? 'PM' : 'AM';
    const displayHour = hour % 12 || 12;
    return `${displayHour}:${minutes} ${ampm}`;
}

// Function to load schedules via AJAX
function loadSchedules(date) {
    const eventsContainer = document.getElementById('schedule-events-container');
    if (!eventsContainer) return;
    eventsContainer.innerHTML = '<div style="grid-column: 2 / span 24; grid-row: 2; padding: 5px;" class="text-center"><i class="fa-solid fa-spinner fa-spin mb-2" style="font-size: 1.2rem;"></i><p class="mb-0 text-muted" style="font-size: 0.8rem;">Loading schedules...</p></div>';

    fetch(`${config.getSchedulesUrl}?date=${date}`, {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        updateScheduleDisplay(data.schedules, date);
        updateCalendarDots(data.month_schedules);
    })
    .catch(error => {
        console.error('Error loading schedules:', error);
        eventsContainer.innerHTML = '<div style="grid-column: 2 / span 24; grid-row: 2; padding: 40px;" class="text-center"><i class="fa-solid fa-exclamation-triangle mb-2 text-danger" style="font-size: 1.2rem;"></i><p class="mb-0 text-danger" style="font-size: 0.8rem;">Error loading schedules</p></div>';
    });
}

function updateScheduleDisplay(schedules, date) {
    const eventsContainer = document.getElementById('schedule-events-container');
    if (!eventsContainer) return;
    const dateFormatted = formatDateDisplay(date);
    
    // 1. Update the Stat Card Number ONLY if viewing today's date
    const statCount = document.getElementById('opd-stat-count');
    if (statCount && date === TODAY_DATE) {
        statCount.textContent = schedules.length;
    }

    // 2. Update the Calendar Footer
    const footerCount = document.getElementById('footer-count');
    const footerDate = document.getElementById('footer-date');
    if (footerCount) footerCount.textContent = schedules.length;
    if (footerDate) {
        const shortDay = dateFormatted.day.substring(0, 3);
        const shortDate = dateFormatted.short.split(',')[0];
        footerDate.textContent = `Appointments on ${shortDay}, ${shortDate}`;
    }

    // 3. Update the Schedule Title
    const schedTitle = document.getElementById('schedule-title');
    const selDateDisp = document.getElementById('selected-date-display');
    if (schedTitle) schedTitle.textContent = `Schedule for ${dateFormatted.day}`;
    if (selDateDisp) selDateDisp.textContent = dateFormatted.short;
    
    // 4. Update the Schedule Grid (The actual boxes)
    if (schedules && schedules.length > 0) {
        let html = '';
        schedules.forEach(item => {
            const urgencyClass = item.urgency || 'medium';
            const hour = parseInt(item.start_time.split(':')[0]);
            const gridColumn = hour + 2; // Hour 0 (12AM) + 2 = Column 2
            const duration = item.duration_hours || 1;
            
            html += `
                <div class="event-block evt-${urgencyClass}" 
                    data-bs-toggle="modal" 
                    data-bs-target="#editScheduleModal"
                    data-id="${item.id}"
                    data-title="${item.title}"
                    data-patient="${item.patient_id || ''}"
                    data-date="${item.date}"
                    data-time="${item.start_time}"
                    data-urgency="${urgencyClass}"
                    data-duration="${duration}"
                    style="grid-column: ${gridColumn} / span ${duration}; grid-row: 2; cursor: pointer;">
                    <span class="fw-bold d-block text-truncate">${item.title}</span>
                    <small class="fw-bold">${formatTime(item.start_time)}</small>
                </div>
            `;
        });
        eventsContainer.innerHTML = html;
    } else {
        eventsContainer.innerHTML = `
            <div style="grid-column: 2 / span 24; grid-row: 2; padding: 5px;" class="text-center d-flex flex-column align-items-center justify-content-center">
                <i class="fa-solid fa-calendar-day mb-2" style="font-size: 1.2rem; opacity:0.5;"></i>
                <p class="mb-0 text-muted" style="font-size: 0.8rem; font-weight: 500;">
                    No schedules for ${dateFormatted.day}
                </p>
            </div>
        `;
    }
}

// Function to update Today's OPD stat
function refreshTodayOPDCount() {
    if (!config.getSchedulesUrl) return;
    fetch(`${config.getSchedulesUrl}?date=${TODAY_DATE}`, {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
        }
    })
    .then(response => response.json())
    .then(data => {
        const statCount = document.getElementById('opd-stat-count');
        if (statCount && data.schedules) {
            statCount.textContent = data.schedules.length;
        }
    })
    .catch(error => {
        console.error('Error refreshing today OPD count:', error);
    });
}

// Function to update calendar dots
function updateCalendarDots(monthSchedules) {
    document.querySelectorAll('.cal-dots').forEach(dots => {
        dots.innerHTML = '';
    });
    
    if (monthSchedules && monthSchedules.length > 0) {
        monthSchedules.forEach(schedule => {
            const date = new Date(schedule.date);
            const day = date.getDate();
            const calDays = document.querySelectorAll('.cal-day');
            
            calDays.forEach(calDay => {
                const dayText = parseInt(calDay.textContent.trim());
                if (dayText === day) {
                    const dotsContainer = calDay.querySelector('.cal-dots');
                    if (dotsContainer) {
                        const dot = document.createElement('span');
                        dot.className = `dot ${schedule.urgency}`;
                        dotsContainer.appendChild(dot);
                    }
                }
            });
        });
    }
}

// Function to handle calendar date selection
function selectCalendarDate(date, month, year, event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    
    currentSelectedDate = date;
    sessionStorage.setItem('selectedDate', date);
    
    if (currentCalendarMonth !== month || currentCalendarYear !== year) {
        changeMonth(month, year);
    } else {
        document.querySelectorAll('.cal-day').forEach(day => {
            day.classList.remove('active');
        });
        if (event && event.currentTarget) {
            event.currentTarget.classList.add('active');
        }
    }
    
    loadSchedules(date);
    refreshTodayOPDCount();
}

function changeDay(offset) {
    const currentDate = new Date(currentSelectedDate);
    if (isNaN(currentDate.getTime())) {
        goToToday();
        return;
    }

    currentDate.setDate(currentDate.getDate() + offset);
    
    const year = currentDate.getFullYear();
    const month = currentDate.getMonth() + 1;
    const day = currentDate.getDate();
    const dateStr = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
    
    currentSelectedDate = dateStr;
    sessionStorage.setItem('selectedDate', dateStr);
    
    if (currentCalendarMonth !== month || currentCalendarYear !== year) {
        changeMonth(month, year);
    } else {
        document.querySelectorAll('.cal-day').forEach(dayElement => {
            dayElement.classList.remove('active');
            if (parseInt(dayElement.textContent.trim()) === currentDate.getDate()) {
                dayElement.classList.add('active');
            }
        });
    }
    
    loadSchedules(dateStr);
    refreshTodayOPDCount();
}

// Function to handle month navigation
function changeMonth(month, year) {
    if (!config.getCalendarUrl) return;
    fetch(`${config.getCalendarUrl}?month=${month}&year=${year}&date=${currentSelectedDate}`)
        .then(response => response.json())
        .then(data => {
            updateCalendar(data);
            
            currentCalendarMonth = month;
            currentCalendarYear = year;
            sessionStorage.setItem('selectedMonth', month);
            sessionStorage.setItem('selectedYear', year);
        })
        .catch(error => {
            console.error('Error loading calendar:', error);
        });
}

// Function to update calendar display
function updateCalendar(data) {
    const headerSpan = document.querySelector('.mini-calendar-header span');
    if (headerSpan) headerSpan.textContent = `${data.month_name} ${data.year}`;
    
    const prevButton = document.querySelector('.mini-calendar-header .d-flex button:first-child');
    const nextButton = document.querySelector('.mini-calendar-header .d-flex button:last-child');
    
    if (prevButton) prevButton.setAttribute('onclick', `changeMonth(${data.prev_month}, ${data.prev_year})`);
    if (nextButton) nextButton.setAttribute('onclick', `changeMonth(${data.next_month}, ${data.next_year})`);
    
    const calendarGrid = document.querySelector('.calendar-grid');
    if (!calendarGrid) return;
    
    let html = `
        <div class="cal-day-head">Mo</div>
        <div class="cal-day-head">Tu</div>
        <div class="cal-day-head">We</div>
        <div class="cal-day-head">Th</div>
        <div class="cal-day-head">Fr</div>
        <div class="cal-day-head">Sa</div>
        <div class="cal-day-head">Su</div>
    `;
    
    data.weeks.forEach(week => {
        week.forEach(day => {
            if (day === 0) {
                html += '<div class="cal-day opacity-25"></div>';
            } else {
                const isActive = data.selected_day === day && data.selected_month === data.month && data.selected_year === data.year;
                const isToday = data.today_day === day && data.today_month === data.month && data.today_year === data.year;
                
                const daySchedules = data.schedules.filter(s => {
                    const schedDate = new Date(s.date);
                    return schedDate.getDate() === day;
                });
                
                html += `
                    <div class="cal-day ${isActive ? 'active' : ''} ${isToday ? 'is-today' : ''}"
                        onclick="selectCalendarDate('${data.year}-${String(data.month).padStart(2, '0')}-${String(day).padStart(2, '0')}', ${data.month}, ${data.year}, event)"
                        style="cursor: pointer;">
                        ${day}
                        <div class="cal-dots">
                            ${daySchedules.map(s => `<span class="dot ${s.urgency}"></span>`).join('')}
                        </div>
                    </div>
                `;
            }
        });
    });
    
    calendarGrid.innerHTML = html;
}

// Function to handle creating a new schedule via AJAX
function handleCreateSchedule(event) {
    event.preventDefault();
    if (!config.createScheduleUrl) return;
    
    const form = document.getElementById('createScheduleForm');
    const formData = new FormData(form);
    const submitBtn = document.getElementById('createScheduleBtn');
    
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin me-1"></i> Saving...';
    
    fetch(config.createScheduleUrl, {
        method: 'POST',
        body: formData,
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const modal = bootstrap.Modal.getInstance(document.getElementById('scheduleModal'));
            if (modal) modal.hide();
            
            form.reset();
            loadSchedules(currentSelectedDate);
            
            if (currentSelectedDate !== TODAY_DATE) {
                refreshTodayOPDCount();
            }
            
            showToast('Schedule created successfully!', 'success');
        } else {
            showToast(data.error || 'Error creating schedule', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showToast('Error creating schedule', 'error');
    })
    .finally(() => {
        submitBtn.disabled = false;
        submitBtn.innerHTML = 'Save to Schedule';
    });
}

// Function to handle editing a schedule via AJAX
function handleEditSchedule(event) {
    event.preventDefault();
    if (!config.editScheduleUrl) return;
    
    const form = document.getElementById('editScheduleForm');
    const formData = new FormData(form);
    const submitBtn = document.getElementById('updateScheduleBtn');
    
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin me-1"></i> Updating...';
    
    fetch(config.editScheduleUrl, {
        method: 'POST',
        body: formData,
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const modal = bootstrap.Modal.getInstance(document.getElementById('editScheduleModal'));
            if (modal) modal.hide();
            
            loadSchedules(currentSelectedDate);
            
            if (currentSelectedDate !== TODAY_DATE) {
                refreshTodayOPDCount();
            }
            
            showToast('Schedule updated successfully!', 'success');
        } else {
            showToast(data.error || 'Error updating schedule', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showToast('Error updating schedule', 'error');
    })
    .finally(() => {
        submitBtn.disabled = false;
        submitBtn.innerHTML = 'Update Schedule';
    });
}

// Function to handle deleting a schedule via AJAX
function handleDeleteSchedule(event) {
    event.preventDefault();
    if (!config.deleteScheduleUrlTemplate) return;
    
    if (!confirm('Permanently delete this schedule?')) {
        return;
    }
    
    const scheduleId = document.getElementById('edit_schedule_id').value;
    const deleteBtn = document.getElementById('delete_schedule_btn');
    
    deleteBtn.disabled = true;
    deleteBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin me-1"></i> Deleting...';
    
    const url = config.deleteScheduleUrlTemplate.replace('0', scheduleId);
    fetch(url, {
        method: 'POST',
        headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const modal = bootstrap.Modal.getInstance(document.getElementById('editScheduleModal'));
            if (modal) modal.hide();
            
            loadSchedules(currentSelectedDate);
            
            if (currentSelectedDate !== TODAY_DATE) {
                refreshTodayOPDCount();
            }
                        
            showToast('Schedule deleted successfully!', 'success');
        } else {
            showToast(data.error || 'Error deleting schedule', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showToast('Error deleting schedule', 'error');
    })
    .finally(() => {
        deleteBtn.disabled = false;
        deleteBtn.innerHTML = '<i class="fa-solid fa-trash me-1"></i> Delete';
    });
}

// Function to show toast notifications
function showToast(message, type = 'success') {
    const toastHtml = `
        <div class="position-fixed top-0 end-0 p-3" style="z-index: 11000">
            <div class="toast align-items-center text-white bg-${type === 'success' ? 'success' : 'danger'} border-0" role="alert" aria-live="assertive" aria-atomic="true">
                <div class="d-flex">
                    <div class="toast-body">
                        <i class="fa-solid fa-${type === 'success' ? 'check-circle' : 'exclamation-circle'} me-2"></i>
                        ${message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
                </div>
            </div>
        </div>
    `;
    
    const tempDiv = document.createElement('div');
    tempDiv.innerHTML = toastHtml;
    document.body.appendChild(tempDiv.firstElementChild);
    
    const toastElement = document.querySelector('.toast:last-of-type');
    if (toastElement) {
        const toast = new bootstrap.Toast(toastElement, { delay: 3000 });
        toast.show();
        
        toastElement.addEventListener('hidden.bs.toast', function() {
            this.parentElement.remove();
        });
    }
}

function goToToday() {
    const today = new Date();
    const year = today.getFullYear();
    const month = today.getMonth() + 1;
    const day = today.getDate();
    const todayStr = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
    
    currentSelectedDate = todayStr;
    sessionStorage.setItem('selectedDate', todayStr);
    
    changeMonth(month, year);
    loadSchedules(todayStr);
    refreshTodayOPDCount();
}
