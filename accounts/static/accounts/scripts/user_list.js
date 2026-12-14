document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.getElementById('userSearch');
    if (searchInput) {
        searchInput.addEventListener('keyup', function() {
            const value = this.value.toLowerCase();
            const rows = document.querySelectorAll('tbody tr');
            rows.forEach(row => {
                // If it is the empty state row, do not toggle it based on search text
                if (row.querySelector('.text-center.py-5')) return;
                
                row.style.display = row.innerText.toLowerCase().includes(value) ? '' : 'none';
            });
        });
    }
});
