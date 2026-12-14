document.addEventListener("DOMContentLoaded", function() {
        const tree = document.getElementById("access-tree");
        if (!tree) return;

        // Toggle icon handling
        document.querySelectorAll('.collapse').forEach(collapseEl => {
            collapseEl.addEventListener('show.bs.collapse', function () {
                const btn = document.querySelector(`[data-bs-target="#${this.id}"] i`);
                if (btn) {
                    btn.classList.remove('fa-chevron-right');
                    btn.classList.add('fa-chevron-down');
                }
            });
            collapseEl.addEventListener('hide.bs.collapse', function () {
                const btn = document.querySelector(`[data-bs-target="#${this.id}"] i`);
                if (btn) {
                    btn.classList.remove('fa-chevron-down');
                    btn.classList.add('fa-chevron-right');
                }
            });
        });
        // Common search for the access table
        const searchInput = document.getElementById("commonSearchInput");
        if (searchInput) {
            searchInput.addEventListener("keyup", function() {
                const value = this.value.toLowerCase();
                const rows = document.querySelectorAll("table tbody tr");
                
                rows.forEach(row => {
                    if (row.querySelector('td[colspan]')) return;
                    const text = row.textContent.toLowerCase();
                    row.style.display = text.includes(value) ? "" : "none";
                });
            });
        }
    });


    // Module select all
    document.querySelectorAll('.module-check').forEach(cb => {
        cb.addEventListener('change', function(e) {
            e.stopPropagation();
            const li = this.closest('li');
            const checkboxes = li.querySelectorAll('.screen-check, .submodule-check');
            checkboxes.forEach(childCb => {
                childCb.checked = this.checked;
            });
        });
    });

    // Submodule select all
    document.querySelectorAll('.submodule-check').forEach(cb => {
        cb.addEventListener('change', function(e) {
            e.stopPropagation();
            const li = this.closest('li');
            const checkboxes = li.querySelectorAll('.screen-check');
            checkboxes.forEach(childCb => {
                childCb.checked = this.checked;
            });
            
            // Optionally, update the parent module checkbox state if needed
            // For simplicity, we just trigger the children here.
        });
    });
});
