// Custom JS for Enhanced Sidebar Toggle & Dark Mode
document.addEventListener('DOMContentLoaded', function() {
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebarToggleMobile = document.getElementById('sidebarToggleMobile'); // Mobile right-side kebab
    const sidebar = document.getElementById('sidebar');
    const brandText = document.querySelector('.brand-text');

    // Brand Text Navigation
    if (brandText) {
        brandText.style.cursor = 'pointer';
        brandText.addEventListener('click', function(e) {
            e.preventDefault();
            // Navigate to the appropriate dashboard based on user role
            // The first active nav link is always the Dashboard for that role
            const activeLink = document.querySelector('.nav-link-mnc.active');
            if (activeLink && activeLink.href) {
                window.location.href = activeLink.href;
            }
        });
    }

    // Helper: toggle sidebar on mobile or collapse on desktop
    const sidebarBackdrop = document.getElementById('sidebarBackdrop');

    function closeMobileSidebar() {
        if (!sidebar) return;
        sidebar.classList.remove('show');
        if (sidebarBackdrop) sidebarBackdrop.classList.remove('show');
        document.body.style.overflow = 'auto';
    }

    function handleSidebarToggle(e) {
        e.preventDefault();
        if (window.innerWidth <= 819) {
            // Mobile: Toggle .show class for drawer
            sidebar.classList.toggle('show');
            const isOpen = sidebar.classList.contains('show');
            if (sidebarBackdrop) sidebarBackdrop.classList.toggle('show', isOpen);
            document.body.style.overflow = isOpen ? 'hidden' : 'auto';
        } else {
            // Desktop: Toggle sidebar-collapsed on body
            document.body.classList.toggle('sidebar-collapsed');
        }
    }

    if (sidebar) {
        // Wire up desktop/tablet left hamburger
        if (sidebarToggle) {
            sidebarToggle.addEventListener('click', handleSidebarToggle);
        }

        // Wire up mobile right-side kebab hamburger
        if (sidebarToggleMobile) {
            sidebarToggleMobile.addEventListener('click', handleSidebarToggle);
        }

        if (sidebarBackdrop) {
            sidebarBackdrop.addEventListener('click', closeMobileSidebar);
        }

        // Close sidebar when clicking on a nav link (mobile only)
        const sidebarLinks = sidebar.querySelectorAll('a');
        sidebarLinks.forEach(link => {
            link.addEventListener('click', function() {
                if (window.innerWidth <= 819) {
                    closeMobileSidebar();
                }
            });
        });

        // Close sidebar when clicking outside (mobile only)
        document.addEventListener('click', function(event) {
            const isClickInsideSidebar = sidebar.contains(event.target);
            const isClickOnDesktopToggle = sidebarToggle && sidebarToggle.contains(event.target);
            const isClickOnMobileToggle = sidebarToggleMobile && sidebarToggleMobile.contains(event.target);

            if (!isClickInsideSidebar && !isClickOnDesktopToggle && !isClickOnMobileToggle && window.innerWidth <= 819) {
                closeMobileSidebar();
            }
        });

        // Handle window resize
        let resizeTimer;
        window.addEventListener('resize', function() {
            clearTimeout(resizeTimer);
            resizeTimer = setTimeout(function() {
                // Close mobile sidebar when resizing to desktop
                if (window.innerWidth > 819) {
                    closeMobileSidebar();
                }
            }, 250);
        });
    }
});

// Ensure theme is controlled by server-side Admin/Settings (default: light)
document.addEventListener('DOMContentLoaded', function() {
    try {
        localStorage.removeItem('theme');
    } catch (e) {}
});

// Back to Top Button & Ctrl+K Search Shortcut
document.addEventListener('DOMContentLoaded', function() {
    const backToTopBtn = document.getElementById('backToTopBtn');
    if (backToTopBtn) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 320) {
                backToTopBtn.classList.add('visible');
            } else {
                backToTopBtn.classList.remove('visible');
            }
        }, { passive: true });

        backToTopBtn.addEventListener('click', function() {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    document.addEventListener('keydown', function(e) {
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
            const targetInput = document.getElementById('headerPatientSearchInput') ||
                                document.getElementById('doctorDashboardPatientSearchInput') ||
                                document.getElementById('residentDashboardPatientSearchInput') ||
                                document.getElementById('patientSearchInput') ||
                                document.getElementById('smartSearch') ||
                                document.getElementById('globalPatientSearchInput');
            if (targetInput && targetInput.offsetParent !== null) {
                e.preventDefault();
                targetInput.focus();
                targetInput.select();
            }
        }
    });
});

// Global logic for Toast Notifications
document.addEventListener('DOMContentLoaded', function () {
    var toastElList = [].slice.call(document.querySelectorAll('.toast'));
    toastElList.map(function (toastEl) {
        return new bootstrap.Toast(toastEl).show();
    });
});

// Define global user role variable from script tag attribute
(function() {
    const scriptTag = document.getElementById('base-layout-script');
    window.USER_ROLE = scriptTag ? (scriptTag.getAttribute('data-user-role') || '') : '';
})();

// Global Patient Autocomplete Search
document.addEventListener('DOMContentLoaded', function() {
    const searchInputs = document.querySelectorAll('#globalPatientSearchInput, .global-autocomplete-search');
    if (searchInputs.length === 0) return;

    // Create dropdown element and append to body to bypass overflow:hidden on parents
    const dropdown = document.createElement('div');
    dropdown.className = 'autocomplete-search-dropdown';
    document.body.appendChild(dropdown);

    let debounceTimer = null;
    let activeIndex = -1;
    let items = [];
    let currentInput = null;
    let currentContainer = null;

    // Calculate and set position relative to current active container
    function positionDropdown() {
        if (!currentContainer) return;
        const rect = currentContainer.getBoundingClientRect();
        dropdown.style.top = `${rect.bottom + window.scrollY + 8}px`;
        dropdown.style.left = `${rect.left + window.scrollX}px`;
        dropdown.style.width = `${rect.width}px`;
    }

    searchInputs.forEach(searchInput => {
        const container = searchInput.closest('.smart-search-container') || 
                          searchInput.closest('.doctor-header-search') || 
                          searchInput.closest('.all-patients-header-search');
        if (!container) return;

        // Handle focus
        searchInput.addEventListener('focus', function() {
            currentInput = this;
            currentContainer = container;
            if (this.value.trim().length >= 2 && items.length > 0) {
                positionDropdown();
                dropdown.style.display = 'block';
            }
        });

        // Debounced query logic
        searchInput.addEventListener('input', function() {
            currentInput = this;
            currentContainer = container;
            clearTimeout(debounceTimer);
            const query = this.value.trim();
            activeIndex = -1;

            if (query.length < 2) {
                dropdown.style.display = 'none';
                return;
            }

            // Show spinner and position
            positionDropdown();
            dropdown.innerHTML = '<div class="autocomplete-spinner"><i class="fa-solid fa-spinner fa-spin"></i> Searching...</div>';
            dropdown.style.display = 'block';

            debounceTimer = setTimeout(() => {
                fetch(`/dashboard/api/patients/search/?q=${encodeURIComponent(query)}`)
                    .then(response => response.json())
                    .then(data => {
                        items = data;
                        renderDropdown(data);
                        positionDropdown(); // Adjust in case results changed height
                    })
                    .catch(err => {
                        console.error('Error fetching search results:', err);
                        dropdown.style.display = 'none';
                    });
            }, 250);
        });

        // Keyboard Navigation (Up, Down, Enter, Escape)
        searchInput.addEventListener('keydown', function(e) {
            const elements = dropdown.querySelectorAll('.autocomplete-item');
            if (dropdown.style.display !== 'block' || elements.length === 0) return;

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
                dropdown.style.display = 'none';
                searchInput.blur();
            }
        });
    });

    function renderDropdown(results) {
        if (!results || results.length === 0) {
            dropdown.innerHTML = '<div class="autocomplete-no-results">No patients found</div>';
            return;
        }

        let html = '';
        results.forEach((item, index) => {
            const redirectUrl = window.USER_ROLE === "receptionist" 
                ? `/core-from/patient-detail/${item.id}/?from=receptionist`
                : `/dashboard/patient-dashboard/${item.id}/`;

            html += `
                <a href="${redirectUrl}" class="autocomplete-item" data-index="${index}">
                    <div class="pat-info">
                        <span class="pat-name">${item.name}</span>
                        <span class="pat-uhid">${item.uhid}</span>
                    </div>
                    <span class="pat-meta">${item.meta}</span>
                </a>
            `;
        });
        dropdown.innerHTML = html;

        // Add mouse events
        dropdown.querySelectorAll('.autocomplete-item').forEach(item => {
            item.addEventListener('mouseenter', function() {
                activeIndex = parseInt(this.dataset.index);
                updateActiveItem();
            });
        });
    }

    function updateActiveItem() {
        const elements = dropdown.querySelectorAll('.autocomplete-item');
        elements.forEach((el, index) => {
            if (index === activeIndex) {
                el.classList.add('active');
                el.scrollIntoView({ block: 'nearest' });
            } else {
                el.classList.remove('active');
            }
        });
    }

    // Close dropdown when clicking outside
    document.addEventListener('click', function(e) {
        if (currentContainer && !currentContainer.contains(e.target) && !dropdown.contains(e.target)) {
            dropdown.style.display = 'none';
        }
    });

    // Reposition on window actions
    window.addEventListener('resize', function() {
        if (dropdown.style.display === 'block') {
            positionDropdown();
        }
    });
    window.addEventListener('scroll', function() {
        if (dropdown.style.display === 'block') {
            positionDropdown();
        }
    }, true);
});
