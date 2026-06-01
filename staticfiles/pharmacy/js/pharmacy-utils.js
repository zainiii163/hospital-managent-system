// Shared helpers for pharmacy frontend modules

function formatCurrency(value) {
    const amount = Number(value);
    return Number.isFinite(amount) ? amount.toFixed(2) : '0.00';
}

// Get CSRF token from hidden input or cookie
function getCSRFToken() {
    // First try to get from Django's hidden input field
    const csrfInput = document.querySelector('[name=csrfmiddlewaretoken]');
    console.log('CSRF input element:', csrfInput);
    if (csrfInput) {
        console.log('CSRF input value:', csrfInput.value);
        return csrfInput.value;
    }
    
    // Fallback to cookie method
    console.log('Trying cookie method...');
    const cookies = document.cookie.split(';');
    console.log('Cookies:', document.cookie);
    for (let cookie of cookies) {
        const [name, value] = cookie.trim().split('=');
        if (name === 'csrftoken') {
            console.log('Found csrftoken in cookie');
            return decodeURIComponent(value);
        }
    }
    console.log('CSRF token not found in either input or cookie');
    return null;
}

async function pharmacyFetch(url, options = {}) {
    const headers = {
        ...options.headers,
    };
    
    // Add CSRF token for POST, PUT, DELETE, PATCH requests
    if (options.method && ['POST', 'PUT', 'DELETE', 'PATCH'].includes(options.method.toUpperCase())) {
        const csrfToken = getCSRFToken();
        console.log('CSRF Token:', csrfToken ? 'Found' : 'Not found');
        if (csrfToken) {
            headers['X-CSRFToken'] = csrfToken;
        }
    }
    
    const response = await fetch(url, {
        credentials: 'same-origin',
        ...options,
        headers,
    });
    
    console.log('Response status:', response.status);
    
    const data = await response.json();
    console.log('Response data:', data);
    
    if (!response.ok) {
        const message = data.detail || data.error || (typeof data === 'string' ? data : JSON.stringify(data));
        throw new Error(message);
    }
    return data;
}

function destroyChart(chartRef) {
    if (chartRef && typeof chartRef.destroy === 'function') {
        chartRef.destroy();
    }
    return null;
}
