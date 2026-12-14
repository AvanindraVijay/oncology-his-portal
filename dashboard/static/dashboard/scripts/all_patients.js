document.addEventListener("DOMContentLoaded", function() {
	// Search
	const patientSearch = document.getElementById("patientSearchInput");
	const patientTable = document.getElementById("patientTableBody");

	if (patientSearch && patientTable) {
		patientSearch.addEventListener("input", function () {
			const query = this.value.toLowerCase().trim();
			patientTable.querySelectorAll("tr").forEach(function (row) {
				if (row.cells.length < 2) return;
				const name = row.cells[0].textContent.toLowerCase();
				const uhid = row.cells[1].textContent.toLowerCase();
				row.style.display = (name.includes(query) || uhid.includes(query)) ? "" : "none";
			});
		});
	}

	// Make table rows clickable
	document.querySelectorAll('.table-custom tbody tr[data-href]').forEach(row => {
		row.addEventListener('click', function(e) {
			if (e.target.closest('a') || e.target.closest('button') || e.target.closest('input') || e.target.closest('.btn-review-icon') || e.target.closest('.action-btn')) {
				return;
			}
			window.location.href = this.dataset.href;
		});
	});
});

// Filter tabs
function filterTable(status, btn) {
	const patientSearch = document.getElementById("patientSearchInput");
	const patientTable = document.getElementById("patientTableBody");
	
	document.querySelectorAll(".filter-tab").forEach(t => t.classList.remove("active"));
	btn.classList.add("active");
	if (patientSearch) patientSearch.value = "";
	if (patientTable) {
		patientTable.querySelectorAll("tr").forEach(function (row) {
			if (row.cells.length < 2) return;
			row.style.display = (status === "all" || row.dataset.status === status) ? "" : "none";
		});
	}
}

// Delete modal
function confirmDelete(patientId, patientName, deleteUrl) {
	document.getElementById("deletePatientName").textContent = patientName;
	document.getElementById("deleteForm").action = deleteUrl;
	const modal = new bootstrap.Modal(document.getElementById("deleteModal"));
	modal.show();
}
