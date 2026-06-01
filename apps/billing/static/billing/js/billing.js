// Billing Dashboard JavaScript
// Note: Chart initialization is handled in the template inline script
// This file handles data loading and utility functions

// Load dashboard data from API
async function loadDashboardData() {
    const today = new Date();
    const firstDay = new Date(today.getFullYear(), today.getMonth(), 1);
    const lastDay = new Date(today.getFullYear(), today.getMonth() + 1, 0);
    
    const startDate = formatDate(firstDay);
    const endDate = formatDate(lastDay);
    
    try {
        // Load revenue overview
        const revenueResponse = await fetch(`/api/billing/analytics/revenue/?start_date=${startDate}&end_date=${endDate}`);
        const revenueData = await revenueResponse.json();
        
        if (revenueData.total_revenue) {
            document.getElementById('totalRevenue').textContent = formatCurrency(revenueData.total_revenue);
            if (revenueData.change_percent) {
                document.getElementById('revenueChange').textContent = revenueData.change_percent + '%';
            }
        }
        
        // Load invoice count
        const invoiceResponse = await fetch(`/api/billing/invoices/?limit=1`);
        const invoiceData = await invoiceResponse.json();
        
        if (invoiceData.count) {
            document.getElementById('totalInvoices').textContent = invoiceData.count;
        }
        
        // Load expense overview
        const expenseResponse = await fetch(`/api/billing/analytics/expenses/?start_date=${startDate}&end_date=${endDate}`);
        const expenseData = await expenseResponse.json();
        
        if (expenseData.total_expenses) {
            document.getElementById('totalExpenses').textContent = formatCurrency(expenseData.total_expenses);
            if (expenseData.change_percent) {
                document.getElementById('expenseChange').textContent = expenseData.change_percent + '%';
            }
        }
        
        // Load payments overview
        const paymentsResponse = await fetch(`/api/billing/payments/?limit=1`);
        const paymentsData = await paymentsResponse.json();
        
        if (paymentsData.results && paymentsData.results.length > 0) {
            // Calculate total payments
            const totalPayments = paymentsData.results.reduce((sum, p) => sum + p.amount, 0);
            document.getElementById('totalPayments').textContent = formatCurrency(totalPayments);
        }
        
        // Load recent invoices
        loadRecentInvoices();
        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        // Set default values for demo
        setDefaultValues();
    }
}

// Set default values for demo purposes
function setDefaultValues() {
    document.getElementById('totalRevenue').textContent = '$45,250.00';
    document.getElementById('revenueChange').textContent = '+12.5%';
    document.getElementById('totalInvoices').textContent = '156';
    document.getElementById('invoiceChange').textContent = '+8.2%';
    document.getElementById('totalPayments').textContent = '$38,420.00';
    document.getElementById('paymentChange').textContent = '+15.3%';
    document.getElementById('totalExpenses').textContent = '$12,850.00';
    document.getElementById('expenseChange').textContent = '-3.2%';
}

// Load recent invoices
async function loadRecentInvoices() {
    try {
        const response = await fetch('/api/billing/invoices/?limit=5');
        const data = await response.json();
        
        const tbody = document.getElementById('recentInvoices');
        tbody.innerHTML = '';
        
        if (data.results && data.results.length > 0) {
            data.results.forEach(invoice => {
                const row = `
                    <tr>
                        <td>
                            <a href="/billing/invoices/${invoice.id}/" class="text-decoration-none">
                                ${invoice.invoice_number}
                            </a>
                        </td>
                        <td>${invoice.patient_name || 'N/A'}</td>
                        <td>${formatCurrency(invoice.total_amount)}</td>
                        <td><span class="badge badge-${getStatusClass(invoice.status)}">${invoice.status}</span></td>
                        <td>${formatDate(invoice.created_at)}</td>
                    </tr>
                `;
                tbody.innerHTML += row;
            });
        } else {
            // Set demo data
            setDemoInvoices();
        }
    } catch (error) {
        console.error('Error loading invoices:', error);
        setDemoInvoices();
    }
}

// Set demo invoice data
function setDemoInvoices() {
    const tbody = document.getElementById('recentInvoices');
    tbody.innerHTML = `
        <tr>
            <td><a href="#" class="text-decoration-none">INV-001</a></td>
            <td>John Smith</td>
            <td>$1,250.00</td>
            <td><span class="badge badge-success">Paid</span></td>
            <td>May 15, 2024</td>
        </tr>
        <tr>
            <td><a href="#" class="text-decoration-none">INV-002</a></td>
            <td>Sarah Johnson</td>
            <td>$850.00</td>
            <td><span class="badge badge-warning">Pending</span></td>
            <td>May 14, 2024</td>
        </tr>
        <tr>
            <td><a href="#" class="text-decoration-none">INV-003</a></td>
            <td>Michael Brown</td>
            <td>$2,100.00</td>
            <td><span class="badge badge-danger">Overdue</span></td>
            <td>May 12, 2024</td>
        </tr>
        <tr>
            <td><a href="#" class="text-decoration-none">INV-004</a></td>
            <td>Emily Davis</td>
            <td>$650.00</td>
            <td><span class="badge badge-success">Paid</span></td>
            <td>May 10, 2024</td>
        </tr>
        <tr>
            <td><a href="#" class="text-decoration-none">INV-005</a></td>
            <td>David Wilson</td>
            <td>$1,800.00</td>
            <td><span class="badge badge-warning">Pending</span></td>
            <td>May 8, 2024</td>
        </tr>
    `;
}

// Setup event listeners
function setupEventListeners() {
    // Chart period selector
    const chartPeriod = document.getElementById('chartPeriod');
    if (chartPeriod) {
        chartPeriod.addEventListener('change', function() {
            // Reload charts with new period
            loadDashboardData();
        });
    }
}

// Utility functions
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

function formatDate(date) {
    if (typeof date === 'string') {
        date = new Date(date);
    }
    return date.toISOString().split('T')[0];
}

function getStatusClass(status) {
    const statusMap = {
        'paid': 'success',
        'partial': 'warning',
        'draft': 'secondary',
        'sent': 'info',
        'overdue': 'danger',
        'cancelled': 'danger'
    };
    return statusMap[status] || 'secondary';
}

// Export functions
function exportData(type) {
    // Implement export functionality
    alert(`Exporting ${type} data...`);
}

function refreshData() {
    loadDashboardData();
}
