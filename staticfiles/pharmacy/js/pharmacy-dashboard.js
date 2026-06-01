// Pharmacy Dashboard JavaScript

const API_BASE = '/api/pharmacy/api';
let dashboardSalesChart = null;

// Load dashboard statistics
async function loadDashboardStats() {
    try {
        const data = await pharmacyFetch(`${API_BASE}/analytics/dashboard/`);
        document.getElementById('total-medications').textContent = data.total_medications ?? 0;
        document.getElementById('low-stock-count').textContent = data.low_stock_count ?? 0;
        document.getElementById('expired-count').textContent = data.expired_count ?? 0;
        document.getElementById('inventory-value').textContent = `$${formatCurrency(data.total_inventory_value)}`;
        document.getElementById('total-prescriptions').textContent = data.total_prescriptions ?? 0;
        document.getElementById('pending-prescriptions').textContent = data.pending_count ?? 0;
        document.getElementById('today-sales').textContent = `$${formatCurrency(data.today_sales)}`;
        document.getElementById('active-alerts').textContent = data.total_alerts ?? 0;
        
        // Load top selling medications
        loadTopSellingMedications(data.top_selling_medications);
        
        // Load sales chart
        loadSalesChart();
        
        // Load recent prescriptions
        loadRecentPrescriptions();
        
        // Load alerts
        loadAlerts();
    } catch (error) {
        console.error('Error loading dashboard stats:', error);
    }
}

// Load top selling medications
function loadTopSellingMedications(medications) {
    const container = document.getElementById('top-selling-container');
    
    if (!medications || medications.length === 0) {
        container.innerHTML = '<p class="text-muted text-center">No data available</p>';
        return;
    }
    
    let html = '<div class="list-group list-group-flush">';
    medications.forEach((med, index) => {
        html += `
            <div class="list-group-item d-flex justify-content-between align-items-center fade-in">
                <div>
                    <span class="badge bg-primary me-2">${index + 1}</span>
                    <strong>${med.name}</strong>
                    <small class="text-muted d-block">${med.generic_name}</small>
                </div>
                <span class="badge bg-success">${med.total_sales} sold</span>
            </div>
        `;
    });
    html += '</div>';
    container.innerHTML = html;
}

// Load sales chart
async function loadSalesChart() {
    try {
        const data = await pharmacyFetch(`${API_BASE}/analytics/sales/?days=30`);
        
        const labels = data.map(d => d.date);
        const salesData = data.map(d => parseFloat(d.total_sales || 0));
        const quantityData = data.map(d => d.total_quantity || 0);
        
        const ctx = document.getElementById('salesChart').getContext('2d');
        dashboardSalesChart = destroyChart(dashboardSalesChart);
        dashboardSalesChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Sales ($)',
                    data: salesData,
                    borderColor: '#4e73df',
                    backgroundColor: 'rgba(78, 115, 223, 0.1)',
                    fill: true,
                    tension: 0.4
                }, {
                    label: 'Quantity Sold',
                    data: quantityData,
                    borderColor: '#1cc88a',
                    backgroundColor: 'rgba(28, 200, 138, 0.1)',
                    fill: true,
                    tension: 0.4,
                    yAxisID: 'y1'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    mode: 'index',
                    intersect: false
                },
                plugins: {
                    legend: {
                        position: 'top'
                    }
                },
                scales: {
                    y: {
                        type: 'linear',
                        display: true,
                        position: 'left',
                        title: {
                            display: true,
                            text: 'Sales ($)'
                        }
                    },
                    y1: {
                        type: 'linear',
                        display: true,
                        position: 'right',
                        title: {
                            display: true,
                            text: 'Quantity'
                        },
                        grid: {
                            drawOnChartArea: false
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading sales chart:', error);
    }
}

// Load recent prescriptions
async function loadRecentPrescriptions() {
    try {
        const data = await pharmacyFetch(`${API_BASE}/prescriptions/?limit=5`);
        
        const tbody = document.getElementById('recent-prescriptions-body');
        
        if (!data.results || data.results.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="text-center py-4">No prescriptions found</td></tr>';
            return;
        }
        
        let html = '';
        data.results.forEach(prescription => {
            const statusClass = getStatusClass(prescription.status);
            html += `
                <tr class="fade-in">
                    <td><strong>${prescription.prescription_id}</strong></td>
                    <td>${prescription.patient_name}</td>
                    <td>${prescription.doctor_name || 'N/A'}</td>
                    <td><span class="status-badge ${statusClass}">${prescription.status}</span></td>
                    <td>$${formatCurrency(prescription.total_amount)}</td>
                    <td>${new Date(prescription.created_at).toLocaleDateString()}</td>
                    <td>
                        <button class="btn btn-sm btn-outline-primary" onclick="viewPrescription('${prescription.prescription_id}')">
                            <i class="fas fa-eye"></i>
                        </button>
                    </td>
                </tr>
            `;
        });
        tbody.innerHTML = html;
    } catch (error) {
        console.error('Error loading recent prescriptions:', error);
    }
}

// Load alerts
async function loadAlerts() {
    try {
        const response = await fetch(`${API_BASE}/alerts/active/`);
        const alerts = await response.json();
        
        const container = document.getElementById('alerts-container');
        
        if (!alerts || alerts.length === 0) {
            container.innerHTML = '<p class="text-muted text-center py-4">No active alerts</p>';
            document.getElementById('alerts-section').style.display = 'none';
            return;
        }
        
        document.getElementById('alerts-section').style.display = 'block';
        
        let html = '';
        alerts.forEach(alert => {
            const severityClass = alert.severity;
            html += `
                <div class="alert-card ${severityClass} fade-in">
                    <div class="d-flex justify-content-between align-items-start">
                        <div>
                            <h6 class="mb-1">
                                <i class="fas fa-${getAlertIcon(alert.alert_type)} me-2"></i>
                                ${alert.alert_type.replace('_', ' ').toUpperCase()}
                            </h6>
                            <p class="mb-1">${alert.message}</p>
                            <small class="text-muted">${new Date(alert.created_at).toLocaleString()}</small>
                        </div>
                        <button class="btn btn-sm btn-outline-primary" onclick="resolveAlert(${alert.id})">
                            Resolve
                        </button>
                    </div>
                </div>
            `;
        });
        container.innerHTML = html;
    } catch (error) {
        console.error('Error loading alerts:', error);
    }
}

// Check and create alerts
async function checkAlerts() {
    try {
        await pharmacyFetch(`${API_BASE}/alerts/check/`, { method: 'POST' });
        loadAlerts();
        loadDashboardStats();
    } catch (error) {
        console.error('Error checking alerts:', error);
    }
}

// Resolve alert
async function resolveAlert(alertId) {
    try {
        await pharmacyFetch(`${API_BASE}/alerts/${alertId}/resolve/`, { method: 'POST' });
        loadAlerts();
        loadDashboardStats();
    } catch (error) {
        console.error('Error resolving alert:', error);
        alert('Failed to resolve alert: ' + error.message);
    }
}

// View prescription
function viewPrescription(prescriptionId) {
    window.location.href = `/pharmacy/prescriptions/?id=${prescriptionId}`;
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

function getAlertIcon(alertType) {
    const iconMap = {
        'low_stock': 'exclamation-triangle',
        'out_of_stock': 'box-open',
        'near_expiry': 'clock',
        'expired': 'calendar-times'
    };
    return iconMap[alertType] || 'bell';
}

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    loadDashboardStats();
    
    // Auto-refresh every 5 minutes
    setInterval(loadDashboardStats, 300000);
});
