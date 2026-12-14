/**
 * Session Activity Tracker
 * Tracks user activity and warns before Django backend session timeout.
 */

document.addEventListener('DOMContentLoaded', function() {
    // Configuration matching the backend settings (22 minutes total)
    const MAX_INACTIVITY_MINUTES = 20; // Show modal after 20 mins
    const WARNING_DURATION_MINUTES = 2; // Warning lasts for 2 mins
    const PING_INTERVAL_MINUTES = 5; // Ping backend every 5 mins if active
    
    // Time conversions
    const MAX_INACTIVITY_MS = MAX_INACTIVITY_MINUTES * 60 * 1000;
    const WARNING_DURATION_MS = WARNING_DURATION_MINUTES * 60 * 1000;
    const PING_INTERVAL_MS = PING_INTERVAL_MINUTES * 60 * 1000;
    
    let lastActivityTime = Date.now();
    let lastPingTime = Date.now();
    
    let inactivityTimer = null;
    let countdownInterval = null;
    let pingInterval = null;
    let timeRemaining = WARNING_DURATION_MS;
    
    // Modal elements
    const sessionModalElement = document.getElementById('sessionTimeoutModal');
    if (!sessionModalElement) return; // Exit if modal not on page (e.g. login screen)
    
    const sessionModal = new bootstrap.Modal(sessionModalElement);
    const countdownDisplay = document.getElementById('sessionCountdown');
    const btnStayLoggedIn = document.getElementById('btnStayLoggedIn');
    
    // Register activity events
    const activityEvents = ['mousedown', 'mousemove', 'keypress', 'scroll', 'touchstart'];
    
    function resetActivity() {
        lastActivityTime = Date.now();
        
        // If the modal was showing (but they somehow triggered activity, which shouldn't happen due to backdrop), reset
        if (sessionModalElement.classList.contains('show')) {
            // We only reset if they explicitly clicked the button, handled separately.
        }
    }
    
    activityEvents.forEach(event => {
        document.addEventListener(event, resetActivity, { passive: true });
    });
    
    // Button to manually extend session when modal is open
    btnStayLoggedIn.addEventListener('click', function() {
        pingBackend();
        sessionModal.hide();
        resetActivity();
        startTimers();
    });
    
    function formatTime(ms) {
        const totalSeconds = Math.floor(ms / 1000);
        const minutes = Math.floor(totalSeconds / 60);
        const seconds = totalSeconds % 60;
        return `${minutes}:${seconds < 10 ? '0' : ''}${seconds}`;
    }
    
    function pingBackend() {
        // Send a lightweight HEAD request to current page to refresh session cookie
        fetch(window.location.href, { method: 'HEAD', cache: 'no-store' })
            .then(() => {
                lastPingTime = Date.now();
                console.log("Session extended successfully.");
            })
            .catch(err => console.error("Failed to extend session:", err));
    }
    
    function showWarningModal() {
        timeRemaining = WARNING_DURATION_MS;
        updateCountdownDisplay();
        sessionModal.show();
        
        // Start countdown
        clearInterval(countdownInterval);
        countdownInterval = setInterval(() => {
            timeRemaining -= 1000;
            updateCountdownDisplay();
            
            if (timeRemaining <= 0) {
                clearInterval(countdownInterval);
                window.location.href = '/accounts/logout/';
            }
        }, 1000);
    }
    
    function updateCountdownDisplay() {
        if (countdownDisplay) {
            countdownDisplay.textContent = formatTime(timeRemaining);
        }
    }
    
    function startTimers() {
        clearInterval(inactivityTimer);
        clearInterval(pingInterval);
        clearInterval(countdownInterval);
        
        // Check for inactivity every 10 seconds
        inactivityTimer = setInterval(() => {
            const now = Date.now();
            const timeSinceLastActivity = now - lastActivityTime;
            
            // If user has been inactive for 18 minutes, show modal
            if (timeSinceLastActivity >= MAX_INACTIVITY_MS && !sessionModalElement.classList.contains('show')) {
                showWarningModal();
            }
        }, 10000);
        
        // Ping backend periodically to keep session alive if user is active
        pingInterval = setInterval(() => {
            const now = Date.now();
            const timeSinceLastActivity = now - lastActivityTime;
            
            // Only ping if the user was active recently (within the ping interval)
            // If they are inactive, we don't ping so the backend timer can naturally expire
            if (timeSinceLastActivity < PING_INTERVAL_MS) {
                pingBackend();
            }
        }, PING_INTERVAL_MS);
    }
    
    function updateGlobalSessionTimer() {
        const sessionTimeEl = document.getElementById('session-time');
        if (!sessionTimeEl) return;
        
        const now = Date.now();
        const timeSinceLastActivity = now - lastActivityTime;
        let remainingMs = MAX_INACTIVITY_MS - timeSinceLastActivity;
        
        if (remainingMs < 0) remainingMs = 0;
        
        const totalSeconds = Math.floor(remainingMs / 1000);
        const m = Math.floor(totalSeconds / 60);
        const s = totalSeconds % 60;
        
        const mStr = m < 10 ? '0' + m : m;
        const sStr = s < 10 ? '0' + s : s;
        
        sessionTimeEl.textContent = `Session Time: ${mStr}:${sStr}`;
    }
    
    setInterval(updateGlobalSessionTimer, 1000);
    updateGlobalSessionTimer();

    // Initialize
    startTimers();
});
