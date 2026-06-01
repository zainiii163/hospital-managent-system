// Pharmacy Analytics JavaScript

const API_BASE = '/api/pharmacy/api';
let salesReportChart = null;
let categoryPieChart = null;

// Load sales report
async function loadSalesReport() {
    const period = document.getElementById('salesPeriod').value;
    const type = document.getElementById('salesType').value;
    
    try {
        let url;
        if (type === 'monthly') {
            url = `${API_BASE}/analytics/monthly-sales/`;
        } else {
            url = `${API_BASE}/analytics/sales/?days=${period}`;
        }
        
        const response = await fetch(url);
        const data = await response.json();
        
        renderSalesChart(data);
        renderSalesTable(data);
    } catch (error) {
        console.error('Error loading sales report:', error);
    }
}

// Render sales chart
function renderSalesChart(data) {
    const ctx = document.getElementById('salesReportChart').getContext('2d');
    salesReportChart = destroyChart(salesReportChart);
    
    const labels = data.map(d => d.date || d.month);
    const salesData = data.map(d => parseFloat(d.total_sales || 0));
    const quantityData = data.map(d => d.total_quantity || 0);
    
    salesReportChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Sales ($)',
                data: salesData,
                backgroundColor: 'rgba(78, 115, 223, 0.8)',
                borderColor: '#4e73df',
                borderWidth: 1,
                yAxisID: 'y'
            }, {
                label: 'Quantity Sold',
                data: quantityData,
                backgroundColor: 'rgba(28, 200, 138, 0.8)',
                borderColor: '#1cc88a',
                borderWidth: 1,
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
}

// Render sales table
function renderSalesTable(data) {
    const tbody = document.getElementById('salesDataTable');
    let html = '';
    
    data.forEach(d => {
        html += `
            <tr>
                <td>${d.date || d.month}</td>
                <td>$${parseFloat(d.total_sales || 0).toFixed(2)}</td>
                <td>${d.total_quantity || 0}</td>
                <td>${d.transaction_count || 0}</td>
            </tr>
        `;
    });
    
    tbody.innerHTML = html;
}

// Load category report
async function loadCategoryReport() {
    try {
        const response = await fetch(`${API_BASE}/analytics/category/`);
        const data = await response.json();
        
        renderCategoryChart(data);
        renderCategoryTable(data);
    } catch (error) {
        console.error('Error loading category report:', error);
    }
}

// Render category chart
function renderCategoryChart(data) {
    const ctx = document.getElementById('categoryPieChart').getContext('2d');
    categoryPieChart = destroyChart(categoryPieChart);
    
    const labels = data.map(d => d.category);
    const values = data.map(d => d.total_stock || 0);
    
    categoryPieChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: [
                    '#4e73df', '#1cc88a', '#36b9cc', '#f6c23e', '#e74a3b',
                    '#858796', '#5a5c69', '#6610f2', '#e83e8c', '#fd7e14'
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

// Render category table
function renderCategoryTable(data) {
    const tbody = document.getElementById('categoryTable');
    let html = '';
    
    data.forEach(d => {
        html += `
            <tr>
                <td><strong>${d.category}</strong></td>
                <td>${d.total_medications}</td>
                <td>${d.total_stock || 0}</td>
                <td>$${parseFloat(d.total_value || 0).toFixed(2)}</td>
                <td>${d.total_sales || 0}</td>
            </tr>
        `;
    });
    
    tbody.innerHTML = html;
}

// Load expiry report
async function loadExpiryReport() {
    try {
        const response = await fetch(`${API_BASE}/analytics/expiry/`);
        const data = await response.json();
        
        document.getElementById('expired-count').textContent = data.expired_count;
        document.getElementById('near-expiry-30').textContent = data.near_expiry_30_days.count;
        document.getElementById('near-expiry-60').textContent = data.near_expiry_60_days.count;
        document.getElementById('near-expiry-90').textContent = data.near_expiry_90_days.count;
        
        renderExpiryTable(data.near_expiry_30_days.medications);
    } catch (error) {
        console.error('Error loading expiry report:', error);
    }
}

// Render expiry table
function renderExpiryTable(medications) {
    const tbody = document.getElementById('expiryTable');
    
    if (!medications || medications.length === 0) {
        tbody.innerHTML = '<tr><td colspan="4" class="text-center">No medications near expiry</td></tr>';
        return;
    }
    
    let html = '';
    medications.forEach(med => {
        html += `
            <tr>
                <td><strong>${med.name}</strong></td>
                <td>${med.expiry_date}</td>
                <td>${med.stock_quantity}</td>
                <td>$${parseFloat(med.stock_value || 0).toFixed(2)}</td>
            </tr>
        `;
    });
    
    tbody.innerHTML = html;
}

// Load supplier report
async function loadSupplierReport() {
    try {
        const response = await fetch(`${API_BASE}/analytics/supplier/`);
        const data = await response.json();
        
        renderSupplierTable(data);
    } catch (error) {
        console.error('Error loading supplier report:', error);
    }
}

// Render supplier table
function renderSupplierTable(suppliers) {
    const tbody = document.getElementById('supplierTable');
    let html = '';
    
    suppliers.forEach(supplier => {
        html += `
            <tr>
                <td><strong>${supplier.name}</strong></td>
                <td>${supplier.contact_person || 'N/A'}</td>
                <td>${supplier.phone || 'N/A'}</td>
                <td>${supplier.email || 'N/A'}</td>
                <td>${supplier.total_medications}</td>
                <td>$${parseFloat(supplier.total_stock_value || 0).toFixed(2)}</td>
            </tr>
        `;
    });
    
    tbody.innerHTML = html;
}

// Load profitability report
async function loadProfitabilityReport() {
    try {
        const response = await fetch(`${API_BASE}/analytics/profitability/`);
        const data = await response.json();
        
        document.getElementById('total-cost').textContent = `$${formatCurrency(data.total_cost)}`;
        document.getElementById('total-revenue').textContent = `$${formatCurrency(data.total_revenue)}`;
        document.getElementById('profit-margin').textContent = `${formatCurrency(data.profit_margin)}%`;
        
        renderProfitabilityTable(data.top_profitable);
    } catch (error) {
        console.error('Error loading profitability report:', error);
    }
}

// Render profitability table
function renderProfitabilityTable(medications) {
    const tbody = document.getElementById('profitabilityTable');
    let html = '';
    
    medications.forEach(med => {
        html += `
            <tr>
                <td><strong>${med.name}</strong></td>
                <td>${med.stock_quantity}</td>
                <td>$${formatCurrency(med.unit_price)}</td>
                <td>$${formatCurrency(med.selling_price)}</td>
                <td>${formatCurrency(med.profit_margin)}%</td>
                <td>$${formatCurrency(med.profit)}</td>
            </tr>
        `;
    });
    
    tbody.innerHTML = html;
}

// Initialize analytics
document.addEventListener('DOMContentLoaded', function() {
    // Load all reports
    loadSalesReport();
    loadCategoryReport();
    loadExpiryReport();
    loadSupplierReport();
    loadProfitabilityReport();
    
    // Tab change handlers
    const tabs = document.querySelectorAll('#analyticsTabs button[data-bs-toggle="tab"]');
    tabs.forEach(tab => {
        tab.addEventListener('shown.bs.tab', function(event) {
            const target = event.target.getAttribute('data-bs-target');
            
            if (target === '#sales') {
                loadSalesReport();
            } else if (target === '#category') {
                loadCategoryReport();
            } else if (target === '#expiry') {
                loadExpiryReport();
            } else if (target === '#supplier') {
                loadSupplierReport();
            } else if (target === '#profitability') {
                loadProfitabilityReport();
            }
        });
    });
});
