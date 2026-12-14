(function() {
    let pendingUserId = null;
    let approveUserModal = null;

    const scriptTag = document.getElementById('header-fragment-script');
    if (!scriptTag) return;

    const config = {
        isAdmin: scriptTag.getAttribute('data-is-admin') === 'true',
        getNotificationsUrl: scriptTag.getAttribute('data-get-notifications-url'),
        getPatientNotificationsUrl: scriptTag.getAttribute('data-get-patient-notifications-url'),
        receptionistPatientDetailUrl: scriptTag.getAttribute('data-receptionist-patient-detail-url'),
        defaultPatientDetailUrl: scriptTag.getAttribute('data-default-patient-detail-url'),
        approveUserUrl: scriptTag.getAttribute('data-approve-user-url'),
        userRoleCode: scriptTag.getAttribute('data-user-role-code')
    };

    // Initialize modal on page load
    document.addEventListener('DOMContentLoaded', function() {
        const modalEl = document.getElementById('approveUserModal');
        if (modalEl) {
            approveUserModal = new bootstrap.Modal(modalEl);
        }
        loadNotifications();
    });

    // Fetch notifications when desktop admin/user opens dropdown
    const notificationBell = document.getElementById('notificationBell');
    if (notificationBell) {
        notificationBell.addEventListener('click', function() {
            loadNotifications();
        });
    }

    // Fetch notifications when mobile admin/user opens dropdown
    const notificationBellMobile = document.getElementById('notificationBellMobile');
    if (notificationBellMobile) {
        notificationBellMobile.addEventListener('click', function() {
            loadNotifications();
        });
    }
    
    // Load notifications from API
    function loadNotifications() {
        if (config.isAdmin) {
            fetch(config.getNotificationsUrl)
                .then(response => response.json())
                .then(data => populateNotifications(data))
                .catch(error => console.error('Error loading notifications:', error));
        } else {
            fetch(config.getPatientNotificationsUrl)
                .then(response => response.json())
                .then(data => populatePatientNotifications(data))
                .catch(error => console.error('Error loading notifications:', error));
        }
    }

    // Mark admin notification read
    window.markAdminNotifRead = function(notifId) {
        fetch(`/accounts/api/notifications/${notifId}/mark-read/`)
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    loadNotifications();
                }
            })
            .catch(error => console.error('Error marking admin notification as read:', error));
    }

    // Mark patient notification read and redirect
    window.markPatientNotifRead = function(notifId, redirectUrl) {
        fetch(`/accounts/api/patient-notifications/${notifId}/mark-read/`)
            .then(response => response.json())
            .then(data => {
                window.location.href = redirectUrl;
            })
            .catch(error => {
                console.error('Error marking patient notification as read:', error);
                window.location.href = redirectUrl;
            });
    }

    // Helper function to populate admin notifications
    function populateNotifications(data) {
        const badge = document.getElementById('notificationBadge');
        const badgeMobile = document.getElementById('notificationBadgeMobile');
        const list = document.getElementById('notificationsList');
        const listMobile = document.getElementById('notificationsListMobile');
        const count = data.pending_count;
        
        // Update desktop badge
        if (badge) {
            if (count > 0) {
                badge.textContent = count;
                badge.style.display = 'block';
            } else {
                badge.style.display = 'none';
            }
        }

        // Update mobile badge
        if (badgeMobile) {
            if (count > 0) {
                badgeMobile.textContent = count;
                badgeMobile.style.display = 'block';
            } else {
                badgeMobile.style.display = 'none';
            }
        }
        
        const emptyStateHtml = '<li class="px-3 py-4 text-center text-muted small"><i class="fa-solid fa-bell-slash d-block mb-2 fa-lg"></i>No new notifications</li>';
        
        if (data.notifications.length === 0) {
            if (list) list.innerHTML = emptyStateHtml;
            if (listMobile) listMobile.innerHTML = emptyStateHtml;
        } else {
            const notificationsHtml = data.notifications.map(notif => `
                <li>
                    <a href="#" class="dropdown-item d-flex align-items-start py-2" onclick="markAdminNotifRead(${notif.id}); approveUser(${notif.user_id}, '${notif.user_name}', '${notif.user_email}', '${notif.user_role}'); return false;">
                        <div class="bg-warning-subtle text-warning rounded-circle p-2 me-3 flex-shrink-0" style="min-width: 40px; height: 40px; display: flex; align-items: center; justify-content: center;">
                            <i class="fas fa-user-plus fa-sm"></i>
                        </div>
                        <div class="flex-grow-1">
                            <div class="small fw-bold">New ${notif.user_role} Registration</div>
                            <div class="text-muted small" style="font-size: 0.75rem;">${notif.user_name}</div>
                            <div class="text-muted small" style="font-size: 0.7rem;">${notif.user_email}</div>
                            <div class="text-muted small" style="font-size: 0.65rem;">Awaiting approval</div>
                        </div>
                    </a>
                </li>
            `).join('');
            
            if (list) list.innerHTML = notificationsHtml;
            if (listMobile) listMobile.innerHTML = notificationsHtml;
        }
    }

    // Helper function to populate patient notifications
    function populatePatientNotifications(data) {
        const badge = document.getElementById('notificationBadge');
        const badgeMobile = document.getElementById('notificationBadgeMobile');
        const list = document.getElementById('notificationsList');
        const listMobile = document.getElementById('notificationsListMobile');
        const count = data.pending_count;
        
        // Update desktop badge
        if (badge) {
            if (count > 0) {
                badge.textContent = count;
                badge.style.display = 'block';
            } else {
                badge.style.display = 'none';
            }
        }

        // Update mobile badge
        if (badgeMobile) {
            if (count > 0) {
                badgeMobile.textContent = count;
                badgeMobile.style.display = 'block';
            } else {
                badgeMobile.style.display = 'none';
            }
        }
        
        const emptyStateHtml = '<li class="px-3 py-4 text-center text-muted small"><i class="fa-solid fa-bell-slash d-block mb-2 fa-lg"></i>No new notifications</li>';
        
        if (data.notifications.length === 0) {
            if (list) list.innerHTML = emptyStateHtml;
            if (listMobile) listMobile.innerHTML = emptyStateHtml;
        } else {
            const notificationsHtml = data.notifications.map(notif => {
                const patDetailUrl = config.userRoleCode === 'receptionist'
                    ? config.receptionistPatientDetailUrl.replace('{patient_id}', notif.patient_id)
                    : config.defaultPatientDetailUrl.replace('{patient_id}', notif.patient_id);
                
                return `
                    <li>
                        <a href="${patDetailUrl}" class="dropdown-item d-flex align-items-start py-2" onclick="markPatientNotifRead(${notif.id}, '${patDetailUrl}'); return false;">
                            <div class="bg-info-subtle text-info rounded-circle p-2 me-3 flex-shrink-0" style="min-width: 40px; height: 40px; display: flex; align-items: center; justify-content: center;">
                                <i class="fas fa-user-clock fa-sm"></i>
                            </div>
                            <div class="flex-grow-1">
                                <div class="small fw-bold text-dark">${notif.added_by_name}(${notif.added_by_role}) added a new patient:</div>
                                <div class="text-muted small" style="font-size: 0.75rem;">${notif.patient_name}</div>
                                <div class="text-muted small" style="font-size: 0.65rem;">Reg No: ${notif.patient_hbcr_no}</div>
                            </div>
                        </a>
                    </li>
                `;
            }).join('');
            
            if (list) list.innerHTML = notificationsHtml;
            if (listMobile) listMobile.innerHTML = notificationsHtml;
        }
    }
    
    // Approve user function
    window.approveUser = function(userId, userName, userEmail, userRole) {
        pendingUserId = userId;
        
        // Show user details in modal
        const userDetailsEl = document.getElementById('userDetails');
        if (userDetailsEl) {
            userDetailsEl.innerHTML = `
                <div class="mb-2">
                    <small class="text-muted d-block">USER DETAILS</small>
                    <div class="fw-bold text-dark">${userName}</div>
                </div>
                <div class="mb-2">
                    <small class="text-muted d-block">EMAIL</small>
                    <div class="text-dark">${userEmail}</div>
                </div>
                <div>
                    <small class="text-muted d-block">ROLE</small>
                    <div><span class="badge bg-info">${userRole}</span></div>
                </div>
            `;
        }
        
        // Show modal
        if (approveUserModal) {
            approveUserModal.show();
        }
    }
    
    // Confirm approval and redirect
    window.confirmApprove = function() {
        if (pendingUserId && config.approveUserUrl) {
            window.location.href = config.approveUserUrl.replace('0', pendingUserId);
        }
    }
    
    // Refresh notifications every 30 seconds
    setInterval(loadNotifications, 30000);
})();
