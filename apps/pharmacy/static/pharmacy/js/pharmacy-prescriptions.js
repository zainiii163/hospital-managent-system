// Pharmacy Prescriptions JavaScript

const API_BASE = '/api/pharmacy/api';
let currentPage = 1;
let currentFilter = {};

// Load prescriptions
async function loadPrescriptions(page = 1, filters = {}) {
    try {
        let url = `${API_BASE}/prescriptions/?page=${page}`;
        
        if (filters.search) url += `&search=${filters.search}`;
        if (filters.status) url += `&status=${filters.status}`;
        if (filters.payment) url += `&payment_status=${filters.payment}`;
        
        const data = await pharmacyFetch(url);
        renderPrescriptionsTable(data.results || []);
        renderPrescriptionPagination(data.count, page);
        updatePrescriptionStats();
    } catch (error) {
        console.error('Error loading prescriptions:', error);
    }
}

// Render prescriptions table
function renderPrescriptionsTable(prescriptions) {
    const tbody = document.getElementById('prescriptions-table-body');
    
    if (!prescriptions || prescriptions.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" class="text-center py-4">No prescriptions found</td></tr>';
        return;
    }
    
    let html = '';
    prescriptions.forEach(prescription => {
        const statusClass = getStatusClass(prescription.status);
        const paymentClass = getPaymentClass(prescription.payment_status);
        
        html += `
            <tr class="fade-in">
                <td><strong>${prescription.prescription_id}</strong></td>
                <td>${prescription.patient_name}</td>
                <td>${prescription.doctor_name || 'N/A'}</td>
                <td><span class="status-badge ${statusClass}">${prescription.status}</span></td>
                <td>${prescription.total_items}</td>
                <td>$${formatCurrency(prescription.total_amount)}</td>
                <td><span class="status-badge ${paymentClass}">${prescription.payment_status}</span></td>
                <td>${new Date(prescription.created_at).toLocaleDateString()}</td>
                <td>
                    <div class="btn-group btn-group-sm">
                        <button class="btn btn-outline-primary" onclick="viewPrescription('${prescription.prescription_id}')">
                            <i class="fas fa-eye"></i>
                        </button>
                        ${prescription.status === 'pending' ? `
                            <button class="btn btn-outline-success" onclick="dispensePrescription('${prescription.prescription_id}')">
                                <i class="fas fa-check"></i>
                            </button>
                            <button class="btn btn-outline-danger" onclick="cancelPrescription('${prescription.prescription_id}')">
                                <i class="fas fa-times"></i>
                            </button>
                        ` : ''}
                    </div>
                </td>
            </tr>
        `;
    });
    tbody.innerHTML = html;
}

// Render pagination
function renderPrescriptionPagination(totalCount, currentPage) {
    const pageSize = 20;
    const totalPages = Math.ceil(totalCount / pageSize);
    const pagination = document.getElementById('prescription-pagination');
    
    if (totalPages <= 1) {
        pagination.innerHTML = '';
        return;
    }
    
    let html = '';
    html += `<li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
        <a class="page-link" href="#" onclick="loadPrescriptions(${currentPage - 1}, currentFilter)">Previous</a>
    </li>`;
    
    for (let i = 1; i <= totalPages; i++) {
        if (i === 1 || i === totalPages || (i >= currentPage - 2 && i <= currentPage + 2)) {
            html += `<li class="page-item ${i === currentPage ? 'active' : ''}">
                <a class="page-link" href="#" onclick="loadPrescriptions(${i}, currentFilter)">${i}</a>
            </li>`;
        }
    }
    
    html += `<li class="page-item ${currentPage === totalPages ? 'disabled' : ''}">
        <a class="page-link" href="#" onclick="loadPrescriptions(${currentPage + 1}, currentFilter)">Next</a>
    </li>`;
    
    pagination.innerHTML = html;
}

// Update prescription stats
async function updatePrescriptionStats() {
    try {
        const response = await fetch(`${API_BASE}/analytics/prescriptions/`);
        const stats = await response.json();
        
        document.getElementById('total-prescriptions').textContent = stats.total_prescriptions;
        document.getElementById('pending-prescriptions').textContent = stats.pending_count;
        document.getElementById('dispensed-prescriptions').textContent = stats.dispensed_count;
        document.getElementById('cancelled-prescriptions').textContent = stats.cancelled_count;
    } catch (error) {
        console.error('Error updating prescription stats:', error);
    }
}

// Apply filters
function applyPrescriptionFilters() {
    currentFilter = {
        search: document.getElementById('searchPrescriptions').value,
        status: document.getElementById('statusFilter').value,
        payment: document.getElementById('paymentFilter').value
    };
    loadPrescriptions(1, currentFilter);
}

// Load dropdown data
async function loadDropdownData() {
    try {
        const [patientsData, doctorsData, medicationsData] = await Promise.all([
            pharmacyFetch('/api/patients/api/patients/?page_size=200'),
            pharmacyFetch('/api/doctors/api/doctors/?page_size=200'),
            pharmacyFetch(`${API_BASE}/medications/?page_size=200`),
        ]);

        const patients = patientsData.results || [];
        const doctors = doctorsData.results || [];
        const medications = medicationsData.results || [];
        
        const patientSelect = document.getElementById('patientSelect');
        patientSelect.innerHTML = '<option value="">Select Patient</option>';
        patients.forEach(patient => {
            const name = patient.full_name ||
                `${patient.user_details?.first_name || ''} ${patient.user_details?.last_name || ''}`.trim() ||
                patient.patient_id;
            patientSelect.innerHTML += `<option value="${patient.id}">${name}</option>`;
        });
        
        const doctorSelect = document.getElementById('doctorSelect');
        doctorSelect.innerHTML = '<option value="">Select Doctor</option>';
        doctors.forEach(doctor => {
            const name = doctor.user_details ?
                `Dr. ${doctor.user_details.first_name} ${doctor.user_details.last_name}` :
                doctor.doctor_id;
            doctorSelect.innerHTML += `<option value="${doctor.id}">${name}</option>`;
        });
        
        const medicationSelects = document.querySelectorAll('.medication-select');
        medicationSelects.forEach(select => {
            select.innerHTML = '<option value="">Select Medication</option>';
            medications.forEach(med => {
                select.innerHTML += `<option value="${med.id}">${med.name} (${med.generic_name})</option>`;
            });
        });
    } catch (error) {
        console.error('Error loading dropdown data:', error);
    }
}

// Add prescription item
function addPrescriptionItem() {
    const container = document.getElementById('prescriptionItems');
    const newItem = document.createElement('div');
    newItem.className = 'row g-3 prescription-item mb-3 fade-in';
    newItem.innerHTML = `
        <div class="col-md-4">
            <label class="form-label">Medication *</label>
            <select class="form-select medication-select" name="medication[]" required>
                <option value="">Select Medication</option>
            </select>
        </div>
        <div class="col-md-2">
            <label class="form-label">Dosage *</label>
            <input type="text" class="form-control" name="dosage[]" placeholder="e.g., 500mg" required>
        </div>
        <div class="col-md-2">
            <label class="form-label">Frequency *</label>
            <input type="text" class="form-control" name="frequency[]" placeholder="e.g., 3x daily" required>
        </div>
        <div class="col-md-2">
            <label class="form-label">Duration *</label>
            <input type="text" class="form-control" name="duration[]" placeholder="e.g., 7 days" required>
        </div>
        <div class="col-md-1">
            <label class="form-label">Quantity *</label>
            <input type="number" class="form-control" name="quantity[]" min="1" required>
        </div>
        <div class="col-md-1">
            <label class="form-label">&nbsp;</label>
            <button type="button" class="btn btn-danger w-100" onclick="removePrescriptionItem(this)">
                <i class="fas fa-trash"></i>
            </button>
        </div>
    `;
    container.appendChild(newItem);
    
    // Load medications for new select
    loadMedicationsForSelect(newItem.querySelector('.medication-select'));
}

// Remove prescription item
function removePrescriptionItem(button) {
    const items = document.querySelectorAll('.prescription-item');
    if (items.length > 1) {
        button.closest('.prescription-item').remove();
    } else {
        alert('At least one item is required');
    }
}

// Load medications for select
async function loadMedicationsForSelect(select) {
    try {
        const response = await fetch(`${API_BASE}/medications/`);
        const medications = await response.json();
        
        select.innerHTML = '<option value="">Select Medication</option>';
        medications.results.forEach(med => {
            select.innerHTML += `<option value="${med.id}">${med.name} (${med.generic_name})</option>`;
        });
    } catch (error) {
        console.error('Error loading medications:', error);
    }
}

// Create prescription
async function createPrescription() {
    const form = document.getElementById('createPrescriptionForm');
    const formData = new FormData(form);
    
    const items = [];
    const itemRows = document.querySelectorAll('.prescription-item');
    itemRows.forEach(row => {
        items.push({
            medication_id: parseInt(row.querySelector('[name="medication[]"]').value),
            dosage: row.querySelector('[name="dosage[]"]').value,
            frequency: row.querySelector('[name="frequency[]"]').value,
            duration: row.querySelector('[name="duration[]"]').value,
            quantity: parseInt(row.querySelector('[name="quantity[]"]').value),
            instructions: '',
            discount: 0
        });
    });
    
    const data = {
        patient: parseInt(formData.get('patient')),
        doctor: formData.get('doctor') ? parseInt(formData.get('doctor')) : null,
        appointment: formData.get('appointment') ? parseInt(formData.get('appointment')) : null,
        diagnosis: formData.get('diagnosis'),
        notes: formData.get('notes'),
        items: items
    };
    
    try {
        await pharmacyFetch(`${API_BASE}/prescriptions/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        
        bootstrap.Modal.getInstance(document.getElementById('createPrescriptionModal')).hide();
        form.reset();
        // Reset items to single row
        document.getElementById('prescriptionItems').innerHTML = `
            <div class="row g-3 prescription-item mb-3">
                <div class="col-md-4">
                    <label class="form-label">Medication *</label>
                    <select class="form-select medication-select" name="medication[]" required>
                        <option value="">Select Medication</option>
                    </select>
                </div>
                <div class="col-md-2">
                    <label class="form-label">Dosage *</label>
                    <input type="text" class="form-control" name="dosage[]" placeholder="e.g., 500mg" required>
                </div>
                <div class="col-md-2">
                    <label class="form-label">Frequency *</label>
                    <input type="text" class="form-control" name="frequency[]" placeholder="e.g., 3x daily" required>
                </div>
                <div class="col-md-2">
                    <label class="form-label">Duration *</label>
                    <input type="text" class="form-control" name="duration[]" placeholder="e.g., 7 days" required>
                </div>
                <div class="col-md-1">
                    <label class="form-label">Quantity *</label>
                    <input type="number" class="form-control" name="quantity[]" min="1" required>
                </div>
                <div class="col-md-1">
                    <label class="form-label">&nbsp;</label>
                    <button type="button" class="btn btn-danger w-100" onclick="removePrescriptionItem(this)">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `;
        loadDropdownData();
        loadPrescriptions(currentPage, currentFilter);
        alert('Prescription created successfully');
    } catch (error) {
        console.error('Error creating prescription:', error);
        alert('Error creating prescription: ' + error.message);
    }
}

// View prescription
async function viewPrescription(prescriptionId) {
    try {
        const response = await fetch(`${API_BASE}/prescriptions/?prescription_id=${prescriptionId}`);
        const data = await response.json();
        const prescription = data.results[0];
        
        let itemsHtml = '';
        prescription.items.forEach(item => {
            itemsHtml += `
                <tr>
                    <td>${item.medication_name}</td>
                    <td>${item.dosage}</td>
                    <td>${item.frequency}</td>
                    <td>${item.duration}</td>
                    <td>${item.quantity}</td>
                    <td>$${formatCurrency(item.total_price)}</td>
                    <td>${item.is_dispensed ? '<span class="text-success"><i class="fas fa-check"></i></span>' : '<span class="text-muted">Pending</span>'}</td>
                </tr>
            `;
        });
        
        const html = `
            <div class="row mb-3">
                <div class="col-md-6">
                    <strong>Prescription ID:</strong> ${prescription.prescription_id}<br>
                    <strong>Patient:</strong> ${prescription.patient_name}<br>
                    <strong>Doctor:</strong> ${prescription.doctor_name || 'N/A'}
                </div>
                <div class="col-md-6">
                    <strong>Status:</strong> <span class="status-badge ${getStatusClass(prescription.status)}">${prescription.status}</span><br>
                    <strong>Total Amount:</strong> $${formatCurrency(prescription.total_amount)}<br>
                    <strong>Created:</strong> ${new Date(prescription.created_at).toLocaleString()}
                </div>
            </div>
            ${prescription.diagnosis ? `<div class="mb-3"><strong>Diagnosis:</strong><p>${prescription.diagnosis}</p></div>` : ''}
            ${prescription.notes ? `<div class="mb-3"><strong>Notes:</strong><p>${prescription.notes}</p></div>` : ''}
            <h6 class="mt-4">Prescription Items</h6>
            <table class="table">
                <thead>
                    <tr>
                        <th>Medication</th>
                        <th>Dosage</th>
                        <th>Frequency</th>
                        <th>Duration</th>
                        <th>Quantity</th>
                        <th>Price</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>${itemsHtml}</tbody>
            </table>
        `;
        
        document.getElementById('prescriptionDetails').innerHTML = html;
        new bootstrap.Modal(document.getElementById('viewPrescriptionModal')).show();
    } catch (error) {
        console.error('Error viewing prescription:', error);
    }
}

// Dispense prescription
async function dispensePrescription(prescriptionId) {
    if (!confirm('Are you sure you want to dispense this prescription?')) return;
    
    try {
        await pharmacyFetch(`${API_BASE}/prescriptions/${prescriptionId}/dispense/`, {
            method: 'POST'
        });
        
        loadPrescriptions(currentPage, currentFilter);
        updatePrescriptionStats();
        alert('Prescription dispensed successfully');
    } catch (error) {
        console.error('Error dispensing prescription:', error);
        alert('Error dispensing prescription: ' + error.message);
    }
}

// Cancel prescription
async function cancelPrescription(prescriptionId) {
    const reason = prompt('Enter cancellation reason (optional):');
    
    try {
        await pharmacyFetch(`${API_BASE}/prescriptions/${prescriptionId}/cancel/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ reason: reason })
        });
        
        loadPrescriptions(currentPage, currentFilter);
        updatePrescriptionStats();
        alert('Prescription cancelled successfully');
    } catch (error) {
        console.error('Error cancelling prescription:', error);
        alert('Error cancelling prescription: ' + error.message);
    }
}

// Refresh prescriptions
function refreshPrescriptions() {
    loadPrescriptions(currentPage, currentFilter);
}

// Helper functions
function getStatusClass(status) {
    const statusMap = {
        'pending': 'pending',
        'dispensed': 'dispensed',
        'partially_dispensed': 'warning',
        'cancelled': 'cancelled',
        'on_hold': 'info'
    };
    return statusMap[status] || 'info';
}

function getPaymentClass(status) {
    const statusMap = {
        'pending': 'pending',
        'paid': 'dispensed',
        'partial': 'warning'
    };
    return statusMap[status] || 'info';
}

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    loadPrescriptions();
    loadDropdownData();
    
    document.getElementById('searchPrescriptions').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') applyPrescriptionFilters();
    });
});
