document.addEventListener('DOMContentLoaded', function () {
    const roleSelect = document.getElementById('role-select');
    const deptSelect = document.getElementById('dept-select');
    const deptCol = document.getElementById('dept-col');
    const roleCol = document.getElementById('role-col');

    if (roleSelect && deptSelect) {
        function updateDepartmentOptions() {
            const roleId = roleSelect.value;
            if (!roleId) return;

            fetch(`/accounts/api/departments-for-role/${roleId}/`)
                .then(r => r.json())
                .then(data => {
                    const currentDeptId = deptSelect.getAttribute("data-current-dept-id") || "";
                    deptSelect.innerHTML = '<option value="">-- Select Department --</option>';

                    if (data.length === 0) {
                        // Receptionist — hide department column, expand role column
                        if (deptCol) deptCol.style.display = 'none';
                        if (roleCol) {
                            roleCol.classList.remove('col-6');
                            roleCol.classList.add('col-12');
                        }
                    } else {
                        data.forEach(d => {
                            const isSelected = d.id == currentDeptId ? 'selected' : '';
                            deptSelect.innerHTML += `<option value="${d.id}" ${isSelected}>${d.name}</option>`;
                        });
                        if (deptCol) deptCol.style.display = 'block';
                        if (roleCol) {
                            roleCol.classList.remove('col-12');
                            roleCol.classList.add('col-6');
                        }
                    }
                });
        }

        roleSelect.addEventListener('change', updateDepartmentOptions);
        updateDepartmentOptions(); // run on page load
    }
});
