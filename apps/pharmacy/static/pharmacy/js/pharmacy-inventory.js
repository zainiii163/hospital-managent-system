// Pharmacy Inventory JavaScript

const API_BASE = '/api/pharmacy/api';
let currentPage = 1;
let currentFilter = {};

// Load inventory
async function loadInventory(page = 1, filters = {}) {
    try {
        let url = `${API_BASE}/medications/?page=${page}`;
        
        if (filters.search) url += `&search=${filters.search}`;
        if (filters.category) url += `&category=${filters.category}`;
        if (filters.status) url += `&is_active=${filters.status === 'active'}`;
        
        const data = await pharmacyFetch(url);
        renderInventoryTable(data.results || []);
        renderPagination(data.count, page);
        updateBadges();
    } catch (error) {
        console.error('Error loading inventory:', error);
    }
}

// Render inventory table
function renderInventoryTable(medications) {
    const tbody = document.getElementById('inventory-table-body');
    
    if (!medications || medications.length === 0) {
        tbody.innerHTML = '<tr><td colspan="10" class="text-center py-4">No medications found</td></tr>';
        return;
    }
    
    let html = '';
    medications.forEach(med => {
        const statusBadge = getStockStatusBadge(med);
        html += `
            <tr class="fade-in">
                <td><strong>${med.name}</strong></td>
                <td>${med.generic_name}</td>
                <td>${med.category}</td>
                <td>${med.stock_quantity}</td>
                <td>${med.minimum_stock}</td>
                <td>$${formatCurrency(med.unit_price)}</td>
                <td>$${formatCurrency(med.selling_price)}</td>
                <td>${med.expiry_date}</td>
                <td>${statusBadge}</td>
                <td>
                    <div class="btn-group btn-group-sm">
                        <button class="btn btn-outline-primary" onclick="editMedication(${med.id})">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn btn-outline-success" onclick="openAddStockModal(${med.id}, '${med.name}', ${med.unit_price})">
                            <i class="fas fa-plus"></i>
                        </button>
                        <button class="btn btn-outline-danger" onclick="deleteMedication(${med.id})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `;
    });
    tbody.innerHTML = html;
}

// Get stock status badge
function getStockStatusBadge(med) {
    if (med.is_expired) {
        return '<span class="status-badge expired">Expired</span>';
    } else if (med.stock_quantity === 0) {
        return '<span class="status-badge out-of-stock">Out of Stock</span>';
    } else if (med.is_low_stock) {
        return '<span class="status-badge low-stock">Low Stock</span>';
    } else {
        return '<span class="status-badge active">In Stock</span>';
    }
}

// Render pagination
function renderPagination(totalCount, currentPage) {
    const pageSize = 20;
    const totalPages = Math.ceil(totalCount / pageSize);
    const pagination = document.getElementById('pagination');
    
    if (totalPages <= 1) {
        pagination.innerHTML = '';
        return;
    }
    
    let html = '';
    
    // Previous button
    html += `<li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
        <a class="page-link" href="#" onclick="loadInventory(${currentPage - 1}, currentFilter)">Previous</a>
    </li>`;
    
    // Page numbers
    for (let i = 1; i <= totalPages; i++) {
        if (i === 1 || i === totalPages || (i >= currentPage - 2 && i <= currentPage + 2)) {
            html += `<li class="page-item ${i === currentPage ? 'active' : ''}">
                <a class="page-link" href="#" onclick="loadInventory(${i}, currentFilter)">${i}</a>
            </li>`;
        } else if (i === currentPage - 3 || i === currentPage + 3) {
            html += '<li class="page-item disabled"><a class="page-link" href="#">...</a></li>';
        }
    }
    
    // Next button
    html += `<li class="page-item ${currentPage === totalPages ? 'disabled' : ''}">
        <a class="page-link" href="#" onclick="loadInventory(${currentPage + 1}, currentFilter)">Next</a>
    </li>`;
    
    pagination.innerHTML = html;
}

// Update badges
async function updateBadges() {
    try {
        const [lowStock, expired, nearExpiry, outOfStock] = await Promise.all([
            fetch(`${API_BASE}/medications/low-stock/`).then(r => r.json()),
            fetch(`${API_BASE}/medications/expired/`).then(r => r.json()),
            fetch(`${API_BASE}/medications/near-expiry/`).then(r => r.json()),
            fetch(`${API_BASE}/medications/out-of-stock/`).then(r => r.json())
        ]);
        
        document.getElementById('low-stock-badge').textContent = lowStock.length;
        document.getElementById('expired-badge').textContent = expired.length;
        document.getElementById('near-expiry-badge').textContent = nearExpiry.length;
        document.getElementById('out-of-stock-badge').textContent = outOfStock.length;
    } catch (error) {
        console.error('Error updating badges:', error);
    }
}

// Apply filters
function applyFilters() {
    currentFilter = {
        search: document.getElementById('searchInput').value,
        category: document.getElementById('categoryFilter').value,
        status: document.getElementById('statusFilter').value,
        stock: document.getElementById('stockFilter').value
    };
    
    if (currentFilter.stock === 'low') {
        loadFilteredMedications('low-stock');
    } else if (currentFilter.stock === 'expired') {
        loadFilteredMedications('expired');
    } else if (currentFilter.stock === 'near_expiry') {
        loadFilteredMedications('near-expiry');
    } else if (currentFilter.stock === 'out_of_stock') {
        loadFilteredMedications('out-of-stock');
    } else {
        loadInventory(1, currentFilter);
    }
}

// Load filtered medications
async function loadFilteredMedications(filterType) {
    try {
        const response = await fetch(`${API_BASE}/medications/${filterType}/`);
        const medications = await response.json();
        renderInventoryTable(medications);
        document.getElementById('pagination').innerHTML = '';
    } catch (error) {
        console.error('Error loading filtered medications:', error);
    }
}

// Show specific filters
function showLowStock() { document.getElementById('stockFilter').value = 'low'; applyFilters(); }
function showExpired() { document.getElementById('stockFilter').value = 'expired'; applyFilters(); }
function showNearExpiry() { document.getElementById('stockFilter').value = 'near_expiry'; applyFilters(); }
function showOutOfStock() { document.getElementById('stockFilter').value = 'out_of_stock'; applyFilters(); }

// Load suppliers
async function loadSuppliers() {
    try {
        const response = await fetch(`${API_BASE}/suppliers/`);
        const suppliers = await response.json();
        
        const select = document.getElementById('supplierSelect');
        select.innerHTML = '<option value="">Select Supplier</option>';
        suppliers.results.forEach(supplier => {
            select.innerHTML += `<option value="${supplier.id}">${supplier.name}</option>`;
        });
    } catch (error) {
        console.error('Error loading suppliers:', error);
    }
}

// Add medication
async function addMedication() {
    const form = document.getElementById('addMedicationForm');
    const formData = new FormData(form);
    const data = Object.fromEntries(formData.entries());
    
    // Convert checkbox values
    data.is_prescription_required = form.querySelector('[name="is_prescription_required"]').checked;
    data.is_controlled_substance = form.querySelector('[name="is_controlled_substance"]').checked;
    data.is_active = form.querySelector('[name="is_active"]').checked;
    
    // Clean empty optional fields
    if (data.supplier === '') delete data.supplier;
    if (data.barcode === '') delete data.barcode;
    
    try {
        await pharmacyFetch(`${API_BASE}/medications/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        
        bootstrap.Modal.getInstance(document.getElementById('addMedicationModal')).hide();
        form.reset();
        loadInventory(currentPage, currentFilter);
        alert('Medication added successfully');
    } catch (error) {
        console.error('Error adding medication:', error);
        alert('Error adding medication: ' + error.message);
    }
}

// Edit medication
async function editMedication(id) {
    try {
        const response = await fetch(`${API_BASE}/medications/${id}/`);
        const med = await response.json();
        
        document.getElementById('editMedicationId').value = med.id;
        document.getElementById('editName').value = med.name;
        document.getElementById('editGenericName').value = med.generic_name;
        document.getElementById('editCategory').value = med.category;
        document.getElementById('editManufacturer').value = med.manufacturer;
        document.getElementById('editStockQuantity').value = med.stock_quantity;
        document.getElementById('editMinimumStock').value = med.minimum_stock;
        document.getElementById('editReorderQuantity').value = med.reorder_quantity;
        document.getElementById('editExpiryDate').value = med.expiry_date;
        document.getElementById('editUnitPrice').value = med.unit_price;
        document.getElementById('editSellingPrice').value = med.selling_price;
        document.getElementById('editPrescriptionRequired').checked = med.is_prescription_required;
        document.getElementById('editControlledSubstance').checked = med.is_controlled_substance;
        document.getElementById('editIsActive').checked = med.is_active;
        
        new bootstrap.Modal(document.getElementById('editMedicationModal')).show();
    } catch (error) {
        console.error('Error loading medication:', error);
    }
}

// Update medication
async function updateMedication() {
    const form = document.getElementById('editMedicationForm');
    const formData = new FormData(form);
    const data = Object.fromEntries(formData.entries());
    const id = data.id;
    delete data.id;
    
    data.is_prescription_required = form.querySelector('[name="is_prescription_required"]').checked;
    data.is_controlled_substance = form.querySelector('[name="is_controlled_substance"]').checked;
    data.is_active = form.querySelector('[name="is_active"]').checked;
    
    // Clean empty optional fields
    if (data.supplier === '') delete data.supplier;
    if (data.barcode === '') delete data.barcode;
    
    try {
        await pharmacyFetch(`${API_BASE}/medications/${id}/`, {
            method: 'PATCH',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        
        bootstrap.Modal.getInstance(document.getElementById('editMedicationModal')).hide();
        loadInventory(currentPage, currentFilter);
        alert('Medication updated successfully');
    } catch (error) {
        console.error('Error updating medication:', error);
        alert('Error updating medication: ' + error.message);
    }
}

// Delete medication
async function deleteMedication(id) {
    if (!confirm('Are you sure you want to delete this medication?')) return;
    
    try {
        await pharmacyFetch(`${API_BASE}/medications/${id}/`, {
            method: 'DELETE'
        });
        
        loadInventory(currentPage, currentFilter);
        alert('Medication deleted successfully');
    } catch (error) {
        console.error('Error deleting medication:', error);
        alert('Error deleting medication: ' + error.message);
    }
}

// Open add stock modal
function openAddStockModal(id, name, unitPrice) {
    document.getElementById('addStockMedicationId').value = id;
    document.getElementById('addStockMedicationName').value = name;
    document.getElementById('addStockUnitCost').value = unitPrice;
    document.getElementById('addStockQuantity').value = '';
    document.getElementById('addStockReferenceNumber').value = '';
    document.getElementById('addStockNotes').value = '';
    
    new bootstrap.Modal(document.getElementById('addStockModal')).show();
}

// Submit add stock
async function submitAddStock() {
    const data = {
        medication_id: parseInt(document.getElementById('addStockMedicationId').value),
        quantity: parseInt(document.getElementById('addStockQuantity').value),
        unit_cost: parseFloat(document.getElementById('addStockUnitCost').value),
        reference_number: document.getElementById('addStockReferenceNumber').value,
        notes: document.getElementById('addStockNotes').value
    };
    
    try {
        await pharmacyFetch(`${API_BASE}/transactions/add-stock/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        
        bootstrap.Modal.getInstance(document.getElementById('addStockModal')).hide();
        loadInventory(currentPage, currentFilter);
        updateBadges();
        alert('Stock added successfully');
    } catch (error) {
        console.error('Error adding stock:', error);
        alert('Error adding stock: ' + error.message);
    }
}

// Refresh inventory
function refreshInventory() {
    loadInventory(currentPage, currentFilter);
}

// Export inventory
function exportInventory() {
    alert('Export functionality would be implemented here');
}

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    loadInventory();
    loadSuppliers();
    
    // Search on enter
    document.getElementById('searchInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') applyFilters();
    });
});
