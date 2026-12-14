document.addEventListener("DOMContentLoaded", function() {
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

