document.addEventListener('DOMContentLoaded', () => {
    // Initialize search and filter functionality
    initSearchFilter();

    // Initialize modal overlay events
    initModals();

    // Render dashboard charts if elements are present
    initCharts();
});

// 1. Search and Filter Table rows dynamically
function initSearchFilter() {
    const searchInput = document.getElementById('search-employee');
    const deptFilter = document.getElementById('filter-dept');
    const tableBody = document.getElementById('employee-table-body');

    if (!tableBody) return;

    function filterTable() {
        const query = searchInput ? searchInput.value.toLowerCase() : '';
        const dept = deptFilter ? deptFilter.value : 'all';
        const rows = tableBody.getElementsByTagName('tr');

        for (let row of rows) {
            const name = row.querySelector('.emp-name')?.textContent.toLowerCase() || '';
            const code = row.querySelector('.emp-code')?.textContent.toLowerCase() || '';
            const email = row.querySelector('.emp-email')?.textContent.toLowerCase() || '';
            const rowDept = row.getAttribute('data-dept') || '';

            const matchesSearch = name.includes(query) || code.includes(query) || email.includes(query);
            const matchesDept = (dept === 'all' || rowDept === dept);

            if (matchesSearch && matchesDept) {
                row.style.display = '';
            } else {
                row.style.display = 'none';
            }
        }
    }

    if (searchInput) searchInput.addEventListener('input', filterTable);
    if (deptFilter) deptFilter.addEventListener('change', filterTable);
}

// 2. Modals opening, closing, and edit populating
function initModals() {
    // Open standard modal
    window.openModal = function(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.style.display = 'flex';
            setTimeout(() => modal.classList.add('active'), 10);
        }
    };

    // Close standard modal
    window.closeModal = function(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.remove('active');
            setTimeout(() => modal.style.display = 'none', 300);
        }
    };

    // Close modal on overlay click
    document.querySelectorAll('.modal-overlay').forEach(overlay => {
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) {
                const id = overlay.getAttribute('id');
                closeModal(id);
            }
        });
    });

    // Populate Employee Edit Form
    window.editEmployee = function(employeeDataString) {
        try {
            const emp = JSON.parse(employeeDataString);
            const form = document.getElementById('employee-form');
            if (!form) return;

            // Change modal title and action
            document.getElementById('modal-title').textContent = 'Edit Employee';
            form.action = `/employees/edit/${emp.id}`;

            // Populate inputs
            document.getElementById('emp_id').value = emp.id;
            document.getElementById('first_name').value = emp.first_name;
            document.getElementById('last_name').value = emp.last_name;
            document.getElementById('email').value = emp.email;
            document.getElementById('phone').value = emp.phone;
            document.getElementById('job_title').value = emp.job_title;
            document.getElementById('department_id').value = emp.department_id;
            document.getElementById('status').value = emp.status;
            document.getElementById('base_salary').value = emp.base_salary;
            document.getElementById('hire_date').value = emp.hire_date;

            openModal('employee-modal');
        } catch (e) {
            console.error("Failed to parse employee data for editing", e);
        }
    };

    // Setup Add Employee Form (resets values from edit states)
    window.addEmployee = function() {
        const form = document.getElementById('employee-form');
        if (!form) return;

        document.getElementById('modal-title').textContent = 'Add Employee';
        form.action = '/employees/add';
        form.reset();
        
        // Ensure ID is blank for new records
        const idField = document.getElementById('emp_id');
        if (idField) idField.value = '';

        // Default hire date to today
        const hireDateField = document.getElementById('hire_date');
        if (hireDateField) {
            hireDateField.value = new Date().toISOString().split('T')[0];
        }

        openModal('employee-modal');
    };

    // Populate Department Edit Form
    window.editDepartment = function(deptDataString) {
        try {
            const dept = JSON.parse(deptDataString);
            const form = document.getElementById('department-form');
            if (!form) return;

            document.getElementById('modal-title').textContent = 'Edit Department';
            form.action = `/departments/edit/${dept.id}`;

            document.getElementById('dept_id').value = dept.id;
            document.getElementById('name').value = dept.name;
            document.getElementById('manager_name').value = dept.manager_name;
            document.getElementById('description').value = dept.description || '';

            openModal('department-modal');
        } catch(e) {
            console.error("Failed to parse department data for editing", e);
        }
    };

    // Setup Add Department Form
    window.addDepartment = function() {
        const form = document.getElementById('department-form');
        if (!form) return;

        document.getElementById('modal-title').textContent = 'Add Department';
        form.action = '/departments/add';
        form.reset();

        const idField = document.getElementById('dept_id');
        if (idField) idField.value = '';

        openModal('department-modal');
    };

    // Populate Attendance Details/Edit Form
    window.editAttendance = function(attDataString) {
        try {
            const att = JSON.parse(attDataString);
            const form = document.getElementById('attendance-form');
            if (!form) return;

            document.getElementById('modal-title').textContent = `Log Attendance: ${att.employee_name}`;
            form.action = `/attendance/log/${att.employee_id}`;

            document.getElementById('att_date').value = att.date;
            document.getElementById('att_status').value = att.status;
            document.getElementById('check_in_time').value = att.check_in_time === '-' ? '' : att.check_in_time;
            document.getElementById('check_out_time').value = att.check_out_time === '-' ? '' : att.check_out_time;

            openModal('attendance-modal');
        } catch(e) {
            console.error("Failed to parse attendance data", e);
        }
    };

    // Populate Payroll Record Modal
    window.paySalary = function(empDataString) {
        try {
            const emp = JSON.parse(empDataString);
            const form = document.getElementById('payroll-form');
            if (!form) return;

            document.getElementById('modal-title').textContent = `Pay Salary: ${emp.full_name}`;
            form.action = `/payroll/pay/${emp.id}`;

            document.getElementById('pay_emp_id').value = emp.id;
            document.getElementById('pay_amount').value = emp.base_salary;
            
            // Default period to current month/year
            const months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
            const d = new Date();
            document.getElementById('pay_period').value = `${months[d.getMonth()]} ${d.getFullYear()}`;
            document.getElementById('pay_notes').value = `Regular monthly salary distribution. ID: ${emp.emp_code}`;

            openModal('payroll-modal');
        } catch(e) {
            console.error("Failed to parse employee data for payroll", e);
        }
    };
}

// 3. Render Dashboard Chart.js charts
function initCharts() {
    const deptCanvas = document.getElementById('deptChart');
    const payrollCanvas = document.getElementById('payrollChart');

    // Simple customization for Chart.js tooltips/looks
    if (typeof Chart === 'undefined') return;

    Chart.defaults.color = '#94a3b8';
    Chart.defaults.font.family = "'Plus Jakarta Sans', sans-serif";

    if (deptCanvas) {
        try {
            const labels = JSON.parse(deptCanvas.getAttribute('data-labels') || '[]');
            const counts = JSON.parse(deptCanvas.getAttribute('data-counts') || '[]');

            new Chart(deptCanvas, {
                type: 'doughnut',
                data: {
                    labels: labels,
                    datasets: [{
                        data: counts,
                        backgroundColor: [
                            'rgba(99, 102, 241, 0.7)',
                            'rgba(14, 165, 233, 0.7)',
                            'rgba(16, 185, 129, 0.7)',
                            'rgba(245, 158, 11, 0.7)',
                            'rgba(244, 63, 94, 0.7)',
                            'rgba(168, 85, 247, 0.7)'
                        ],
                        borderColor: '#131b2e',
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                padding: 15,
                                usePointStyle: true,
                                boxWidth: 8
                            }
                        }
                    },
                    cutout: '70%'
                }
            });
        } catch (e) {
            console.error("Failed to render department chart", e);
        }
    }

    if (payrollCanvas) {
        try {
            const labels = JSON.parse(payrollCanvas.getAttribute('data-labels') || '[]');
            const amounts = JSON.parse(payrollCanvas.getAttribute('data-amounts') || '[]');

            new Chart(payrollCanvas, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Salary Expense ($)',
                        data: amounts,
                        backgroundColor: 'rgba(99, 102, 241, 0.7)',
                        borderColor: '#6366f1',
                        borderWidth: 1.5,
                        borderRadius: 6,
                        hoverBackgroundColor: 'rgba(99, 102, 241, 0.9)'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        x: {
                            grid: {
                                display: false
                            }
                        },
                        y: {
                            grid: {
                                color: 'rgba(255, 255, 255, 0.05)'
                            },
                            ticks: {
                                callback: function(value) {
                                    return '$' + value.toLocaleString();
                                }
                            }
                        }
                    }
                }
            });
        } catch (e) {
            console.error("Failed to render payroll chart", e);
        }
    }
}
