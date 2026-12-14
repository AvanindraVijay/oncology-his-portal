document.addEventListener('DOMContentLoaded', function() {
    const smartSearch = document.getElementById('smartSearch');
    if (smartSearch) {
        smartSearch.addEventListener('input', (e) => {
            const term = e.target.value.toLowerCase();
            const rows = document.querySelectorAll('#nexusTable tbody tr');
            rows.forEach(row => {
                row.style.display = row.innerText.toLowerCase().includes(term) ? '' : 'none';
            });
        });
    }
});
