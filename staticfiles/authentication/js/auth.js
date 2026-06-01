/**
 * Authentication JavaScript Utilities
 * Hospital Management System
 */

// Token management
const TokenManager = {
    getAccessToken() {
        return localStorage.getItem('accessToken');
    },
    
    setAccessToken(token) {
        localStorage.setItem('accessToken', token);
    },
    
    getRefreshToken() {
        return localStorage.getItem('refreshToken');
    },
    
    setRefreshToken(token) {
        localStorage.setItem('refreshToken', token);
    },
    
    clearTokens() {
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
    },
    
    isAuthenticated() {
        return !!this.getAccessToken();
    }
};

// API helper
const API = {
    async request(url, options = {}) {
        const token = TokenManager.getAccessToken();
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        try {
            const response = await fetch(url, {
                ...options,
                headers
            });
            
            if (response.status === 401) {
                // Try to refresh token
                const refreshed = await this.refreshAccessToken();
                if (refreshed) {
                    headers['Authorization'] = `Bearer ${TokenManager.getAccessToken()}`;
                    return fetch(url, {
                        ...options,
                        headers
                    });
                } else {
                    // Redirect to login
                    window.location.href = '/auth/login/';
                    return;
                }
            }
            
            return response;
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    },
    
    async refreshAccessToken() {
        const refreshToken = TokenManager.getRefreshToken();
        if (!refreshToken) return false;
        
        try {
            const response = await fetch('/api/auth/token/refresh/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ refresh_token: refreshToken })
            });
            
            if (response.ok) {
                const data = await response.json();
                TokenManager.setAccessToken(data.access_token);
                if (data.refresh_token) {
                    TokenManager.setRefreshToken(data.refresh_token);
                }
                return true;
            } else {
                TokenManager.clearTokens();
                return false;
            }
        } catch (error) {
            console.error('Token refresh failed:', error);
            TokenManager.clearTokens();
            return false;
        }
    },
    
    async get(url) {
        return this.request(url, { method: 'GET' });
    },
    
    async post(url, data) {
        return this.request(url, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    },
    
    async put(url, data) {
        return this.request(url, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    },
    
    async delete(url) {
        return this.request(url, { method: 'DELETE' });
    }
};

// Form validation
const Validator = {
    validateEmail(email) {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(email);
    },
    
    validatePassword(password) {
        const errors = [];
        
        if (password.length < 8) {
            errors.push('Password must be at least 8 characters long');
        }
        
        if (!/[A-Z]/.test(password)) {
            errors.push('Password must contain at least one uppercase letter');
        }
        
        if (!/[a-z]/.test(password)) {
            errors.push('Password must contain at least one lowercase letter');
        }
        
        if (!/\d/.test(password)) {
            errors.push('Password must contain at least one digit');
        }
        
        if (!/[!@#$%^&*(),.?":{}|<>]/.test(password)) {
            errors.push('Password must contain at least one special character');
        }
        
        return {
            isValid: errors.length === 0,
            errors
        };
    },
    
    validatePhone(phone) {
        if (!phone) return true;
        const digits = phone.replace(/\D/g, '');
        return digits.length >= 10 && digits.length <= 15;
    }
};

// UI helpers
const UI = {
    showAlert(elementId, message, type = 'danger') {
        const alert = document.getElementById(elementId);
        if (alert) {
            alert.textContent = message;
            alert.className = `alert alert-${type}`;
            alert.classList.remove('d-none');
            
            setTimeout(() => {
                alert.classList.add('d-none');
            }, 5000);
        }
    },
    
    hideAlert(elementId) {
        const alert = document.getElementById(elementId);
        if (alert) {
            alert.classList.add('d-none');
        }
    },
    
    setButtonLoading(btn, loading, originalText = '') {
        const btnText = btn.querySelector('.btn-text');
        const spinner = btn.querySelector('.spinner-border');
        
        if (loading) {
            if (btnText) btnText.classList.add('d-none');
            if (spinner) spinner.classList.remove('d-none');
            btn.disabled = true;
        } else {
            if (btnText) {
                btnText.textContent = originalText;
                btnText.classList.remove('d-none');
            }
            if (spinner) spinner.classList.add('d-none');
            btn.disabled = false;
        }
    },
    
    togglePassword(inputId, btn) {
        const input = document.getElementById(inputId);
        const icon = btn.querySelector('i');
        
        if (input.type === 'password') {
            input.type = 'text';
            icon.classList.remove('fa-eye');
            icon.classList.add('fa-eye-slash');
        } else {
            input.type = 'password';
            icon.classList.remove('fa-eye-slash');
            icon.classList.add('fa-eye');
        }
    }
};

// Password strength checker
const PasswordStrength = {
    check(password) {
        let strength = 0;
        
        if (password.length >= 8) strength += 25;
        if (password.match(/[a-z]/)) strength += 25;
        if (password.match(/[A-Z]/)) strength += 25;
        if (password.match(/[0-9]/)) strength += 12.5;
        if (password.match(/[^a-zA-Z0-9]/)) strength += 12.5;
        
        let label = 'Weak';
        let colorClass = 'bg-danger';
        
        if (strength >= 50 && strength < 75) {
            label = 'Fair';
            colorClass = 'bg-warning';
        } else if (strength >= 75 && strength < 100) {
            label = 'Good';
            colorClass = 'bg-info';
        } else if (strength === 100) {
            label = 'Strong';
            colorClass = 'bg-success';
        }
        
        return {
            strength,
            label,
            colorClass
        };
    },
    
    update(password, barId, textId) {
        const bar = document.getElementById(barId);
        const text = document.getElementById(textId);
        
        if (bar && text) {
            const result = this.check(password);
            bar.style.width = result.strength + '%';
            bar.className = `progress-bar ${result.colorClass}`;
            text.textContent = result.label;
        }
    }
};

// Logout handler
async function logout() {
    const refreshToken = TokenManager.getRefreshToken();
    
    try {
        await API.post('/api/auth/logout/', {
            refresh_token: refreshToken
        });
    } catch (error) {
        console.error('Logout API call failed:', error);
    } finally {
        TokenManager.clearTokens();
        window.location.href = '/auth/login/';
    }
}

// Check authentication on page load
document.addEventListener('DOMContentLoaded', function() {
    const currentPath = window.location.pathname;
    
    // Redirect to login if not authenticated (for protected pages)
    if (!currentPath.includes('/auth/login') && 
        !currentPath.includes('/auth/register') && 
        !currentPath.includes('/auth/password-reset') &&
        !TokenManager.isAuthenticated()) {
        window.location.href = '/auth/login/';
    }
});

// Export for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        TokenManager,
        API,
        Validator,
        UI,
        PasswordStrength,
        logout
    };
}
